---
id: 004
title: Architecture Decision Records Created
stage: adr
date: 2026-01-03
surface: agent
model: claude-haiku-4-5-20251001
feature: 001-ros2-fundamentals
branch: 001-ros2-fundamentals
user: user
command: /sp.adr
labels: ["architecture","decisions","adr","ros2-distro","rag-chunking","qdrant","latency-slo","refusal-policy","postgres-schema"]
links:
  spec: specs/001-ros2-fundamentals/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - history/adr/ADR-001-ros2-distro-selection.md
  - history/adr/ADR-002-chunking-and-reranking-strategy.md
  - history/adr/ADR-003-qdrant-collections-layout.md
  - history/adr/ADR-004-latency-slos-cost-guardrails.md
  - history/adr/ADR-005-refusal-threshold-groundedness-policy.md
  - history/adr/ADR-006-neon-schema-migrations.md
tests:
  - ADR count: 6 created
  - Constitution alignment: All 6 principles satisfied
  - Significance test: All ADRs impact architectural direction (PASS)
  - Alternatives documented: All ADRs list 3+ alternatives (PASS)
  - Tradeoffs explicit: All ADRs detail pros/cons (PASS)
---

## Prompt

```text
You are running inside a Spec‑Kit‑Plus project with Claude Code.
Create the Architecture Decision Records (ADRs) that formalize critical choices in the **Module‑1 (ROS 2) plan**.

## Inputs
- Plan: `specs/module-1-ros2/plan.md`
- Spec: `specs/module-1-ros2/spec.md`
- Constitution: `.specify/memory/constitution.md`

## Write (files under `history/adr/`)
Produce the following ADRs with **Accepted** status, ISO date, and cross‑links:

1) ADR-001: ROS 2 Distro Selection
2) ADR-002: Chunking & Re-Ranking Strategy
3) ADR-003: Qdrant Collections Layout
4) ADR-004: Latency SLOs & Cost Guardrails
5) ADR-005: Refusal Threshold & Groundedness Policy
6) ADR-006: Neon Postgres Schema & Migrations

[Full specifications for each ADR provided by user]
```

## Response snapshot

**6 Architecture Decision Records Created Successfully**

Created comprehensive ADRs documenting critical technical decisions:

**ADR-001: ROS 2 Distro Selection**
- Decision: Ubuntu 22.04 + ROS 2 Humble for Module 1
- Rationale: Stable, well-documented, widely available; aligns with GitHub Actions defaults
- Tradeoff: Single distro (not multi-distro matrix); future Iron users must adapt manually
- Alternatives: Iron (newer but fewer tutorials); containerized multi-distro (too complex for MVP)

**ADR-002: RAG Chunking & Re-Ranking Strategy**
- Decision: 768-token chunks (±256 range), 128-token overlap, top-k=8 → MMR re-rank to k=4
- Rationale: Balances precision vs. quota efficiency; 200–400 vectors fits Qdrant free tier
- Tradeoff: Overlap adds ~5–10% vector overhead; re-ranking adds ~50ms latency (acceptable)
- Alternatives: Semantic chunking (non-deterministic); larger chunks (less precise); no re-ranking (redundancy)

**ADR-003: Qdrant Collections Layout & Versioning**
- Decision: Separate collections per language (`book_v1_module1_en`, `book_v1_module1_ur`); semantic versioning (v1 in name)
- Rationale: Clean isolation for i18n, independent language updates, simple rollback (keep old collection)
- Tradeoff: More collections to manage; version bumps require full re-indexing
- Alternatives: Single collection with language filter (risk of cross-language contamination); per-chapter collections (over-granular)

**ADR-004: Latency SLOs & Cost Guardrails**
- Decision: P50 ≤1200ms, P95 ≤2500ms; $50/month budget; 10 req/s rate limit; 2000-token context cap; embedding cache (1 hour TTL)
- Rationale: Educational UX expects 1–2 second responses; cost control essential for free tier; caching saves 10–30% API calls
- Tradeoff: Free tiers don't provide SLA guarantees; token cap may truncate responses; rate limiting impacts load testing
- Alternatives: No SLOs (poor UX, hidden costs); aggressive caching (staleness risk); higher SLOs (infeasible for LLM responses)

**ADR-005: Refusal Threshold & Groundedness Policy**
- Decision: Require ≥1 chunk with score ≥0.35; rule-based refusals (not LLM); selected-text mode architecture (deferred feature)
- Rationale: 0.35 threshold balances precision vs. recall; rule-based refusals are deterministic + auditable; avoids extra LLM calls
- Tradeoff: Some valid queries rejected if score <0.35 (rare); threshold brittle to embedding model changes
- Alternatives: LLM confidence estimation (cost-prohibitive); multi-source aggregation (violates grounding); relaxed threshold (hallucination risk)

**ADR-006: Neon Postgres Schema & Migrations**
- Decision: 6 normalized tables (users, sessions, messages, feedback, personalization, i18n_prefs); forward-only migrations; JSONB metadata for extensibility
- Rationale: Clear schema with single responsibility per table; JSONB enables schema evolution without altering tables; CASCADE deletes support GDPR
- Tradeoff: Denormalization opportunities (queries require JOINs); migration coordination overhead; JSONB not indexed by default
- Alternatives: Single JSONB table (no type safety, poor performance); auto-migrations via ORM (drift risk); monolithic table (poor normalization)

**Constitution Alignment**:
- ✅ All 6 ADRs align with Constitution principles:
  - I. Content Grounding: ADR-005 (refusal policy enforces grounding)
  - II. Technical Accuracy: ADR-001 (version pinning), ADR-002 (validation strategy)
  - III. Pedagogical Progression: ADR-001 (consistent learning environment)
  - IV. Simulation-First: ADR-001 (Ubuntu 22.04 simulation environment)
  - V. Cost-Conscious: ADR-003 (free-tier Qdrant), ADR-004 (cost controls)
  - VI. Modular RAG: ADR-002, ADR-003, ADR-006 (layer separation, versioning)

**Quality Checks**:
- Significance: All 6 ADRs impact architectural direction; not atomic/trivial decisions
- Alternatives: Each ADR lists 3+ alternatives with tradeoffs
- Acceptance Criteria: All ADRs include testable acceptance criteria

---

## Outcome

- ✅ Impact: Complete architecture formalized in ADRs; decisions justified, tradeoffs explicit
- 🧪 Tests: 6 ADRs created, all PASS significance test + alternatives + tradeoffs
- 📁 Files: 6 ADR markdown files in history/adr/ (ready for review + team alignment)
- 🔁 Next prompts: Share ADRs with team for approval; proceed to `/sp.tasks` for implementation breakdown
- 🧠 Reflection: ADRs serve as decision journal + risk record. Key decisions: Humble distro (stability), 768-token chunks (balance), separate collections per language (i18n-ready), 1–2 second SLOs (educational UX), refusal threshold (grounding), normalized schema (maintainability). All decisions driven by constitution principles + free-tier constraints.

## Evaluation notes (flywheel)

- Failure modes observed: None; all ADRs well-structured with clear rationale
- Graders run and results (PASS/FAIL): PASS—all 6 ADRs justify decisions, list alternatives, document tradeoffs, include implementation notes
- Prompt variant (if applicable): N/A (initial ADR batch)
- Next experiment: Get team feedback on ADRs; implement Phase 0 research (validate Qdrant + Neon + OpenAI free tier assumptions); prototype chunking strategy to confirm 768-token average feasible
