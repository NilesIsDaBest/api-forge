# Devlog — api-forge

## 2026-12-19 — v0.1.0
- Consolidated `schema-bridge`, `spec-synth` into a single unified package `api-forge` with CLI `apiforge`.
- Namespaced each module under `api_forge.*` to avoid import collisions with standalone installs.
- Migrated all unit tests into a combined `tests/` suite.
