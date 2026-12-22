from pathlib import Path
from derek.confirm_gate import check_confirm_gate


def test_confirm_gate_passes_when_no_tags(tmp_path: Path):
    brief = tmp_path / "brief.md"
    brief.write_text("# Brief\nSaves 2 hours per week (confirmed by Jeff).\n", encoding="utf-8")
    result = check_confirm_gate([brief])
    assert result.passed is True
    assert result.unresolved == []


def test_confirm_gate_blocks_and_reports_line_numbers(tmp_path: Path):
    brief = tmp_path / "brief.md"
    brief.write_text(
        "# Brief\n"
        "- Problem: Manual video editing.\n"
        "- Savings: Saves 3 hours/week [confirm]\n"
        "- Cost: £0/month [CONFIRM]\n",
        encoding="utf-8",
    )
    result = check_confirm_gate([brief])
    assert result.passed is False
    assert len(result.unresolved) == 2
    assert result.unresolved[0].line_no == 3
    assert "Saves 3 hours/week" in result.unresolved[0].text
    assert result.unresolved[1].line_no == 4


def test_confirm_gate_skips_missing_files(tmp_path: Path):
    result = check_confirm_gate([tmp_path / "does_not_exist.md"])
    assert result.passed is True
    assert result.unresolved == []
