"""Command-line interface for Derek."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from derek.config import load_config
from derek.confirm_gate import check_confirm_gate
from derek.director import ConfirmGateError, count_spoken_words, generate_brief, generate_production_pack
from derek.ingest import ingest_repo
from derek.llm import build_llm_client
from derek.workspace import ProjectWorkspace


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="derek",
        description="Derek: £0 open-source video-director CLI for GitHub projects.",
    )
    parser.add_argument("--config", default="derek.yaml", help="Path to derek.yaml")
    parser.add_argument("--projects-dir", default="projects", help="Base directory for project folders")

    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Create a project folder and ingest a repo into repo.txt")
    p_init.add_argument("slug", help="Project slug (folder name)")
    p_init.add_argument("--repo", required=True, help="Local repo path or GitHub URL")

    p_brief = sub.add_parser("brief", help="Generate brief.md with [confirm] tags on claims")
    p_brief.add_argument("slug", help="Project slug")

    p_check = sub.add_parser("check", help="Check ConfirmGate for unresolved [confirm] tags")
    p_check.add_argument("slug", help="Project slug")

    p_direct = sub.add_parser("direct", help="Generate script.md, shots.yaml, and diagram.d2")
    p_direct.add_argument("slug", help="Project slug")
    p_direct.add_argument("--force", action="store_true", help="Override unresolved [confirm] gate")

    p_status = sub.add_parser("status", help="Show stage completion status for a project")
    p_status.add_argument("slug", help="Project slug")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    base_dir = Path(args.projects_dir)

    if args.command == "init":
        ws = ProjectWorkspace.init(args.slug, base_dir=base_dir)
        ingest_repo(args.repo, ws.repo_txt)
        print(f"Initialized {ws.root} and wrote {ws.repo_txt}")
        return 0

    ws = ProjectWorkspace.from_slug(args.slug, base_dir=base_dir)

    if args.command == "status":
        print(f"Project: {ws.root}")
        for name, done in ws.status().items():
            mark = "[x]" if done else "[ ]"
            print(f"  {mark} {name}")
        return 0

    if args.command == "check":
        result = check_confirm_gate([ws.brief_md, ws.script_md])
        if result.passed:
            print("ConfirmGate PASSED: no unresolved [confirm] tags.")
            return 0
        print("ConfirmGate BLOCKED: unresolved [confirm] tags found:")
        for item in result.unresolved:
            print(f"  {item.path.name}:{item.line_no}: {item.text}")
        return 1

    if args.command == "brief":
        llm = build_llm_client(cfg.llm)
        out = generate_brief(ws, llm)
        print(f"Wrote {out}. Review and resolve any [confirm] tags before running 'derek direct'.")
        return 0

    if args.command == "direct":
        llm = build_llm_client(cfg.llm)
        try:
            script_p, shots_p, d2_p = generate_production_pack(ws, llm, force=args.force)
        except ConfirmGateError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        words = count_spoken_words(script_p.read_text(encoding="utf-8"))
        print(f"Wrote {script_p} ({words} words), {shots_p}, {d2_p}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
