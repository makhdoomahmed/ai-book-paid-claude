# Implementation Plan: Module 1 – ROS 2 Fundamentals (Textbook + RAG)

**Branch**: `001-ros2-fundamentals` | **Date**: 2026-01-03 | **Spec**: `specs/001-ros2-fundamentals/spec.md`
**Input**: Feature specification from `/specs/001-ros2-fundamentals/spec.md` + Constitution v1.0.0

**Note**: This plan covers the complete textbook architecture, RAG system, and Module 1 content authoring workflow for Physical AI & Humanoid Robotics course.

## Summary

**Objective**: Author a grounded, AI-native textbook for ROS 2 fundamentals with an embedded RAG chatbot that retrieves content from indexed chapters and refuses off-topic questions.

**Architecture**:
- **Frontend**: Docusaurus site (MDX) hosted on GitHub Pages; Markdown-based content with section-level chunking
- **RAG Backend**: FastAPI server with OpenAI Agents; Qdrant Cloud (free tier) for vector search; Neon Serverless Postgres for metadata/sessions
- **Content Pipeline**: Chapter-level indexing (512–1024 tokens), metadata tagging (module/chapter/concept), citation format `[Chapter X, Section Y.Z, lines NN–MM]`
- **Validation**: Lab scripts (bash commands for ROS 2 examples), grounding checks (90% retrieval accuracy), chatbot refusals (explicit when content not indexed)

**Technical Approach**:
- **Phase 0 (Research)**: Resolve dependencies (Docusaurus config, FastAPI patterns, Qdrant setup, Neon schemas)
- **Phase 1 (Design)**: Define data models (chapters, chunks, metadata), API contracts (RAG endpoints, personalization), chunking strategy
- **Phase 1 (Code Generation)**: Docusaurus project scaffold, FastAPI skeleton, Qdrant collection schema, Neon table definitions, GitHub Actions CI/CD
- **Phase 2 (Content Authoring)**: Write 4 chapters, validate with lab scripts, index into Qdrant, test chatbot grounding

## Technical Context

**Language/Version**:
- **Textbook**: Markdown (MDX) + YAML frontmatter
- **Backend API**: Python 3.11+ (FastAPI, rclpy for ROS examples)
- **Frontend**: Node.js 18+ (Docusaurus 3.x)
- **RAG**: OpenAI API (text-embedding-3-small, gpt-4-turbo agents)

**Primary Dependencies**:
- Docusaurus 3.x (textbook frontend, MDX support, static site generation)
- FastAPI (RAG API, OpenAI agent orchestration, session management)
- Qdrant Python SDK (vector store client, metadata filtering)
- OpenAI SDK (embeddings, agent framework, ChatKit)
- SQLAlchemy (Neon Postgres ORM, sessions/feedback tables)

**Storage**:
- **Qdrant Cloud (Free Tier)**: Vector embeddings + metadata; collections: `ros2_module1_chapters`, `ros2_module1_concepts`
- **Neon Serverless Postgres**: Relational data (users, sessions, conversation history, feedback, personalization)
- **GitHub Pages**: Static Docusaurus site (MDX-compiled HTML)

**Testing**:
- Unit: pytest (FastAPI endpoints, embedding logic, metadata filtering)
- Integration: pytest + Qdrant test collections (retrieval accuracy, refusal logic)
- Content: bash scripts (`ros2 run`, `ros2 topic list`, log grep) in CI/CD
- RAG: custom grounding evaluator (RAGAS framework or custom metric: % top-5 results correct + % refusals when out-of-scope)

**Target Platform**:
- Textbook: GitHub Pages (static, CDN-served)
- API: Serverless (AWS Lambda, Google Cloud Run, or Vercel Serverless Functions); Docker container for self-hosted option
- Learner environment: Ubuntu 22.04 + ROS 2 Humble + Python 3.11+ (local or Docker)

**Project Type**: Web application (textbook frontend + API backend + content pipeline)

**Performance Goals**:
- Textbook site: <2s page load time (static HTML, CDN-cached)
- RAG API: <500ms p95 for query → retrieval → response (per Constitution: Technical Accuracy)
- Vector search: <200ms for top-5 Qdrant retrieval (after query embedding)
- CI/CD: Code validation + bash ROS 2 tests complete in <5 minutes

**Constraints**:
- Cost: Free/low-cost tiers only (Qdrant free, Neon free, GitHub Actions free, OpenAI agents API credits if available)
- Bandwidth: Chunking strategy optimized for efficient retrieval (512–1024 tokens per chunk)
- Latency: <500ms p95 for RAG response (testable via GitHub Actions CI)
- Offline capability: Textbook downloadable as markdown; chatbot requires API

