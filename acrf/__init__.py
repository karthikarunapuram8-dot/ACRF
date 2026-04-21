"""
ACRF  - Agent Communication Risk Framework

A cross-framework risk methodology for securing agent-to-agent (A2A)
communications, mapping OWASP Agentic Top 10 and OWASP MCP Top 10
through the agent communication layer with AIVSS severity scoring.

See https://github.com/kannasekar-alt/acrf for documentation.
"""

from acrf.core.assessment import Assessment
from acrf.core.loader import load_system
from acrf.core.models import (
    Action,
    Agent,
    AssessmentResult,
    BlastRadius,
    Channel,
    DimensionResult,
    Domain,
    DomainResult,
    Evidence,
    EvidenceArtifact,
    MaturityLevel,
    RiskDimension,
    System,
    TrustBoundary,
)

__version__ = "0.1.0"
__all__ = [
    # Core model types
    "Action",
    "Agent",
    "BlastRadius",
    "Channel",
    "Evidence",
    "EvidenceArtifact",
    "System",
    "TrustBoundary",
    # Enums and result types
    "RiskDimension",
    "Domain",          # backward-compat alias
    "MaturityLevel",
    "AssessmentResult",
    "DimensionResult",
    "DomainResult",    # backward-compat alias
    # Assessment and loading
    "Assessment",
    "load_system",
]
