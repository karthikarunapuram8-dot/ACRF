# Changelog

All notable changes to ACRF — both the methodology and the reference tool — will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) applied to the methodology (see [docs/governance.md](docs/governance.md) for details).

## [0.1.0] — 2026-04-20

### Added

- **Methodology v0.1.** Five assessment domains with control objectives, evidence requirements, and 0–4 maturity scales:
  - Identity & Authentication
  - Intent & Authorization
  - Message Integrity & Confidentiality
  - Behavioral Boundaries
  - Observability & Accountability
- **Reference tool v0.1.0.** Python package with CLI (`acrf validate`, `acrf assess`, `acrf report`) and programmatic API (`Assessment`, `load_system`).
- **System description schema** (JSON Schema, draft 2020-12) for machine-readable system descriptions.
- **Example** — `examples/travel-booking-agents.yaml` plus a generated sample report.
- **Documentation** — methodology specification, adoption guide, governance model, related-work mapping.

### Notes

This is the initial public release of ACRF. The methodology is stable at v0.1 but expected to evolve based on practitioner feedback. Breaking changes to domain definitions or maturity scales will be released under a new minor version (see [docs/governance.md](docs/governance.md)).
