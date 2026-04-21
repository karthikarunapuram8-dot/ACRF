"""Data models for ACRF system descriptions and assessment results."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Domain(str, Enum):
    """The five ACRF assessment domains."""

    IDENTITY_AUTHENTICATION = "identity_authentication"
    INTENT_AUTHORIZATION = "intent_authorization"
    MESSAGE_INTEGRITY_CONFIDENTIALITY = "message_integrity_confidentiality"
    BEHAVIORAL_BOUNDARIES = "behavioral_boundaries"
    OBSERVABILITY_ACCOUNTABILITY = "observability_accountability"

    @property
    def display_name(self) -> str:
        return {
            Domain.IDENTITY_AUTHENTICATION: "Identity & Authentication",
            Domain.INTENT_AUTHORIZATION: "Intent & Authorization",
            Domain.MESSAGE_INTEGRITY_CONFIDENTIALITY: "Message Integrity & Confidentiality",
            Domain.BEHAVIORAL_BOUNDARIES: "Behavioral Boundaries",
            Domain.OBSERVABILITY_ACCOUNTABILITY: "Observability & Accountability",
        }[self]

    @property
    def short_code(self) -> str:
        return {
            Domain.IDENTITY_AUTHENTICATION: "I",
            Domain.INTENT_AUTHORIZATION: "A",
            Domain.MESSAGE_INTEGRITY_CONFIDENTIALITY: "M",
            Domain.BEHAVIORAL_BOUNDARIES: "B",
            Domain.OBSERVABILITY_ACCOUNTABILITY: "O",
        }[self]


class MaturityLevel(int, Enum):
    """The 0-4 ACRF maturity scale."""

    NONE = 0
    INITIAL = 1
    DEFINED = 2
    MANAGED = 3
    OPTIMIZED = 4


class BlastRadius(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Action:
    """An action invocable over an agent-to-agent channel."""

    name: str
    blast_radius: BlastRadius
    reversible: bool = True


@dataclass
class Agent:
    """An agent participating in the system."""

    id: str
    name: str
    role: str
    identity_scheme: str | None = None
    operates_on_behalf_of: str | None = None


@dataclass
class Channel:
    """A communication channel between two agents."""

    id: str
    sender: str
    receiver: str
    transport: str
    message_format: str | None = None
    crosses_trust_boundary: bool = False
    synchronous: bool = True
    actions: list[Action] = field(default_factory=list)


@dataclass
class TrustBoundary:
    id: str
    name: str
    description: str | None = None


@dataclass
class EvidenceArtifact:
    """A single piece of evidence supporting a control objective."""

    control_objective: str
    artifact: str
    description: str | None = None


@dataclass
class Evidence:
    """Evidence supplied for a single domain."""

    claimed_level: MaturityLevel
    artifacts: list[EvidenceArtifact] = field(default_factory=list)

    def artifacts_for(self, control_objective: str) -> list[EvidenceArtifact]:
        return [a for a in self.artifacts if a.control_objective == control_objective]


@dataclass
class System:
    """A complete ACRF system description."""

    acrf_version: str
    name: str
    description: str
    agents: list[Agent]
    channels: list[Channel]
    trust_boundaries: list[TrustBoundary] = field(default_factory=list)
    evidence: dict[Domain, Evidence] = field(default_factory=dict)
    owner: str | None = None
    assessment_date: str | None = None

    def agent_by_id(self, agent_id: str) -> Agent | None:
        return next((a for a in self.agents if a.id == agent_id), None)

    def cross_boundary_channels(self) -> list[Channel]:
        return [c for c in self.channels if c.crosses_trust_boundary]

    def high_blast_radius_actions(self) -> list[tuple[Channel, Action]]:
        result = []
        for channel in self.channels:
            for action in channel.actions:
                if action.blast_radius in (BlastRadius.HIGH, BlastRadius.CRITICAL):
                    result.append((channel, action))
        return result


@dataclass
class DomainResult:
    """The result of assessing a single domain."""

    domain: Domain
    claimed_level: MaturityLevel
    awarded_level: MaturityLevel
    gaps: list[str]
    notes: list[str] = field(default_factory=list)


@dataclass
class AssessmentResult:
    """The full result of an ACRF assessment."""

    system_name: str
    acrf_version: str
    assessment_date: str | None
    domain_results: list[DomainResult]
    remediation_backlog: list[str]

    def get(self, domain: Domain) -> DomainResult:
        return next(r for r in self.domain_results if r.domain == domain)

    def overall_score(self) -> float:
        """Mean of awarded levels across all domains."""
        if not self.domain_results:
            return 0.0
        return sum(r.awarded_level for r in self.domain_results) / len(self.domain_results)

    def summary(self) -> str:
        lines = [f"ACRF Assessment — {self.system_name}"]
        lines.append(f"Methodology v{self.acrf_version}")
        if self.assessment_date:
            lines.append(f"Assessed: {self.assessment_date}")
        lines.append("")
        for r in self.domain_results:
            marker = "=" if r.awarded_level == r.claimed_level else "▼"
            lines.append(
                f"  [{marker}] {r.domain.display_name:42s} "
                f"claimed {r.claimed_level.value}  awarded {r.awarded_level.value}"
            )
        lines.append("")
        lines.append(f"Overall mean: {self.overall_score():.2f}")
        return "\n".join(lines)
