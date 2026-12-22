"""ProjectWorkspace manages Derek's file-per-stage directory layout."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

STAGE_FILES = ("repo.txt", "brief.md", "script.md", "shots.yaml", "diagram.d2")


@dataclass(frozen=True)
class ProjectWorkspace:
    root: Path

    @classmethod
    def init(cls, slug: str, base_dir: str | Path = "projects") -> "ProjectWorkspace":
        root = Path(base_dir) / slug
        ws = cls(root=root)
        ws.raw_dir.mkdir(parents=True, exist_ok=True)
        ws.renders_dir.mkdir(parents=True, exist_ok=True)
        return ws

    @classmethod
    def from_slug(cls, slug: str, base_dir: str | Path = "projects") -> "ProjectWorkspace":
        return cls(root=Path(base_dir) / slug)

    @property
    def repo_txt(self) -> Path:
        return self.root / "repo.txt"

    @property
    def brief_md(self) -> Path:
        return self.root / "brief.md"

    @property
    def script_md(self) -> Path:
        return self.root / "script.md"

    @property
    def shots_yaml(self) -> Path:
        return self.root / "shots.yaml"

    @property
    def diagram_d2(self) -> Path:
        return self.root / "diagram.d2"

    @property
    def raw_dir(self) -> Path:
        return self.root / "raw"

    @property
    def renders_dir(self) -> Path:
        return self.root / "renders"

    def status(self) -> dict[str, bool]:
        return {name: (self.root / name).is_file() for name in STAGE_FILES}