**Scale/Scope**:
- **Learners**: ~100–1000 concurrent; sessions stored in Neon (not in-memory)
- **Content**: Module 1 = 4 chapters × ~50–100 chunks = 200–400 vectors in Qdrant
- **Conversations**: Per-user history in Neon; conversation memory for personalization
- **Expansion**: Template for Modules 2–4; schema designed for multi-module indexing

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Constitution v1.0.0 Principles Alignment**:

| Principle | Check | Evidence |
|-----------|-------|----------|
| **I. Content Grounding** | ✅ PASS | RAG pipeline retrieves from indexed textbook only; citation format `[Chapter X, Section Y.Z, lines NN–MM]`; explicit refusal if content not indexed |
| **II. Technical Accuracy** | ✅ PASS | Code examples tested via `ros2 run` + bash validation scripts; ROS 2 Humble pinned; Python 3.11+ enforced; versions documented in module metadata |
| **III. Pedagogical Progression** | ✅ PASS | 4 chapters follow concept→system→implementation: Chapter 1 (concepts), Chapter 2 (architecture), Chapter 3 (implementation), Chapter 4 (modeling) |
| **IV. Simulation-First** | ✅ PASS | All demos in Gazebo/rviz; [SIM] tags mandatory in content; no physical hardware assumptions |
| **V. Cost-Conscious Architecture** | ✅ PASS | Qdrant Free Tier, Neon Serverless free tier, GitHub Actions free, GitHub Pages free; no recurring infrastructure costs |
| **VI. Modular RAG Pipeline** | ✅ PASS | Content (Docusaurus) ↔ Retrieval (Qdrant FastAPI) ↔ Agent (OpenAI) ↔ Storage (Neon); layers decouple via versioned APIs |

**Result**: ✅ **ALL GATES PASS** — Specification aligns with constitution. No violations.

## Project Structure

### Documentation (this feature)

```text
specs/001-ros2-fundamentals/
├── spec.md              # ✅ Feature specification (COMPLETE)
├── checklists/
│   └── requirements.md  # Quality validation (COMPLETE)
├── plan.md              # ✅ This file (CURRENT)
├── research.md          # Phase 0: Research & gap resolution (TODO)
├── data-model.md        # Phase 1: Data model & schema (TODO)
├── contracts/
│   ├── rag-api.openapi.yaml
│   └── qdrant-schema.json
├── quickstart.md        # Phase 1: Dev setup & validation (TODO)
└── tasks.md             # Phase 2: Content authoring tasks (TODO)
```

### Source Code (repository root)

**Option: Web Application (Textbook + RAG API)**

```text
textbook/                               # Docusaurus site
├── docs/
│   ├── module-1/
│   │   ├── 01-physical-ai.mdx
│   │   ├── 02-architecture.mdx
│   │   ├── 03-rclpy-nodes.mdx
│   │   └── 04-urdf-modeling.mdx
│   ├── appendices/
│   │   └── setup-ros2.md
│   └── intro.md
├── src/
│   ├── components/
│   │   ├── ChatWidget.tsx
│   │   └── CodeBlock.tsx
│   ├── pages/
│   │   └── chat.tsx
│   └── css/
├── docusaurus.config.ts
├── package.json
└── sidebars.ts

backend/                                # FastAPI + RAG pipeline
├── src/
│   ├── main.py                        # FastAPI app entry
│   ├── models/
│   │   ├── chat.py                    # Chat message models
│   │   ├── chunk.py                   # Content chunk models
│   │   └── session.py                 # User session models
│   ├── api/
│   │   ├── router_chat.py             # /chat endpoint
│   │   ├── router_health.py           # /health endpoint
│   │   └── router_admin.py            # /admin (indexing)
│   ├── services/
│   │   ├── rag_retriever.py           # Qdrant + query expansion
│   │   ├── openai_agent.py            # OpenAI Agents orchestration
│   │   ├── embedding.py               # text-embedding-3-small
│   │   └── grounding.py               # Citation + refusal logic
│   ├── db/
│   │   ├── connection.py              # Neon Postgres connection
│   │   └── models.py                  # SQLAlchemy ORM (users, sessions, feedback)
│   ├── config.py                      # Environment variables
│   └── utils/
│       ├── logger.py
│       └── validators.py
├── tests/
│   ├── test_retriever.py
│   ├── test_rag_grounding.py
│   └── test_endpoints.py
├── requirements.txt
└── docker/
    └── Dockerfile

scripts/                                # Build & deployment
├── index-content.py                   # Index chapters into Qdrant
├── validate-chunks.py                 # Verify chunk size & metadata
└── github-actions/
    ├── test.yml
    ├── deploy-book.yml
    └── validate-code.yml

config/
├── qdrant-schema.json                 # Collection + vector config
├── neon-schema.sql                    # Postgres tables
└── .env.example
```

