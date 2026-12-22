from pathlib import Path
from derek.config import DerekConfig, load_config


def test_default_config_values():
    cfg = DerekConfig()
    assert cfg.llm.provider == "openrouter"
    assert cfg.llm.model == "openrouter/free"
    assert cfg.llm.ollama_model == "llama3.2"
    assert cfg.video.aspect_ratios == ["16:9"]
    assert cfg.effects.apply_to == ["camera"]
    assert cfg.effects.telemetry_prefix == "TX-04"


def test_load_config_from_yaml(tmp_path: Path):
    cfg_file = tmp_path / "derek.yaml"
    cfg_file.write_text(
        """
llm:
  provider: ollama
  ollama_model: qwen2.5:3b
video:
  aspect_ratios: ["16:9", "9:16"]
""",
        encoding="utf-8",
    )
    cfg = load_config(cfg_file)
    assert cfg.llm.provider == "ollama"
    assert cfg.llm.ollama_model == "qwen2.5:3b"
    assert cfg.video.aspect_ratios == ["16:9", "9:16"]
    assert cfg.effects.telemetry_prefix == "TX-04"


def test_load_config_missing_file_returns_defaults(tmp_path: Path):
    cfg = load_config(tmp_path / "missing.yaml")
    assert cfg.llm.provider == "openrouter"
