# Derek: Content Bot

A **£0 / no-credit-card**, open-source video-director CLI and OpenMausBot agent running locally on macOS.

Derek turns any GitHub repository into a file-per-stage video production folder:

```text
projects/<slug>/
├── repo.txt       # Packed repository digest (Repomix or built-in Python packer)
├── brief.md       # Problem, target user, time/money saved ([confirm] tags)
├── script.md      # 45–90s spoken script (110–220 words) for QPrompt
├── shots.yaml     # Shot list, OBS scene cues, diagram timings (16:9 v1)
├── diagram.d2     # Simple box diagram source (rendered crisp via D2)
├── raw/           # Clean raw camera takes (gitignored)
└── renders/       # Final 16:9 videos + captions (gitignored)
```

## Quickstart

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"

derek init my-project --repo .
derek brief my-project
derek check my-project
derek direct my-project
derek status my-project
```

## `[confirm]` Guardrail

Because source code alone cannot prove real-world time or money savings, Derek tags every quantitative claim in `brief.md` with `[confirm]`. `derek direct` refuses to advance until all `[confirm]` tags are resolved (or `--force` is explicitly passed).

## Running Tests

```bash
.venv/bin/pytest -q --tb=short
```

## License

MIT