**Structure Decision**: Web application with modular separation:
- **Textbook** (frontend): MDX/Markdown, static generation to GitHub Pages
- **Backend** (API): FastAPI + RAG logic, serverless deployment
- **Infrastructure**: Qdrant (vectors), Neon (relational), GitHub Actions (CI/CD)
- **Validation**: Bash scripts (ROS 2 examples), pytest (unit/integration), custom grounding evaluator (RAG)

## Complexity Tracking

> **Justification: Why this architecture is necessary**

| Decision | Rationale | Simpler Alternative Rejected |
|----------|-----------|-------------------------------|
| **Separate Frontend + Backend** | Docusaurus static generation incompatible with dynamic RAG API; GitHub Pages cannot serve FastAPI. Decoupling enables independent scaling & deployment. | Single monolith: requires serverless container hosting; harder to update textbook content independently |
| **Qdrant + Neon separation** | Vector and relational data have different access patterns (embedding queries vs. session updates). Qdrant optimized for semantic search; Neon for ACID transactions. Single database would require complex dual-indexing. | Single Postgres with pgvector: possible but limited to <1M vectors on free tier; Qdrant free tier more suitable |
| **GitHub Pages for textbook** | Static site hosting is free, CDN-fast, version-controlled. Aligns with cost-conscious principle. | Vercel/Netlify: adds cost; self-hosted: requires infrastructure |
| **OpenAI Agents + ChatKit** | Native agent framework; ChatKit SDK simplifies multi-turn conversation. vs. custom LLM chain: requires maintenance, safety validation | Prompt engineering without agents: inflexible, hard to add tools; in-house LLM: cost-prohibitive, lower quality |

---

## Research & Content Approach

### Phase 0: Research Tasks (Pre-Implementation)

**Dependencies Needing Research** *(all previously clarified in `/sp.clarify`; documented here for completeness)*:

1. **Docusaurus Configuration for RAG Integration**
   - How to embed metadata (module, chapter, line-range) in MDX frontmatter
   - Best practices for structuring chapters for chunking (heading hierarchies)
   - Plugin ecosystem for syntax highlighting (ROS code) and diagram rendering

2. **Qdrant Free Tier Quotas & Limits**
   - Vector count limits (typically 1M on free tier; sufficient for 200–400 chunks)
   - Query latency benchmarks (target <200ms per-search)
   - Metadata filtering performance (tag-based filtering on module/chapter)

3. **Neon Free Tier Configuration**
   - Connection pooling for concurrent learners (PgBouncer configuration)
   - Backup & recovery options on free tier
   - Scaling path from free → paid (no schema changes)

4. **OpenAI Agents Framework Details**
   - Agent action history & conversation memory (how many turns in free tier)
   - Rate limiting on free API credits
   - Tool definitions for RAG retrieval vs. general knowledge refusal

5. **GitHub Actions CI/CD for ROS 2 Testing**
   - Running `ros2` commands in containerized GitHub Actions environment
   - Artifact caching for ROS 2 Humble Docker images
   - Timeout & resource limits for bash validation scripts

**Research Output**: `research.md` (Phase 0 deliverable) will document findings + recommendations.

### Content Authoring Approach

**Raw Input**: Chapter outlines from spec (Journey 1–4, Chapters 1–4)

**Processing**:
1. **Chapter Markdown**: Write each chapter in MDX with YAML frontmatter
   ```yaml
   ---
   title: Chapter 1 - Physical AI and ROS 2 Positioning
   module: 1
   chapter: 1
   concepts: [physical-ai, embodied-intelligence, ros2-positioning]
   reading_time: 15 minutes
   dependencies: []
   ---
   ```

2. **Chunking Strategy** (for RAG indexing):
   - Primary chunk: Each section (H2 heading) = ~512–1024 tokens
   - Metadata: `{module: 1, chapter: 1, section: "1.3", concept: ["ros2-positioning"], line_range: "45-67"}`
   - Cross-references: Links to dependent chapters (e.g., Chapter 2 depends on Chapter 1 concepts)

3. **Code Example Validation**:
   - Every code block runs through CI/CD via bash script
   - Validation command example:
     ```bash
     source /opt/ros/humble/setup.bash
     ros2 run minimal_pub_sub talker &  # From Chapter 3 example
     sleep 2
     ros2 topic list | grep -q '/topic' && echo "PASS" || echo "FAIL"
     ```

