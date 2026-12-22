"""Director orchestrates Phase 1 pre-production stages."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from derek.confirm_gate import GateResult, check_confirm_gate
from derek.llm import LLMClient
from derek.workspace import ProjectWorkspace

BRIEF_SYSTEM = (
    "You are Derek, a concise technical video director. "
    "Analyze the repository digest and write a Markdown brief covering: "
    "1) One-line problem, 2) Target user, 3) How it works (3 bullets), "
    "4) Concrete payoff (time saved, money saved, productivity). "
    "CRITICAL RULE: Tag EVERY quantitative claim (hours, %, money, speedup) "
    "with [confirm] because code alone cannot prove real-world savings."
)

SCRIPT_SYSTEM = (
    "You are Derek, writing a teleprompter-ready spoken script for Jeff. "
    "Target 45-90 seconds (110-220 spoken words). Follow this fixed 5-beat arc: "
    "1) 5-8s self-intro ('I'm Jeff, I build...'), 2) One-line problem, "
    "3) Simple box diagram walkthrough, 4) Concrete payoff, 5) CTA with repo link. "
    "Return plain Markdown suitable for QPrompt."
)

SHOTS_SYSTEM = (
    "You are Derek, generating a declarative shots.yaml timeline for 16:9 (1920x1080). "
    "Schema must be valid YAML with keys: aspect_ratios (['16:9']) and shots (list of dicts "
    "with id, type ('camera' or 'diagram'), duration_s, ntsc (true ONLY for camera, false for diagram)). "
    "Return ONLY raw YAML with no markdown fences."
)

DIAGRAM_SYSTEM = (
    "You are Derek, generating a crisp, minimal D2 box diagram (diagram.d2) explaining how "
    "the project works in 4-7 boxes. Return ONLY valid D2 source with no markdown fences."
)


class ConfirmGateError(RuntimeError):
    """Raised when unresolved [confirm] tags block a downstream stage."""

    def __init__(self, result: GateResult) -> None:
        self.result = result
        lines = [f"{item.path.name}:{item.line_no}: {item.text}" for item in result.unresolved]
        super().__init__("Unresolved [confirm] tags found:\n" + "\n".join(lines))


def count_spoken_words(script_text: str) -> int:
    cleaned = re.sub(r"[#*_`>\[\]\(\)]", " ", script_text)
    return len(cleaned.split())


def _strip_fences(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        return "\n".join(lines).strip() + "\n"
    return stripped + "\n"


def generate_brief(ws: ProjectWorkspace, llm: LLMClient) -> Path:
    if not ws.repo_txt.is_file():
        raise FileNotFoundError(f"Missing {ws.repo_txt}. Run 'derek init' first.")
    digest = ws.repo_txt.read_text(encoding="utf-8")
    brief = llm.complete(system=BRIEF_SYSTEM, user=digest)
    ws.brief_md.write_text(brief.strip() + "\n", encoding="utf-8")
    return ws.brief_md


def generate_production_pack(
    ws: ProjectWorkspace,
    llm: LLMClient,
    force: bool = False,
) -> tuple[Path, Path, Path]:
    if not ws.brief_md.is_file():
        raise FileNotFoundError(f"Missing {ws.brief_md}. Run 'derek brief' first.")

    gate = check_confirm_gate([ws.brief_md])
    if not gate.passed and not force:
        raise ConfirmGateError(gate)

    brief = ws.brief_md.read_text(encoding="utf-8")
    script = llm.complete(system=SCRIPT_SYSTEM, user=brief)
    shots_raw = _strip_fences(llm.complete(system=SHOTS_SYSTEM, user=brief + "\n\n" + script))
    diagram_raw = _strip_fences(llm.complete(system=DIAGRAM_SYSTEM, user=brief))

    # Validate YAML structure before writing
    yaml.safe_load(shots_raw)

    ws.script_md.write_text(script.strip() + "\n", encoding="utf-8")
    ws.shots_yaml.write_text(shots_raw, encoding="utf-8")
    ws.diagram_d2.write_text(diagram_raw, encoding="utf-8")
    return ws.script_md, ws.shots_yaml, ws.diagram_d2
