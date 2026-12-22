"""Configuration loader for Derek."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class LLMConfig:
    provider: str = "openrouter"
    model: str = "openrouter/free"
    ollama_model: str = "llama3.2"
    ollama_url: str = "http://localhost:11434"


@dataclass
class VideoConfig:
    aspect_ratios: list[str] = field(default_factory=lambda: ["16:9"])
    fps: int = 30
    resolution_16_9: str = "1920x1080"


@dataclass
class EffectsConfig:
    ntsc_preset: str = "presets/interstellar.json"
    apply_to: list[str] = field(default_factory=lambda: ["camera"])
    telemetry_prefix: str = "TX-04"


@dataclass
class DerekConfig:
    llm: LLMConfig = field(default_factory=LLMConfig)
    video: VideoConfig = field(default_factory=VideoConfig)
    effects: EffectsConfig = field(default_factory=EffectsConfig)


def _merge_dataclass(cls: type[Any], data: dict[str, Any] | None) -> Any:
    if not data:
        return cls()
    valid = {f.name for f in cls.__dataclass_fields__.values()}
    filtered = {k: v for k, v in data.items() if k in valid}
    return cls(**filtered)


def load_config(path: str | Path = "derek.yaml") -> DerekConfig:
    """Load Derek configuration from YAML, falling back to defaults if missing."""
    cfg_path = Path(path)
    if not cfg_path.is_file():
        return DerekConfig()

    raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
    return DerekConfig(
        llm=_merge_dataclass(LLMConfig, raw.get("llm")),
        video=_merge_dataclass(VideoConfig, raw.get("video")),
        effects=_merge_dataclass(EffectsConfig, raw.get("effects")),
    )
