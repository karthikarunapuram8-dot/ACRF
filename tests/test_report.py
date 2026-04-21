"""Tests for report rendering."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from acrf.core.assessment import Assessment
from acrf.core.loader import load_system
from acrf.core.report import render, to_json, to_markdown

EXAMPLE = Path(__file__).parent.parent / "examples" / "travel-booking-agents.yaml"


@pytest.fixture()
def result():
    return Assessment(load_system(EXAMPLE)).run()


def test_markdown_includes_header_and_table(result):
    md = to_markdown(result)
    assert md.startswith("# ACRF Assessment —")
    assert "| Domain | Claimed | Awarded |" in md
    assert "Identity & Authentication" in md
    assert "Remediation backlog" in md


def test_markdown_mentions_all_domains(result):
    md = to_markdown(result)
    for domain_name in [
        "Identity & Authentication",
        "Intent & Authorization",
        "Message Integrity & Confidentiality",
        "Behavioral Boundaries",
        "Observability & Accountability",
    ]:
        assert domain_name in md


def test_json_is_valid_and_structured(result):
    payload = json.loads(to_json(result))
    assert payload["acrf_version"] == "0.1"
    assert payload["system_name"] == "Travel Booking Multi-Agent System"
    assert len(payload["domain_results"]) == 5
    for dr in payload["domain_results"]:
        assert "domain" in dr
        assert "claimed_level" in dr
        assert "awarded_level" in dr
        assert 0 <= dr["claimed_level"] <= 4
        assert 0 <= dr["awarded_level"] <= 4
    assert isinstance(payload["remediation_backlog"], list)


def test_render_dispatches_on_format(result):
    assert render(result, format="markdown").startswith("# ACRF Assessment")
    json.loads(render(result, format="json"))  # should not raise


def test_render_unknown_format_raises(result):
    with pytest.raises(ValueError, match="Unknown format"):
        render(result, format="xml")  # type: ignore[arg-type]
