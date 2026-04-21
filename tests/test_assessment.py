"""Tests for the ACRF assessment engine."""

from __future__ import annotations

from pathlib import Path

from acrf.core.assessment import Assessment
from acrf.core.loader import load_system
from acrf.core.models import (
    Action,
    Agent,
    BlastRadius,
    Channel,
    Domain,
    Evidence,
    EvidenceArtifact,
    MaturityLevel,
    System,
)

EXAMPLE = Path(__file__).parent.parent / "examples" / "travel-booking-agents.yaml"


def _minimal_system(
    evidence: dict[Domain, Evidence] | None = None,
    channels: list[Channel] | None = None,
) -> System:
    default_channels = [
        Channel(
            id="ch1",
            sender="a",
            receiver="b",
            transport="https",
            actions=[Action(name="do", blast_radius=BlastRadius.LOW)],
        )
    ]
    return System(
        acrf_version="0.1",
        name="Test",
        description="Test system",
        agents=[
            Agent(id="a", name="A", role="orchestrator"),
            Agent(id="b", name="B", role="service_agent"),
        ],
        channels=channels or default_channels,
        evidence=evidence or {},
    )


def test_all_domains_score_zero_without_evidence():
    result = Assessment(_minimal_system()).run()
    for r in result.domain_results:
        assert r.awarded_level == MaturityLevel.NONE
        assert r.claimed_level == MaturityLevel.NONE
    assert result.overall_score() == 0.0


def test_evidence_for_i1_awards_level_1():
    evidence = {
        Domain.IDENTITY_AUTHENTICATION: Evidence(
            claimed_level=MaturityLevel.INITIAL,
            artifacts=[EvidenceArtifact(control_objective="I-1", artifact="x")],
        )
    }
    result = Assessment(_minimal_system(evidence=evidence)).run()
    ident = result.get(Domain.IDENTITY_AUTHENTICATION)
    assert ident.awarded_level == MaturityLevel.INITIAL


def test_missing_prerequisite_caps_level():
    # Claim level 3 but only provide I-2 and I-3 evidence (missing I-1).
    evidence = {
        Domain.IDENTITY_AUTHENTICATION: Evidence(
            claimed_level=MaturityLevel.MANAGED,
            artifacts=[
                EvidenceArtifact(control_objective="I-2", artifact="x"),
                EvidenceArtifact(control_objective="I-3", artifact="y"),
            ],
        )
    }
    result = Assessment(_minimal_system(evidence=evidence)).run()
    ident = result.get(Domain.IDENTITY_AUTHENTICATION)
    # Level 1 requires I-1, which is missing.
    assert ident.awarded_level == MaturityLevel.NONE
    assert any("I-1" in gap for gap in ident.gaps)


def test_claim_above_evidence_produces_note():
    evidence = {
        Domain.IDENTITY_AUTHENTICATION: Evidence(
            claimed_level=MaturityLevel.OPTIMIZED,
            artifacts=[EvidenceArtifact(control_objective="I-1", artifact="x")],
        )
    }
    result = Assessment(_minimal_system(evidence=evidence)).run()
    ident = result.get(Domain.IDENTITY_AUTHENTICATION)
    assert ident.awarded_level == MaturityLevel.INITIAL
    assert ident.claimed_level == MaturityLevel.OPTIMIZED
    assert any("not supported" in note for note in ident.notes)


def test_full_evidence_awards_level_4():
    evidence = {
        Domain.IDENTITY_AUTHENTICATION: Evidence(
            claimed_level=MaturityLevel.OPTIMIZED,
            artifacts=[
                EvidenceArtifact(control_objective=co, artifact=co)
                for co in ["I-1", "I-2", "I-3", "I-4"]
            ],
        )
    }
    result = Assessment(_minimal_system(evidence=evidence)).run()
    ident = result.get(Domain.IDENTITY_AUTHENTICATION)
    assert ident.awarded_level == MaturityLevel.OPTIMIZED


def test_bundled_example_scoring_matches_expected():
    system = load_system(EXAMPLE)
    result = Assessment(system).run()

    assert result.get(Domain.IDENTITY_AUTHENTICATION).awarded_level == MaturityLevel.MANAGED
    assert result.get(Domain.INTENT_AUTHORIZATION).awarded_level == MaturityLevel.DEFINED
    assert (
        result.get(Domain.MESSAGE_INTEGRITY_CONFIDENTIALITY).awarded_level
        == MaturityLevel.DEFINED
    )
    # B-1 evidence exists; per methodology, levels 1 and 2 both gate on B-1
    # evidence being present. L2 additionally requires calibration, which the
    # assessment cannot verify from file — hence the calibration review note.
    assert result.get(Domain.BEHAVIORAL_BOUNDARIES).awarded_level == MaturityLevel.DEFINED
    assert any(
        "calibration" in note
        for note in result.get(Domain.BEHAVIORAL_BOUNDARIES).notes
    )
    assert (
        result.get(Domain.OBSERVABILITY_ACCOUNTABILITY).awarded_level == MaturityLevel.DEFINED
    )


def test_backlog_prioritizes_higher_criticality_domain():
    # System with a high-blast-radius irreversible action should push Domain 4
    # (Behavioral Boundaries) up the priority list when both D4 and some other
    # domain have equal raw gaps.
    channels = [
        Channel(
            id="ch1",
            sender="a",
            receiver="b",
            transport="https",
            actions=[
                Action(name="transfer_funds", blast_radius=BlastRadius.CRITICAL, reversible=False)
            ],
        )
    ]
    result = Assessment(_minimal_system(channels=channels)).run()

    # First backlog item should reference Behavioral Boundaries.
    assert result.remediation_backlog
    assert "Behavioral Boundaries" in result.remediation_backlog[0]


def test_behavioral_boundaries_calibration_note_appears_when_warranted():
    # When the system has high-blast-radius actions AND reaches level >= 2 for
    # Domain 4, the assessor should see a note prompting calibration review.
    channels = [
        Channel(
            id="ch1",
            sender="a",
            receiver="b",
            transport="https",
            actions=[
                Action(name="book_flight", blast_radius=BlastRadius.HIGH, reversible=False)
            ],
        )
    ]
    evidence = {
        Domain.BEHAVIORAL_BOUNDARIES: Evidence(
            claimed_level=MaturityLevel.DEFINED,
            artifacts=[EvidenceArtifact(control_objective="B-1", artifact="x")],
        )
    }
    system = _minimal_system(evidence=evidence, channels=channels)
    result = Assessment(system).run()
    b = result.get(Domain.BEHAVIORAL_BOUNDARIES)
    assert b.awarded_level == MaturityLevel.DEFINED
    assert any("calibration" in note for note in b.notes)


def test_summary_is_renderable():
    result = Assessment(_minimal_system()).run()
    text = result.summary()
    assert "ACRF Assessment" in text
    assert "Identity & Authentication" in text
