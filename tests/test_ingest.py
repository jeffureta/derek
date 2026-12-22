from pathlib import Path
from derek.ingest import pack_directory


def test_pack_directory_collects_text_and_skips_ignored(tmp_path: Path):
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "config").write_text("secret", encoding="utf-8")
    (tmp_path / "__pycache__").mkdir()
    (tmp_path / "__pycache__" / "mod.cpython-312.pyc").write_bytes(b"\x00\x01")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("print('hello derek')\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# Demo Repo\n", encoding="utf-8")

    digest = pack_directory(tmp_path, max_bytes=10_000)
    assert "README.md" in digest
    assert "# Demo Repo" in digest
    assert "src/main.py" in digest
    assert "print('hello derek')" in digest
    assert ".git/config" not in digest
    assert "__pycache__" not in digest


def test_pack_directory_enforces_max_bytes_cap(tmp_path: Path):
    (tmp_path / "big.txt").write_text("A" * 5000, encoding="utf-8")
    digest = pack_directory(tmp_path, max_bytes=200)
    assert len(digest.encode("utf-8")) <= 300
    assert "TRUNCATED" in digest
