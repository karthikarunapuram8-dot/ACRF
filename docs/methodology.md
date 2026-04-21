# ACRF Methodology v0.1

**Agent Communication Risk Framework — Methodology Specification**

*Status: Draft for public comment. Version 0.1, released April 2026.*

---

## 1. Purpose and scope

ACRF is a methodology for assessing the security risk posture of **agent-to-agent (A2A) communications** in systems where autonomous or semi-autonomous AI agents exchange messages that influence each other's behavior.

ACRF is in scope for:

- Systems where two or more AI agents exchange structured messages (tool calls, natural-language requests, function invocations, event streams) and one or more agents takes action based on those messages.
- Systems that span trust boundaries — e.g., an internal agent invoking an external agent, a first-party agent invoking a third-party agent, or a user-scoped agent invoking a service-scoped agent.
- Both synchronous (request/response) and asynchronous (event/queue) agent communication.

ACRF is **out of scope** for:

- Single-agent security (covered well by OWASP Top 10 for LLM Applications, MITRE ATLAS).
- The underlying model's adversarial robustness (covered by NIST AI 100-2, academic adversarial ML literature).
- Non-agent API security (covered by OWASP API Top 10, existing AppSec practice).

ACRF is designed to be **complementary** to those bodies of work. A mapping is provided in [`related-work.md`](related-work.md).

## 2. Assumptions and definitions

**Agent.** A software component that (a) accepts inputs in a non-trivial language (typically natural language or structured intent), (b) makes autonomous decisions about what actions to take in response, and (c) can invoke tools, other agents, or external systems.

**Communication.** Any message passed from one agent (the *sender*) to another agent (the *receiver*) with the expectation that the receiver may act on it. This includes direct function/tool invocations, natural-language requests, and event notifications.

**Trust boundary.** A line across which a message's trustworthiness cannot be assumed to be the same on both sides. Examples: tenant boundary, organizational boundary, user-scope boundary, network boundary.

**Assessment.** The application of ACRF to a concrete system, producing a maturity score per domain and a remediation backlog.

## 3. The five domains

ACRF organizes A2A communication risk into five domains. Each domain is defined by a **risk it addresses**, a set of **control objectives**, **evidence requirements**, and a **0–4 maturity scale**.

The domains are deliberately orthogonal: a system can be strong in one and weak in another, and the remediations are largely independent.

### 3.1 Domain 1 — Identity & Authentication

*Risk addressed: an agent receives a message purporting to be from another agent, acts on it, and the claim of origin was false.*

**Control objectives:**

- **I-1.** Every agent has a cryptographically verifiable identity, distinct from the identity of the human user (if any) on whose behalf it acts.
- **I-2.** Every inbound message carries authentication material that the receiver independently verifies before acting.
- **I-3.** Identity material is rotated on a defined schedule and revocable on compromise.
- **I-4.** Agent identity is distinguishable from user identity in logs and authorization decisions.

**Evidence requirements:**

- Identity provisioning records, rotation schedule, revocation procedure.
- Logs showing authentication verification (not merely assertion) on receipt.
- A worked example of a revocation exercise.

**Maturity scale:**

| Level | Description |
|-------|-------------|
| 0 | Agents have no distinct identity; messages are trusted by network position. |
| 1 | Agents have identity, but receivers do not verify inbound authentication. |
| 2 | Inbound authentication is verified, but identity is static and not rotated. |
| 3 | Authentication is verified, identity is rotated, and revocation is tested. |
| 4 | Level 3 plus agent identity is consistently distinguished from user identity in authorization and audit. |

### 3.2 Domain 2 — Intent & Authorization

*Risk addressed: an agent authenticates correctly but then requests an action it should not be permitted to take, and the receiver performs it anyway.*

**Control objectives:**

- **A-1.** Every action invocable via A2A message is bound to an authorization policy that considers both the caller agent's identity and the specific action requested.
- **A-2.** Authorization decisions are based on least privilege — an agent that can read is not, by default, permitted to write.
- **A-3.** Delegated authority from a human user is scoped and time-limited; an agent cannot silently escalate beyond the user's original grant.
- **A-4.** Authorization policies are expressed in a form that can be audited independently of the code that enforces them.

**Evidence requirements:**

- A policy document enumerating agent-action pairs and their permitted/denied status.
- Test cases showing denial of actions outside the policy.
- A record of the last review of authorization policies.

**Maturity scale:**

| Level | Description |
|-------|-------------|
| 0 | No distinct A2A authorization; authenticated agents can invoke any action. |
| 1 | Coarse-grained authorization (e.g., agent class) exists. |
| 2 | Per-action authorization exists and is enforced. |
| 3 | Authorization considers delegation scope from the human user. |
| 4 | Level 3 plus independently auditable policy expression and periodic review. |

### 3.3 Domain 3 — Message Integrity & Confidentiality

*Risk addressed: a message is modified in transit, replayed, or read by a party that should not have visibility into it.*

**Control objectives:**

- **M-1.** Messages are protected against modification in transit by a cryptographic mechanism the receiver verifies.
- **M-2.** Replay of a previously valid message is detected and rejected.
- **M-3.** Messages containing sensitive content are protected against disclosure to parties outside the intended receiver set.
- **M-4.** Message payloads are logged and retained in a form that preserves integrity evidence for the retention period.

**Evidence requirements:**

- Transport-layer and/or message-layer protection configuration.
- Replay-window or nonce-tracking implementation.
- Data classification mapping for message payloads.
- Retention policy and integrity-preservation method for message logs.

