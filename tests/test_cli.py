from pathlib import Path
from derek.cli import main


def test_cli_init_check_status_flow(tmp_path: Path, capsys):
    repo_dir = tmp_path / "sample-repo"
    repo_dir.mkdir()
    (repo_dir / "README.md").write_text("# Sample\n", encoding="utf-8")
    projects_dir = tmp_path / "projects"

    code = main(["--projects-dir", str(projects_dir), "init", "sample", "--repo", str(repo_dir)])
    assert code == 0
    ws_dir = projects_dir / "sample"
    assert (ws_dir / "repo.txt").is_file()

    (ws_dir / "brief.md").write_text("- Claim [confirm]\n", encoding="utf-8")
    code = main(["--projects-dir", str(projects_dir), "check", "sample"])
    assert code == 1
    out = capsys.readouterr().out
    assert "[confirm]" in out

    code = main(["--projects-dir", str(projects_dir), "status", "sample"])
    assert code == 0
    out = capsys.readouterr().out
    assert "repo.txt" in out
    assert "brief.md" in out
