from pathlib import Path
from derek.workspace import ProjectWorkspace


def test_workspace_init_creates_expected_layout(tmp_path: Path):
    ws = ProjectWorkspace.init("demo-app", base_dir=tmp_path)
    assert ws.root == tmp_path / "demo-app"
    assert ws.repo_txt == ws.root / "repo.txt"
    assert ws.brief_md == ws.root / "brief.md"
    assert ws.script_md == ws.root / "script.md"
    assert ws.shots_yaml == ws.root / "shots.yaml"
    assert ws.diagram_d2 == ws.root / "diagram.d2"
    assert ws.raw_dir.is_dir()
    assert ws.renders_dir.is_dir()


def test_workspace_status_reports_stage_completion(tmp_path: Path):
    ws = ProjectWorkspace.init("demo-app", base_dir=tmp_path)
    status = ws.status()
    assert status["repo.txt"] is False
    assert status["brief.md"] is False
    assert status["script.md"] is False
    assert status["shots.yaml"] is False
    assert status["diagram.d2"] is False

    ws.repo_txt.write_text("digest", encoding="utf-8")
    ws.brief_md.write_text("# Brief", encoding="utf-8")
    status = ws.status()
    assert status["repo.txt"] is True
    assert status["brief.md"] is True
    assert status["script.md"] is False
