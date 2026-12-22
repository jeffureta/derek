from pathlib import Path
import pytest
import yaml

from derek.director import (
    ConfirmGateError,
    count_spoken_words,
    generate_brief,
    generate_production_pack,
)
from derek.workspace import ProjectWorkspace


class FakeLLM:
    def __init__(self, responses: list[str]):
        self.responses = list(responses)
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str) -> str:
        self.calls.append((system, user))
        return self.responses.pop(0)


def test_generate_brief_writes_brief_md(tmp_path: Path):
    ws = ProjectWorkspace.init("demo", base_dir=tmp_path)
    ws.repo_txt.write_text("=== README.md ===\n# Demo\n", encoding="utf-8")
    llm = FakeLLM(["# Brief\n- Savings: 2 hours/week [confirm]\n"])

    out = generate_brief(ws, llm)
    assert out == ws.brief_md
    assert "[confirm]" in ws.brief_md.read_text(encoding="utf-8")


def test_generate_production_pack_blocked_by_confirm_gate(tmp_path: Path):
    ws = ProjectWorkspace.init("demo", base_dir=tmp_path)
    ws.brief_md.write_text("# Brief\n- Saves 3 hrs/week [confirm]\n", encoding="utf-8")
    llm = FakeLLM([])

    with pytest.raises(ConfirmGateError) as exc:
        generate_production_pack(ws, llm)
    assert len(exc.value.result.unresolved) == 1
    assert not ws.script_md.exists()


def test_generate_production_pack_writes_all_artifacts(tmp_path: Path):
    ws = ProjectWorkspace.init("demo", base_dir=tmp_path)
    ws.brief_md.write_text("# Brief\n- Saves 3 hrs/week (confirmed)\n", encoding="utf-8")

    fake_script = "I am Jeff. I built Demo. " + "word " * 120
    fake_shots = yaml.safe_dump(
        {
            "aspect_ratios": ["16:9"],
            "shots": [
                {"id": "intro", "type": "camera", "duration_s": 7, "ntsc": True},
                {"id": "diagram", "type": "diagram", "duration_s": 20, "ntsc": False},
            ],
        }
    )
    fake_d2 = "repo -> derek -> video\n"
    llm = FakeLLM([fake_script, fake_shots, fake_d2])

    generate_production_pack(ws, llm)
    assert ws.script_md.is_file()
    assert ws.shots_yaml.is_file()
    assert ws.diagram_d2.is_file()
    assert count_spoken_words(ws.script_md.read_text(encoding="utf-8")) >= 110
    parsed = yaml.safe_load(ws.shots_yaml.read_text(encoding="utf-8"))
    assert parsed["aspect_ratios"] == ["16:9"]