**Maturity scale:**

| Level | Description |
|-------|-------------|
| 0 | Messages are unprotected; integrity and confidentiality rely on network trust. |
| 1 | Transport-layer protection exists but is not independently verified per-message. |
| 2 | Per-message integrity is verified and replay is detected. |
| 3 | Level 2 plus confidentiality is enforced against non-intended receivers. |
| 4 | Level 3 plus message-log integrity is preserved for the full retention period. |

### 3.4 Domain 4 — Behavioral Boundaries

*Risk addressed: an agent receives a valid, authorized message and, as a result, takes an action whose effect is outside the envelope the system owner would accept — because no enforced envelope exists.*

This is the domain that existing API and AppSec practice least covers, because pre-agent systems rarely needed it: a conventional API either exposed an action or it didn't. Agents introduce a new failure mode where the action *exists*, the caller is *authorized*, and the outcome is still unacceptable (e.g., an agent authorized to purchase items purchases 10,000 of them; an agent authorized to send email sends 50,000 in an hour).

**Control objectives:**

- **B-1.** Rate limits, volume limits, and value limits are enforced on agent-initiated actions and are calibrated to the action's blast radius.
- **B-2.** Irreversible or high-consequence actions require a secondary gate (human approval, a second-agent attestation, or a cooling-off window).
- **B-3.** The system defines and enforces a maximum *cascade depth* — the number of A2A hops an initiating request may traverse before requiring re-authorization.
- **B-4.** Behavioral boundaries degrade safely: when a limit is hit, the system fails closed rather than silently relaxing the limit.

**Evidence requirements:**

- Documented limits per action class, with rationale.
- Test cases exercising limit enforcement and fail-closed behavior.
- A record of cascade-depth enforcement in a representative flow.

**Maturity scale:**

| Level | Description |
|-------|-------------|
| 0 | No behavioral boundaries beyond those of the underlying APIs. |
| 1 | Ad hoc rate limits exist but are not calibrated to blast radius. |
| 2 | Rate, volume, and value limits are calibrated to action blast radius and tested. |
| 3 | Level 2 plus secondary gates on high-consequence actions. |
| 4 | Level 3 plus enforced maximum cascade depth and fail-closed behavior under stress. |

### 3.5 Domain 5 — Observability & Accountability

*Risk addressed: something goes wrong, and there is no practical way to reconstruct what happened, in what order, with what intent, and on whose behalf.*

**Control objectives:**

- **O-1.** Every A2A message generates a log entry that identifies the sender agent, receiver agent, initiating human (if any), timestamp, and action requested.
- **O-2.** Log entries are linked across agent hops such that a full cascade can be reconstructed from any single action.
- **O-3.** Logs are protected against modification by parties who could benefit from modifying them.
- **O-4.** A human can, in practice (not just in principle), answer the question "what caused this agent to do this?" within a bounded time.

**Evidence requirements:**

- Log schema and sample entries.
- A worked reconstruction of a multi-hop cascade from logs.
- Log-integrity protection mechanism.
- The organization's target MTTR for reconstructing an agent-action cause, and evidence that target has been met.

**Maturity scale:**

| Level | Description |
|-------|-------------|
| 0 | A2A messages are not systematically logged. |
| 1 | A2A messages are logged but cannot be linked across hops. |
| 2 | Logs span cascades and can be queried to reconstruct a flow. |
| 3 | Level 2 plus log-integrity protection against insider modification. |
| 4 | Level 3 plus a tested MTTR for cause reconstruction, and the target is met in practice. |

## 4. Assessment procedure

An ACRF assessment proceeds in four steps:

1. **Scope.** Define the system under assessment: which agents, which communication channels, which trust boundaries. Capture this in an ACRF system description file (see [`specs/system-description.schema.json`](../specs/system-description.schema.json)).

2. **Evidence collection.** For each domain, gather the evidence required to claim a maturity level. The assessor does not assign a level based on self-report; the evidence must exist and be reviewed.

3. **Scoring.** Assign the maturity level per domain that is the highest level for which evidence fully supports the claim. Partial evidence drops the level by one.

4. **Reporting.** Produce the ACRF report: per-domain level, evidence register, and a prioritized remediation backlog ordered by the gap between current and target level, weighted by domain criticality for the system in question.

The reference tool (`acrf assess`, `acrf report`) automates steps 3 and 4 given a system description and evidence file.

## 5. Governance of the methodology

This methodology is versioned. Breaking changes to domain definitions or maturity scales will be released under a new minor version and announced via the repository's release notes. Non-breaking clarifications (examples, evidence suggestions, wording) may be released as patch versions. See [`docs/governance.md`](governance.md) for the full process.

## 6. What ACRF deliberately does not do

- **ACRF does not certify.** There is no ACRF certification, no ACRF auditor accreditation, and no "ACRF compliant" badge. A published assessment is a point-in-time evidence-backed claim about a specific system; it is not a standing certification.
- **ACRF does not mandate specific technologies.** The control objectives are technology-neutral. mTLS, signed JWTs, and OPA-style policy engines are examples of how to meet an objective, not requirements.
- **ACRF does not replace threat modeling.** A full security program still requires threat modeling, adversarial testing, and incident response. ACRF is a lens, not a program.

## 7. Acknowledgments

ACRF draws on and credits prior work including MITRE ATLAS, OWASP Top 10 for LLM Applications, NIST AI RMF, Google's Secure AI Framework (SAIF), and the broader zero-trust literature. A detailed mapping is maintained in [`related-work.md`](related-work.md).
