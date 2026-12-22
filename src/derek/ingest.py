"""Repository ingestion into a clean LLM-ready digest (repo.txt)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    "dist",
    "build",
    "raw",
    "renders",
}

IGNORED_SUFFIXES = {
    ".pyc",
    ".pyo",
    ".so",
    ".dylib",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".ico",
    ".mp4",
    ".mov",
    ".mkv",
    ".wav",
    ".flac",
    ".mp3",
    ".zip",
    ".tar",
    ".gz",
    ".pdf",
    ".lock",
}


def pack_directory(root: str | Path, max_bytes: int = 200_000) -> str:
    """Pack a local directory into a plain-text digest respecting size limits."""
    base = Path(root).resolve()
    chunks: list[str] = []
    used = 0

    for path in sorted(base.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(base)
        if any(part in IGNORED_DIRS for part in rel.parts):
            continue
        if path.suffix.lower() in IGNORED_SUFFIXES:
            continue

        try:
            content = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue

        section = f"=== {rel.as_posix()} ===\n{content.rstrip()}\n\n"
        encoded_len = len(section.encode("utf-8"))
        if used + encoded_len > max_bytes:
            remaining = max(0, max_bytes - used)
            if remaining > 0:
                chunks.append(section.encode("utf-8")[:remaining].decode("utf-8", errors="ignore"))
            chunks.append("\n... [TRUNCATED: max_bytes reached] ...\n")
            break

        chunks.append(section)
        used += encoded_len

    return "".join(chunks)


def ingest_repo(source: str, output_path: Path, max_bytes: int = 200_000) -> Path:
    """Ingest a local path (or GitHub URL via repomix) into output_path."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    source_path = Path(source)

    if source_path.is_dir():
        digest = pack_directory(source_path, max_bytes=max_bytes)
        output_path.write_text(digest, encoding="utf-8")
        return output_path

    repomix = shutil.which("repomix")
    if repomix:
        cmd = [repomix, "--remote", source, "--output", str(output_path)]
        subprocess.run(cmd, check=True)
        return output_path

    raise RuntimeError(
        f"Remote repo '{source}' requires 'repomix' installed on PATH, "
        "or pass a local cloned directory path."
    )
