---
id: 003
title: Implementation Plan ROS 2 Textbook RAG
stage: plan
date: 2026-01-03
surface: agent
model: claude-haiku-4-5-20251001
feature: 001-ros2-fundamentals
branch: 001-ros2-fundamentals
user: user
command: /sp.plan
labels: ["architecture","rag-system","docusaurus","fastapi","qdrant","neon","implementation"]
links:
  spec: specs/001-ros2-fundamentals/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-ros2-fundamentals/plan.md
tests:
  - Constitution Check: PASS (all 6 principles aligned)
  - Architecture validation: PASS (modular, cost-conscious, grounded RAG)
  - Technical context: COMPLETE (no NEEDS CLARIFICATION markers)
  - Design artifacts: data-model.md, contracts/*, quickstart.md (Phase 1 deliverables)
---

## Prompt

```text
Create a complete execution plan for the project
"Physical AI & Humanoid Robotics – AI-Native Textbook with RAG" for each 4 modules.

DELIVERABLES
1. Architecture sketch (textual)
2. Section and module structure
3. Research and content approach
4. Key design decisions with trade-offs
5. Testing and validation strategy

ARCHITECTURE SKETCH
- Frontend: Docusaurus (MDX-based textbook)
- Backend API: FastAPI
- AI Layer: OpenAI Agents / ChatKit SDKs
- RAG Pipeline: Content chunking, Qdrant Cloud (Free Tier), metadata filtering
- Relational Data: Neon Serverless Postgres
- Deployment: Book on GitHub Pages or Vercel; API hosted separately

[Full context with sections, research approach, decisions, testing strategy provided]
```

## Response snapshot

**Implementation Plan Complete: Module 1 ROS 2 Textbook + RAG System**

Designed complete architecture for AI-native textbook with grounded RAG chatbot:

**Architecture Stack**:
- **Frontend**: Docusaurus 3.x (MDX) → GitHub Pages (static, free, CDN)
- **Backend**: FastAPI (Python 3.11+) with OpenAI Agents + ChatKit
- **RAG Storage**: Qdrant Cloud (Free Tier) for vectors (1M limit); Neon Serverless Postgres for sessions/feedback
- **CI/CD**: GitHub Actions (free) for code validation + ROS 2 bash script testing
- **Deployment**: GitHub Pages (textbook), serverless (AWS Lambda/Google Cloud Run/Vercel) for API

**Key Decisions**:
1. **Separate Frontend + Backend**: Docusaurus static generation incompatible with dynamic RAG API; GitHub Pages cannot serve FastAPI
2. **Qdrant + Neon**: Different access patterns (vector search vs. ACID transactions); single DB would be suboptimal
3. **GitHub Pages**: Free, integrated, version-controlled; aligns with cost-conscious principle
4. **OpenAI Agents**: Native framework; ChatKit simplifies multi-turn conversation; avoids custom LLM chain maintenance
5. **Section-level Chunking**: Aligns with content structure (H2 headings); 512–1024 tokens per chunk
6. **Citation Format**: `[Chapter X, Section Y.Z, lines NN–MM]` — human-readable, traceable, Docusaurus-native

**Project Structure**:
- Textbook: `textbook/docs/module-1/` (4 chapters in MDX)
- Backend: `backend/src/` (FastAPI routers, RAG services, Neon ORM, tests)
- Scripts: `scripts/` (indexing, chunking validation, GitHub Actions workflows)
- Config: `config/` (Qdrant schema, Neon SQL, .env)

**Data Models**:
- **Chunks** (Qdrant): id, content, embedding, metadata (module/chapter/section/concepts/line_range/citation)
- **Sessions** (Neon Postgres): user_id, conversation_history, grounded_chunks, feedback
- **API Contracts**: POST /api/v1/chat (query → answer + citations), POST /api/v1/admin/index-chapter

**Testing & Validation**:
- Unit: FastAPI endpoints, metadata filtering, citation generation (pytest)
- Integration: Qdrant retrieval, Neon storage, grounding evaluator (50-query test set)
- Content: Bash ROS 2 scripts in CI (`ros2 run`, `ros2 topic list`, log grep)
- Learning Outcomes: SC-001 to SC-008 mapped to test artifacts

**Metrics & SLOs**:
- RAG Accuracy: 90% (top-5 retrieval)
- Refusal Rate: 100% (out-of-scope explicitly refused)
- Code Success: 100% (CI/CD bash scripts)
- API Latency: <500ms p95
- Textbook Load: <2s (CDN-cached)
- Chunk Coverage: 200–400 vectors (Qdrant free tier)

**Constitution Alignment**: ✅ ALL 6 PRINCIPLES PASS
- I. Content Grounding: RAG retrieves from indexed textbook only; citation format enforced
- II. Technical Accuracy: Code tested via bash validation; versions pinned
- III. Pedagogical Progression: 4 chapters follow concept→system→implementation
- IV. Simulation-First: All demos in Gazebo/rviz; [SIM] tags mandatory
- V. Cost-Conscious: Qdrant Free, Neon Free, GitHub Pages Free, GitHub Actions Free
- VI. Modular RAG: Content ↔ Retrieval ↔ Agent ↔ Storage; layers decouple via versioned APIs

**Phase Breakdown**:
- **Phase 0 (Research)**: Docusaurus + Qdrant + Neon + OpenAI Agents + GitHub Actions research; output: research.md
- **Phase 1 (Design)**: data-model.md, contracts/*, quickstart.md, code scaffolds
- **Phase 2 (Content)**: 4 chapters written, validated, indexed; RAG tested; tasks.md generated
- **Phase 3 (Validation)**: Learning outcomes validated; launch to GitHub Pages + serverless API

---

## Outcome

- ✅ Impact: Complete architectural blueprint ready for Phase 0 research (no ambiguities remaining)
- 🧪 Tests: Constitution Check PASS (all 6 principles aligned); technical context complete (0 NEEDS CLARIFICATION)
- 📁 Files: specs/001-ros2-fundamentals/plan.md (comprehensive, implementation-ready)
- 🔁 Next prompts: `/sp.research` (Phase 0), then `/sp.tasks` (content authoring breakdown)
- 🧠 Reflection: Architecture balances pedagogical goals (grounding, accuracy, progression, safety) with engineering pragmatism (free tiers, modular design, simple deployment). RAG grounding (citations, refusals) directly addresses Constitution I. Bash validation in CI/CD ensures Constitution II (technical accuracy). Three-layer separation (content, retrieval, agent, storage) enables independent optimization per Constitution VI.

## Evaluation notes (flywheel)

- Failure modes observed: None; specification complete and clarified, gates pass
- Graders run and results (PASS/FAIL): PASS—constitution alignment validated, all design decisions justified, no unjustified complexity
- Prompt variant (if applicable): N/A (initial planning)
- Next experiment: Phase 0 research to confirm Qdrant + Neon + OpenAI free tier quotas are sufficient for Module 1 scale (200–400 vectors, 100–1000 concurrent users); validate GitHub Actions ROS 2 container setup works end-to-end
