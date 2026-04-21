# ACRF — Agent Communication Risk Framework

**A methodology and reference tooling for assessing and mitigating risk in agent-to-agent (A2A) communications.**

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![CI](https://github.com/OWNER/acrf/actions/workflows/ci.yml/badge.svg)](https://github.com/OWNER/acrf/actions/workflows/ci.yml)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

---

## What is ACRF?

As autonomous AI agents begin communicating with other agents — placing orders, negotiating, sharing context, invoking tools — the attack surface shifts. Existing AI security work focuses on *model* risks (prompt injection, jailbreaks, data leakage) or *infrastructure* risks (the stack that runs the model). **ACRF addresses the gap between them: the communication layer where agents talk to each other.**

ACRF is a **methodology** (how to assess A2A communication risk) plus a **reference tool** (an open-source Python implementation) so practitioners can adopt it immediately, not eventually.

It is designed to be:

- **Narrow enough to adopt tomorrow.** Five assessment domains, a scoring rubric, and a CLI.
- **Complementary to existing work.** Aligns with MITRE ATLAS, OWASP Top 10 for LLMs, NIST AI RMF, and Google's SAIF. Does not replace them.
- **Evidence-producing.** Assessments generate machine-readable reports suitable for audits, procurement, and regulatory evidence.

## The Five Assessment Domains

| # | Domain | Question it answers |
|---|--------|----------------------|
| 1 | **Identity & Authentication** | Can each agent prove who it is, and does the other side verify? |
| 2 | **Intent & Authorization** | Does the requesting agent have the right to ask for what it's asking? |
| 3 | **Message Integrity & Confidentiality** | Is the message tamper-evident and appropriately protected in transit and at rest? |
| 4 | **Behavioral Boundaries** | Are there enforced constraints on what the agent can do as a result of a message? |
| 5 | **Observability & Accountability** | Can a human reconstruct what happened, in what order, and why? |

Each domain has concrete control objectives, evidence requirements, and a 0–4 maturity scale. See [`docs/methodology.md`](docs/methodology.md) for the full rubric.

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

In production multi-agent deployments, three things keep going wrong:

1. **Implicit trust between agents.** Agent A trusts messages from Agent B because they share a deployment, not because B authenticated.
2. **Undifferentiated authorization.** An agent that can read a record can usually also delete it, because authorization is modeled on the human user, not on the agent-action pair.
3. **Untraceable cascades.** Agent A calls B calls C calls D; when D does something wrong, there is no practical way to reconstruct whose intent initiated the chain.

ACRF names these failure modes, provides a structured way to test for them, and produces evidence that a given multi-agent system has — or has not — addressed each.

## Who should use this

- **Security architects** reviewing a proposed multi-agent system before deployment.
- **Red teams** looking for a structured target surface beyond prompt injection.
- **Procurement and risk teams** evaluating vendor agents that will interact with internal agents.
- **Standards and policy authors** looking for a vocabulary to describe A2A risk.

## Status

ACRF is an early public release. The methodology is stable at v0.1; the reference tool is usable and evolving. Feedback, issues, and PRs are genuinely welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

## Citation

If you reference ACRF in a paper, talk, blog post, or policy document, please cite it:

```bibtex
@misc{acrf2026,
  author       = {Sekar, Kannappan},
  title        = {ACRF: Agent Communication Risk Framework},
  year         = {2026},
  howpublished = {\url{https://github.com/OWNER/acrf}},
  note         = {Version 0.1}
}
```

See [CITATION.cff](CITATION.cff) for machine-readable citation metadata.

## Related work

ACRF is designed to sit alongside, not replace, existing bodies of work. See [`docs/related-work.md`](docs/related-work.md) for a mapping to MITRE ATLAS, OWASP Top 10 for LLM Applications, NIST AI RMF, and Google SAIF.

## License

Apache License 2.0 — see [LICENSE](LICENSE).