4. **Grounding Verification** (per Constitution I):
   - Each code example cited in chatbot response must include `[Chapter 3, Section 3.2, lines 150–170]`
   - Chatbot must refuse: "This topic is not covered in the textbook. See Chapter 2 for related ROS 2 architecture." (explicit scope boundary)

### Research Output Checklist

- [ ] Docusaurus configuration + MDX metadata schema finalized
- [ ] Qdrant free tier capacity confirmed sufficient for Module 1
- [ ] Neon free tier connection pooling configured
- [ ] OpenAI Agents framework tested (agent actions, refusal logic)
- [ ] GitHub Actions ROS 2 container working (all validation scripts pass)
- [ ] Tech stack decisions documented in ADRs (if needed)

---

## Design & Data Model (Phase 1)

### Data Structures

**Chapter/Content Model** (Docusaurus → Qdrant):
```yaml
Chapter:
  id: string (e.g., "chapter-1")
  module: integer (1, 2, 3, ...)
  title: string
  sections: Section[]

Section:
  id: string (e.g., "section-1.3")
  heading: string
  content: string (markdown)
  line_range: [start, end]
  concepts: string[] (metadata tags)

Chunk (vector):
  id: string (e.g., "chunk-001-001-003-001")
  section_id: string (backreference)
  content: string (512–1024 tokens)
  embedding: float[1536] (OpenAI text-embedding-3-small)
  metadata: {
    module: integer,
    chapter: integer,
    section: string,
    concepts: string[],
    line_range: [start, end],
    citation: "[Chapter 1, Section 1.3, lines 45–67]"
  }
```

**User & Session Model** (Neon Postgres):
```sql
Table: users
  id: UUID PRIMARY KEY
  email: string UNIQUE
  created_at: timestamp
  preferences: JSONB (theme, language, etc.)

Table: sessions
  id: UUID PRIMARY KEY
  user_id: UUID FOREIGN KEY
  conversation_history: JSONB (array of {role, content, citation})
  metadata: JSONB (last_query, last_response, grounded_chunks)
  created_at: timestamp
  updated_at: timestamp

Table: feedback
  id: UUID PRIMARY KEY
  session_id: UUID FOREIGN KEY
  chunk_id: string (Qdrant reference)
  rating: integer (1–5)
  comment: string NULLABLE
  created_at: timestamp
```

### API Contracts

**RAG Endpoint** (`POST /api/v1/chat`):
```yaml
Request:
  user_id: UUID
  query: string (max 500 chars)
  context: {session_id: UUID, previous_turns: integer}

Response:
  answer: string
  citations: [{chapter, section, line_range}]
  sources_used: string[] (e.g., ["chunk-001-001-003-001"])
  refusal_reason: string (null if not refused; e.g., "Topic not covered in Module 1")
  grounded: boolean (true if top-5 retrieval results had relevant content)
```

**Admin Endpoint** (`POST /api/v1/admin/index-chapter`):
```yaml
Request:
  chapter_file: string (path to .mdx)
  module: integer
  chapter: integer

Response:
  chunks_created: integer
  vectors_indexed: integer
  collection: string (e.g., "ros2_module1_chapters")
```

### Validation & Testing Strategy

**Content Validation** (per spec success criteria):
- ✅ SC-001 (Chapter 1 concepts): Automated quiz via chatbot ("Explain nervous system analogy")
- ✅ SC-003 (Chapter 3 ROS examples): CI/CD bash scripts; expected: "PASS: 5+ messages received"
- ✅ SC-006 (RAG retrieval): Custom evaluator: % of top-5 results relevant for 20+ test queries
- ✅ SC-007 (Textbook-chatbot consistency): Spot-check 10 definitions; 0 contradictions

**RAG Grounding Validation** (custom metric):
```python
def eval_groundedness(query, response, top_5_chunks):
    """
    Returns: (grounded%, refusal_correct%)
    - grounded%: % of response text sourced from top-5 chunks
    - refusal_correct%: % of out-of-scope queries correctly refused
    """
```

**CI/CD Tests**:
- Unit: FastAPI endpoints, metadata filtering, citation generation
- Integration: Qdrant retrieval (200+ vectors), Neon session storage
- Content: Bash validation for ROS 2 examples (Chapter 3 code)
- RAG: Grounding evaluator on 50-query test set

---

## Key Design Decisions & Trade-Offs

