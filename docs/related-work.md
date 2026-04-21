# Related Work

ACRF is designed to sit alongside, not replace, existing bodies of work on AI and agent security. This document maps ACRF's five domains to adjacent frameworks and explains the gap ACRF is intended to fill.

## The gap ACRF addresses

Existing frameworks cover two well-defined surfaces:

- **The model surface** — adversarial inputs, prompt injection, data poisoning, model theft, membership inference. Well-covered by MITRE ATLAS, NIST AI 100-2, and OWASP Top 10 for LLM Applications.
- **The application surface** — the APIs, identities, network paths, and data stores on which agents run. Well-covered by traditional AppSec, OWASP API Top 10, and zero-trust architectures.

Agent-to-agent communication falls between them. It is not a model-internal problem — the model isn't under attack, and no adversarial input is necessarily present. It is not a conventional API problem — the caller is itself an autonomous decision-maker, not a deterministic client, so the risk profile is different. ACRF names this space and provides structure for it.

## Mapping to adjacent frameworks

The following tables map each ACRF domain to the nearest equivalents in major existing frameworks. Overlap indicates alignment, not duplication — the ACRF domain typically carves a narrower, agent-communication-specific scope out of the broader framework concept.

### Identity & Authentication (ACRF Domain 1)

| Framework | Nearest equivalent | Relationship |
|-----------|---------------------|---------------|
| NIST AI RMF | "Govern" function — accountability structures | ACRF specializes to agent-identity vs. user-identity distinction |
| MITRE ATLAS | Initial Access techniques | ACRF covers the defense side of what ATLAS describes as attacker behavior |
| OWASP Top 10 for LLMs | LLM05: Supply Chain Vulnerabilities (partial) | ACRF covers runtime authentication, not build-time supply chain |
| Google SAIF | Element: "Expand strong security foundations" | ACRF provides operational specificity for the agent case |
| Zero Trust (NIST SP 800-207) | PE.1 — Identity for every subject | ACRF treats the agent as a first-class subject |

### Intent & Authorization (ACRF Domain 2)

| Framework | Nearest equivalent | Relationship |
|-----------|---------------------|---------------|
| NIST AI RMF | "Manage" function — risk management for AI | ACRF provides the per-action authorization lens specifically |
| OWASP Top 10 for LLMs | LLM08: Excessive Agency | Direct overlap; ACRF operationalizes how to reduce agency |
| OWASP API Top 10 | API1: Broken Object Level Authorization, API5: Broken Function Level Authorization | ACRF extends these to the agent caller case |
| Google SAIF | Element: "Automate defenses" | Partial overlap on policy-based controls |

### Message Integrity & Confidentiality (ACRF Domain 3)

| Framework | Nearest equivalent | Relationship |
|-----------|---------------------|---------------|
| NIST SP 800-53 | SC-8, SC-13 — transmission confidentiality and integrity | ACRF inherits these controls and adds per-message requirements |
| OWASP API Top 10 | API8: Security Misconfiguration (partial) | ACRF specifies agent-specific protection requirements |
| Zero Trust (NIST SP 800-207) | "Protect data in transit" | Direct alignment |

### Behavioral Boundaries (ACRF Domain 4)

| Framework | Nearest equivalent | Relationship |
|-----------|---------------------|---------------|
| OWASP Top 10 for LLMs | LLM08: Excessive Agency (partial) | ACRF contributes the blast-radius and cascade-depth constructs |
| NIST AI RMF | "Measure" function — measuring AI system risks | ACRF provides measurable envelopes |
| MITRE ATLAS | Impact techniques | ACRF provides defensive envelopes that bound impact |

Domain 4 is where ACRF contributes most that is not already well-represented in existing frameworks: the explicit articulation of *cascade depth* as a control surface and *fail-closed under stress* as a required property, framed specifically for multi-agent systems.

### Observability & Accountability (ACRF Domain 5)

| Framework | Nearest equivalent | Relationship |
|-----------|---------------------|---------------|
| NIST AI RMF | "Manage" — documentation and traceability | ACRF specifies cascade-aware log linkage |
| NIST SP 800-53 | AU family — audit and accountability | ACRF inherits and specializes to A2A flows |
| Google SAIF | Element: "Extend detection and response" | Partial alignment |

## Choosing between ACRF and adjacent frameworks

Use **ACRF** when the question is: *"Are the conversations between our agents themselves safe, and can we prove it?"*

Use **OWASP Top 10 for LLMs** when the question is: *"Are the individual LLM-backed components in our system protected against known attack classes?"*

Use **MITRE ATLAS** when the question is: *"What does the attacker lifecycle against ML systems look like, and where are we exposed in that lifecycle?"*

Use **NIST AI RMF** when the question is: *"What is our organizational AI risk management program, and how do we govern it?"*

Use **Google SAIF** when the question is: *"What principles should guide our secure AI development across the full stack?"*

In practice, a mature program will use several of these together. ACRF is intended to be the specific, narrow, operationalizable piece that covers the A2A communication layer.
