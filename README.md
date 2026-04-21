# ACRF — Agent Communication Risk Framework

**A risk methodology for securing agent-to-agent (A2A) communications. ACRF identifies the security gap between MCP and A2A protocols and provides a cross-framework mapping — connecting the OWASP Agentic AI Top 10 and OWASP MCP Top 10 through the agent communication layer — with AIVSS severity scoring and concrete defense patterns.**

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![CI](https://github.com/kannasekar-alt/acrf/actions/workflows/ci.yml/badge.svg)](https://github.com/kannasekar-alt/acrf/actions/workflows/ci.yml)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

---

## Origin

ACRF was introduced at **RSA Conference 2026** in the virtual seminar *"My AI Will Call Your AI: Securing Agent-to-Agent Communication"* by **Kanna Sekar** (Google) and **Ravi Karthick Sankara Narayanan** (Deloitte). [RSAC session listing](https://www.rsaconference.com/Library/virtual-seminar/hds-22-agentic-ai-challenges-increased-autonomy)

## What is ACRF?

As autonomous AI agents begin communicating with other agents — placing orders, negotiating, sharing context, invoking tools — the attack surface shifts. Existing AI security work focuses on *model* risks (prompt injection, jailbreaks, data leakage) or *infrastructure* risks (the stack that runs the model). MCP secures what agents *can do* at the tool boundary. A2A secures how agents *talk* at the protocol layer. But the space between these protocols — where misaligned decisions cascade across agent chains, where implicit trust enables privilege abuse, and where safety controls can be disabled via the same APIs they protect — is where real-world attacks land.

**ACRF addresses this gap.** It defines **10 critical risk dimensions** for agent-to-agent communication security. Each dimension is cross-mapped to the OWASP Agentic AI Top 10 (ASI) and OWASP MCP Top 10, scored with AIVSS (AI Vulnerability Severity Scoring), and paired with a concrete defense pattern. The cross-framework mapping is the methodology: practitioners get one unified view across three bodies of work rather than navigating each in isolation.

ACRF is designed to be:

- **Cross-framework, not siloed.** Each risk dimension maps directly to OWASP ASI and OWASP MCP entries with AIVSS severity scores. One assessment covers three frameworks.
- **Actionable from day one.** Ten risk dimensions, a scoring rubric, a CLI, and machine-readable reports.
- **Evidence-producing.** Assessments generate reports suitable for audits, procurement, and regulatory evidence.

## The 10 ACRF Risk Dimensions

| # | Risk Dimension | OWASP ASI | OWASP MCP | AIVSS | Defense Pattern |
|---|----------------|-----------|-----------|-------|-----------------|
| 01 | **Implicit Trust Between Agents** | ASI07 Insecure Inter-Agent | MCP07 Insufficient Auth | Critical (9.2) | Warrant delegation, mTLS, signed Agent Cards |
| 02 | **No Standard Agent Identity** | ASI03 Identity & Privilege | MCP01 Token Mismanagement | Critical (9.0) | Agent Naming Service, OAuth 2.1, scoped tokens |
| 03 | **MCP Server Sprawl** | ASI04 Supply Chain Vulns | MCP09 Shadow MCP Servers | High (8.4) | Agent inventory, mcp-scan, AIBOM |
| 04 | **Memory Poisoning** | ASI06 Memory & Context | MCP06 Intent Flow Subversion | Critical (9.1) | Namespace isolation, contextual integrity |
| 05 | **Supply Chain Toxicity** | ASI04 Supply Chain Vulns | MCP03, MCP04 Tool Poisoning | Critical (9.3) | Lock dependency versions, skill-scanner |
| 06 | **Config Files = Execution Vectors** | ASI05 Unexpected Code Exec | MCP05 Command Injection | High (8.7) | Sandboxing, read-only configs |
| 07 | **Multi-Turn Defense Collapse** | ASI01 Goal Hijack | MCP06 Intent Flow Subversion | Critical (9.4) | Deterministic intermediaries, session limits |
| 08 | **Cascading Failure Blindness** | ASI08 Cascading Failures | MCP08 Lack of Audit | High (8.5) | Circuit breakers, agent-aware SIEM |
| 09 | **Semantic Bypass** | ASI09 Human-Agent Trust | MCP10 Context Over-Sharing | High (8.6) | Guardian agents, intent validation |
| 10 | **Safety Controls Not Self-Protecting** | ASI10 Rogue Agents | MCP02 Privilege Escalation | Critical (9.5) | Least agency, immutable guardrails |

*AIVSS scores reflect worst-case deployment: autonomous agents, full tool access, no guardrails in place. See [`docs/methodology.md`](docs/methodology.md) for scoring methodology and per-dimension evidence requirements.*

## Quickstart

```bash
pip install acrf

# Run an assessment against a declarative system description
acrf assess examples/travel-booking-agents.yaml

# Generate a human-readable report
acrf report examples/travel-booking-agents.yaml --format markdown -o report.md

# Validate that a system description conforms to the ACRF schema
acrf validate examples/travel-booking-agents.yaml
```

Or in Python:

```python
from acrf import Assessment, load_system

system = load_system("examples/travel-booking-agents.yaml")
result = Assessment(system).run()
print(result.summary())
```

## Why ACRF exists

In production multi-agent deployments, three categories of failure keep recurring — each addressed by specific ACRF dimensions:

1. **Implicit trust between agents** (dimensions 01, 02). Agent A trusts messages from Agent B because they share a deployment, not because B authenticated. Without standard agent identity or cryptographic verification, session smuggling and credential abuse are trivial.
2. **Uncontrolled delegation and scope creep** (dimensions 07, 10). An agent that can read a record can usually also delete it, because authorization is modeled on the human user, not on the agent-action pair. Multi-turn interactions erode single-turn safety checks, and safety controls can be disabled via the same APIs they protect.
3. **Untraceable cascades** (dimensions 08, 09). Agent A calls B calls C calls D; when D does something wrong, there is no practical way to reconstruct whose intent initiated the chain. Semantic-layer attacks are invisible to network firewalls, and SIEM tools cannot establish causal chain visibility across agent boundaries.

ACRF names these failure modes, provides a structured way to test for them, and produces evidence that a given multi-agent system has — or has not — addressed each.

## Who should use this

- **Security architects** reviewing a proposed multi-agent system before deployment.
- **Red teams** looking for a structured target surface beyond prompt injection.
- **Procurement and risk teams** evaluating vendor agents that will interact with internal agents.
- **Standards and policy authors** looking for a vocabulary to describe A2A risk.

## Status

ACRF v0.1 was presented at RSA Conference 2026. The methodology is stable; the reference tool is usable and evolving. Feedback, issues, and PRs are genuinely welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

## Citation

If you reference ACRF in a paper, talk, blog post, or policy document, please cite it:

```bibtex
@misc{acrf2026,
  author       = {Sekar, Kannappan and Sankara Narayanan, Ravi Karthick},
  title        = {ACRF: Agent Communication Risk Framework},
  year         = {2026},
  howpublished = {\url{https://github.com/kannasekar-alt/acrf}},
  note         = {Presented at RSA Conference 2026. Version 0.1}
}
```

See [CITATION.cff](CITATION.cff) for machine-readable citation metadata.

## Related work

ACRF is designed to sit alongside, not replace, existing bodies of work. See [`docs/related-work.md`](docs/related-work.md) for a mapping to MITRE ATLAS, OWASP Top 10 for LLM Applications, OWASP Agentic AI Top 10, OWASP MCP Top 10, NIST AI RMF, and Google SAIF.

## License

Apache License 2.0 — see [LICENSE](LICENSE).

