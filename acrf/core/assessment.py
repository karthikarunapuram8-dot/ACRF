"""The ACRF assessment engine."""

from __future__ import annotations

from acrf.core.models import (
    AssessmentResult,
    Domain,
    DomainResult,
    Evidence,
    MaturityLevel,
    System,
)

# Per-level control-objective requirements. An assessment awards the highest
# level for which ALL listed control objectives have at least one evidence
# artifact attached. The methodology document is the source of truth for what
# each control objective means; this table encodes only the "evidence present"
# dependency graph.
#
# Keyed by (Domain, level) -> required control objective codes.
LEVEL_REQUIREMENTS: dict[tuple[Domain, int], list[str]] = {
    (Domain.IDENTITY_AUTHENTICATION, 1): ["I-1"],
    (Domain.IDENTITY_AUTHENTICATION, 2): ["I-1", "I-2"],
    (Domain.IDENTITY_AUTHENTICATION, 3): ["I-1", "I-2", "I-3"],
    (Domain.IDENTITY_AUTHENTICATION, 4): ["I-1", "I-2", "I-3", "I-4"],
    (Domain.INTENT_AUTHORIZATION, 1): ["A-1"],
    (Domain.INTENT_AUTHORIZATION, 2): ["A-1", "A-2"],
    (Domain.INTENT_AUTHORIZATION, 3): ["A-1", "A-2", "A-3"],
    (Domain.INTENT_AUTHORIZATION, 4): ["A-1", "A-2", "A-3", "A-4"],
    (Domain.MESSAGE_INTEGRITY_CONFIDENTIALITY, 1): ["M-1"],
    (Domain.MESSAGE_INTEGRITY_CONFIDENTIALITY, 2): ["M-1", "M-2"],
    (Domain.MESSAGE_INTEGRITY_CONFIDENTIALITY, 3): ["M-1", "M-2", "M-3"],
    (Domain.MESSAGE_INTEGRITY_CONFIDENTIALITY, 4): ["M-1", "M-2", "M-3", "M-4"],
    (Domain.BEHAVIORAL_BOUNDARIES, 1): ["B-1"],
    (Domain.BEHAVIORAL_BOUNDARIES, 2): ["B-1"],  # L2 adds calibration; evidence is still B-1-shaped
    (Domain.BEHAVIORAL_BOUNDARIES, 3): ["B-1", "B-2"],
    (Domain.BEHAVIORAL_BOUNDARIES, 4): ["B-1", "B-2", "B-3", "B-4"],
    (Domain.OBSERVABILITY_ACCOUNTABILITY, 1): ["O-1"],
    (Domain.OBSERVABILITY_ACCOUNTABILITY, 2): ["O-1", "O-2"],
    (Domain.OBSERVABILITY_ACCOUNTABILITY, 3): ["O-1", "O-2", "O-3"],
    (Domain.OBSERVABILITY_ACCOUNTABILITY, 4): ["O-1", "O-2", "O-3", "O-4"],
}


# Per-system criticality weighting signals. Systems with cross-boundary
# channels and high-blast-radius actions weight Domains 3 and 4 higher when
# producing the remediation backlog.
def _domain_criticality(system: System) -> dict[Domain, float]:
    base = {d: 1.0 for d in Domain}

    if system.cross_boundary_channels():
        base[Domain.IDENTITY_AUTHENTICATION] += 0.5
        base[Domain.MESSAGE_INTEGRITY_CONFIDENTIALITY] += 0.5

    high_risk = system.high_blast_radius_actions()
    if high_risk:
        base[Domain.INTENT_AUTHORIZATION] += 0.5
        base[Domain.BEHAVIORAL_BOUNDARIES] += 1.0

    # Irreversible high-blast-radius actions specifically elevate Domain 4.
    irreversible_high = [
        (c, a) for c, a in high_risk if not a.reversible
    ]
    if irreversible_high:
        base[Domain.BEHAVIORAL_BOUNDARIES] += 0.5

    return base


class Assessment:
    """Run an ACRF assessment against a loaded system."""

    def __init__(self, system: System):
        self.system = system

    def run(self) -> AssessmentResult:
        results = [self._assess_domain(d) for d in Domain]
        backlog = self._build_backlog(results)
        return AssessmentResult(
            system_name=self.system.name,
            acrf_version=self.system.acrf_version,
            assessment_date=self.system.assessment_date,
            domain_results=results,
            remediation_backlog=backlog,
        )

    def _assess_domain(self, domain: Domain) -> DomainResult:
        evidence = self.system.evidence.get(domain)
        claimed = evidence.claimed_level if evidence else MaturityLevel.NONE

        awarded_int = 0
        gaps: list[str] = []
        notes: list[str] = []

        # Walk levels 1..4; award the highest level whose requirements are met.
        for level in range(1, 5):
            required = LEVEL_REQUIREMENTS.get((domain, level), [])
            missing = self._missing_objectives(evidence, required)
            if missing:
                gaps.append(
                    f"Level {level} requires evidence for {', '.join(required)}; "
                    f"missing: {', '.join(missing)}"
                )
                break
            awarded_int = level

        awarded = MaturityLevel(awarded_int)

        if awarded < claimed:
            notes.append(
                f"Claimed level {claimed.value} is not supported by available "
                f"evidence; awarded level {awarded.value}."
            )

        # Domain-specific sanity check: systems with high-blast-radius actions
        # should not reach level >= 2 without B-1 evidence being calibrated. We
        # can't verify calibration from file alone, but we can flag it.
        if (
            domain == Domain.BEHAVIORAL_BOUNDARIES
            and awarded >= MaturityLevel.DEFINED
            and self.system.high_blast_radius_actions()
        ):
            notes.append(
                "System has high-blast-radius actions; verify that B-1 "
                "evidence reflects calibration to blast radius, not just "
                "presence of rate limits."
            )

        return DomainResult(
            domain=domain,
            claimed_level=claimed,
            awarded_level=awarded,
            gaps=gaps,
            notes=notes,
        )

    @staticmethod
    def _missing_objectives(
        evidence: Evidence | None, required: list[str]
    ) -> list[str]:
        if evidence is None:
            return list(required)
        covered = {a.control_objective for a in evidence.artifacts}
        return [r for r in required if r not in covered]

    def _build_backlog(self, results: list[DomainResult]) -> list[str]:
        criticality = _domain_criticality(self.system)
        # Prioritize by (gap_size * criticality), descending.
        scored: list[tuple[float, DomainResult]] = []
        for r in results:
            target = 4  # target level for backlog purposes
            gap_size = target - r.awarded_level.value
            if gap_size <= 0:
                continue
            priority = gap_size * criticality[r.domain]
            scored.append((priority, r))

        scored.sort(key=lambda x: x[0], reverse=True)

        backlog: list[str] = []
        for priority, r in scored:
            next_level = r.awarded_level.value + 1
            required = LEVEL_REQUIREMENTS.get((r.domain, next_level), [])
            missing = self._missing_objectives(
                self.system.evidence.get(r.domain), required
            )
            if missing:
                backlog.append(
                    f"{r.domain.display_name}: advance from level "
                    f"{r.awarded_level.value} to {next_level} by providing "
                    f"evidence for {', '.join(missing)} "
                    f"(priority score {priority:.1f})"
                )
            else:
                backlog.append(
                    f"{r.domain.display_name}: advance from level "
                    f"{r.awarded_level.value} to {next_level} "
                    f"(priority score {priority:.1f})"
                )
        return backlog