| Decision | Chosen Option | Rationale | Alternative | Trade-off |
|----------|---------------|-----------|-------------|-----------|
| **Vector Store** | Qdrant Free Tier | Free, up to 1M vectors, good free tier limits | pgvector (Neon), Pinecone, Weaviate | Quota limits; must monitor usage |
| **Relational DB** | Neon Serverless Postgres | Free tier, auto-scaling, no infrastructure | Self-hosted Postgres, DynamoDB, Supabase | Limited to free tier queries/month |
| **Frontend Hosting** | GitHub Pages | Free, integrated with repo, version-controlled | Vercel, Netlify, AWS S3 | Static-only; no server-side logic |
| **Textbook Format** | MDX + Docusaurus | Native React components, SEO-friendly, chunking-compatible | Hugo, Jekyll, custom | Node.js build dependency |
| **RAG Framework** | OpenAI Agents + ChatKit | Native agent support, conversation memory, tool integration | LangChain, Llama Index, custom | Dependency on OpenAI API; cost at scale |
| **Chunking Strategy** | Section-level (H2) | Aligns with content structure; 512–1024 tokens fits Qdrant | Sliding window, semantic chunking | Manual fine-tuning needed |
| **Citation Format** | `[Chapter X, Section Y.Z, lines NN–MM]` | Human-readable, source-traceable, Docusaurus-native | Full URLs, hash anchors, file paths | Requires manual line maintenance |

---

## Testing & Validation Strategy

### Content Validation Pipeline

1. **Authoring Phase**:
   - ✅ Chapter markdown validated (lint, links, code syntax)
   - ✅ Bash scripts executed in CI (Chapter 3 ROS 2 examples)
   - ✅ Metadata extracted (module, chapter, concepts)

2. **Indexing Phase**:
   - ✅ Chunks created (512–1024 tokens verified)
   - ✅ Embeddings generated (OpenAI text-embedding-3-small)
   - ✅ Qdrant collection populated (metadata tags correct)

3. **RAG Validation**:
   - ✅ Retrieval accuracy: 90% top-5 results relevant for known queries
   - ✅ Refusal correctness: 100% out-of-scope queries explicitly refused
   - ✅ Citations correct: All cited chunks exist; line ranges accurate

4. **Learning Outcome Validation** (per spec success criteria):
   - ✅ SC-001: 90% of test users explain nervous system analogy correctly
   - ✅ SC-002: 85% select correct communication pattern (topic/service/action)
   - ✅ SC-003: 80% successfully run ROS 2 examples (CI/CD validated)
   - ✅ SC-004: 75% load URDF in Gazebo/rviz

### Metrics & SLOs

| Metric | Target | How Measured |
|--------|--------|--------------|
| **RAG Accuracy** | 90% | % top-5 chunks relevant (grounding evaluator) |
| **Refusal Rate** | 100% | Out-of-scope queries always refused explicitly |
| **Code Example Success** | 100% | Bash scripts pass in CI (0 errors) |
| **API Latency** | <500ms p95 | GitHub Actions test + CloudFlare Analytics |
| **Textbook Load Time** | <2s | Lighthouse CI on GitHub Pages |
| **Chunk Coverage** | 200–400 vectors | Qdrant free tier quota monitoring |

### Test Artifacts

```text
tests/
├── content_validation/
│   ├── test_chapter_1_markdown.py
│   ├── test_chapter_3_bash_scripts.py
│   └── test_rag_groundedness.py
├── system_validation/
│   ├── test_qdrant_retrieval.py
│   ├── test_neon_sessions.py
│   └── test_fastapi_endpoints.py
└── learning_outcomes/
    ├── test_sc001_nervoussystem_analogy.py
    ├── test_sc003_ros2_examples.py
    └── test_sc006_rag_accuracy.py
```

---

## Deliverables & Timeline

### Phase 0: Research (Weeks 1–2)
- [ ] `research.md` with dependency analysis & recommendations
- [ ] ADR proposals for tech stack decisions (if needed)

### Phase 1: Design & Setup (Weeks 2–3)
- [ ] `data-model.md` with entity definitions
- [ ] `contracts/` with OpenAPI + Qdrant schema
- [ ] `quickstart.md` with dev environment setup
- [ ] Docusaurus scaffold + FastAPI skeleton + Neon tables + GitHub Actions workflows

### Phase 2: Content Authoring (Weeks 4–6)
- [ ] 4 chapters written, validated, indexed
- [ ] All bash validation scripts pass in CI
- [ ] RAG chatbot tested (90% retrieval accuracy, 100% refusal on out-of-scope)
- [ ] `tasks.md` generated (breaks chapters into granular tasks)

### Phase 3: Validation & Launch
- [ ] Learning outcomes validated (SC-001 to SC-008 pass)
- [ ] Textbook live on GitHub Pages + chatbot API live (serverless)
- [ ] Documentation + setup guides complete
