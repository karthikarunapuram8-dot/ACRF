"""Tests for the ACRF CLI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from acrf.cli.main import main

EXAMPLE = Path(__file__).parent.parent / "examples" / "travel-booking-agents.yaml"


def test_validate_prints_ok(capsys):
    rc = main(["validate", str(EXAMPLE)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "valid ACRF system description" in out


def test_validate_rejects_bad_file(capsys, tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text("not: valid: yaml: [")
    rc = main(["validate", str(bad)])
    assert rc == 2


def test_assess_prints_summary(capsys):
    rc = main(["assess", str(EXAMPLE)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "ACRF Assessment" in out
    assert "Identity & Authentication" in out
    assert "Remediation backlog" in out


def test_report_markdown_to_stdout(capsys):
    rc = main(["report", str(EXAMPLE), "--format", "markdown"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.startswith("# ACRF Assessment")


def test_report_json_to_file(tmp_path, capsys):
    out_file = tmp_path / "out.json"
    rc = main(["report", str(EXAMPLE), "--format", "json", "-o", str(out_file)])
    assert rc == 0
    data = json.loads(out_file.read_text())
    assert data["system_name"] == "Travel Booking Multi-Agent System"
    assert len(data["domain_results"]) == 5


def test_no_args_exits_nonzero(capsys):
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code != 0
