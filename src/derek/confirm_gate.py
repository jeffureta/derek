"""ConfirmGate blocks downstream stages while [confirm] tags remain unresolved."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

_CONFIRM_RE = re.compile(r"\[confirm\]", re.IGNORECASE)


@dataclass(frozen=True)
class ConfirmItem:
    path: Path
    line_no: int
    text: str


@dataclass(frozen=True)
class GateResult:
    passed: bool
    unresolved: list[ConfirmItem]


def check_confirm_gate(paths: Iterable[Path]) -> GateResult:
    """Scan Markdown files for unresolved [confirm] markers."""
    unresolved: list[ConfirmItem] = []
    for path in paths:
        if not path.is_file():
            continue
        for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if _CONFIRM_RE.search(line):
                unresolved.append(ConfirmItem(path=path, line_no=idx, text=line.strip()))
    return GateResult(passed=len(unresolved) == 0, unresolved=unresolved)
