---
description: "Executable task checklists for Module 1 (ROS 2 Fundamentals) implementation"
stage: tasks
feature: 001-ros2-fundamentals
---

# Tasks: Module 1 — ROS 2 Fundamentals

**Input**: Design documents from `/specs/001-ros2-fundamentals/`
- `spec.md` (functional/technical requirements, learning journeys)
- `plan.md` (architecture, design decisions, testing strategy)
- `.specify/memory/constitution.md` (design principles)
- `history/adr/ADR-*.md` (architectural decisions)

**Prerequisites**: All phases depend on foundational Qdrant + Neon setup; ADR decisions locked in

**Organization**: Tasks grouped by component (Docusaurus, Chapters, FastAPI, RAG Validation, User/i18n, Vector Search) with explicit dependencies and milestones

---

## Format: `[ID] [Deps] [Est] [Description] → DoD`

- **[ID]**: Task identifier (e.g., `A-DX-001`, `B-CH-001`)
- **[Deps]**: Blocking dependencies (e.g., `Deps: A-DX-001`)
- **[Est]**: Time estimate in hours (e.g., `1.5h`)
- **[Description]**: Exact task with file paths and success criteria
- **→ DoD**: Definition of Done (testable acceptance criteria)

---

## Milestone Map

| Milestone | Tasks | Focus | Duration |
|-----------|-------|-------|----------|
| **M1** | A-DX-001..006, B-CH-001..004 | Docusaurus scaffold + foundation chapters | ~23h |
| **M2** | F-VS-001..004, C-API-002 | Vector search setup + indexing | ~10h |
| **M3** | C-API-003..006, D-RAG-001..004 | Chat endpoint + RAG validation | ~15.5h |
| **M4** | E-UV-001..005 | User testing, i18n, launch prep | ~6.5h |

**Total Effort**: ~55 hours across 26 tasks

---

## Section A: Docusaurus Setup (A-DX-001 to A-DX-006)

**Purpose**: Initialize Docusaurus 3.x frontend with i18n support and CI/CD integration

**Milestone**: M1

### [A-DX-001] [Est: 1.5h] Initialize Docusaurus project with i18n locale structure

**Description**:
- Create `docusaurus/` directory at repository root
- Run `npx create-docusaurus@latest docusaurus classic --typescript` (Node 18+, npm 8+)
- Configure `docusaurus.config.js`:
  - `baseUrl: '/ai-book-paid-claude/'` (GitHub Pages path)
  - `i18n: { defaultLocale: 'en', locales: ['en', 'ur'], path: 'i18n' }`
  - `plugins: ['docusaurus-plugin-mathjax']` (for ROS 2 equations)
  - `presets: [['@docusaurus/preset-classic', { docs: { ... } }]]`
- Create locale structure: `docusaurus/i18n/en/`, `docusaurus/i18n/ur/`
- Add `.gitignore` entries: `node_modules/`, `build/`, `docusaurus.config.local.js`

→ **DoD**:
  - ✅ Docusaurus site builds locally without errors (`npm run build` succeeds)
  - ✅ Index page displays with English + Urdu locale selector
  - ✅ No TypeScript errors in config
  - ✅ Commit: "init: Docusaurus 3.x project with i18n (en/ur) locale structure"

---

### [A-DX-002] [Deps: A-DX-001] [Est: 1.5h] Setup GitHub Pages deployment pipeline (CI/CD)

**Description**:
- Create `.github/workflows/deploy-docusaurus.yml`:
  - Trigger on `push` to `001-ros2-fundamentals` branch
  - Node 18 matrix build
  - Steps: `npm install`, `npm run build`, upload `build/` artifact
  - Deploy to GitHub Pages (`actions/upload-pages-artifact@v2`, `actions/deploy-pages@v2`)
- Create `.github/workflows/validate-docusaurus.yml`:
  - Trigger on PR to `001-ros2-fundamentals`
  - Linting (`npm run lint`), link checking (`docusaurus check-dead-links`), a11y audit
  - Fail PR if any linter/link errors detected
- Document deployment in `docusaurus/README.md`: branch → automatic deploy to `https://[user].github.io/ai-book-paid-claude/`

→ **DoD**:
  - ✅ CI workflow runs on PR; reports linting/link errors
  - ✅ Deploy workflow pushes built site to GitHub Pages on merge
  - ✅ Manual test: push to branch → site live at GitHub Pages URL within 1 min
  - ✅ Commit: "ci: Add Docusaurus GitHub Pages deploy + PR validation workflows"

---

### [A-DX-003] [Deps: A-DX-001] [Est: 1h] Install + configure plugins (math, search, feedback)

**Description**:
- Install plugins:
  ```bash
  npm install docusaurus-plugin-mathjax @docusaurus/plugin-search-local @docusaurus/plugin-client-redirects
  ```
- Configure in `docusaurus.config.js`:
  - `docusaurus-plugin-mathjax`: Enable LaTeX rendering (e.g., ROS 2 transforms: $T_{A \to B}$)
  - `@docusaurus/plugin-search-local`: Full-text search indexing (langs: 'en', 'ur')
  - `@docusaurus/plugin-client-redirects`: Handle chapter restructuring (legacy URLs → new paths)
- Add custom CSS for code highlighting (bash, python, xml):
  - Create `docusaurus/src/css/custom.css`
  - Theme color: `--primary: #0066cc;` (ROS blue)
- Test: Search for "topics", "services" → results appear

→ **DoD**:
  - ✅ Math rendering works: `$T_{A \to B}$` displays as equation in browser
  - ✅ Search index built; full-text search functional for en/ur content
  - ✅ No plugin conflicts; build time <30s
  - ✅ Commit: "feat: Add math + search + redirect plugins to Docusaurus"

---

### [A-DX-004] [Deps: A-DX-001] [Est: 1h] Create sidebar structure + navigation scaffolding

**Description**:
- Create `docusaurus/sidebars.js`:
  ```javascript
  module.exports = {
    ros2Sidebar: [
      { type: 'doc', id: 'intro' },
      { type: 'category', label: 'Chapter 1: Setup', items: [...] },
      { type: 'category', label: 'Chapter 2: Architecture', items: [...] },
      // ... Chapters 3–5
      { type: 'category', label: 'Labs', items: [...] },
    ],
  };
  ```
- Create placeholder doc structure:
  - `docusaurus/docs/intro.md` (landing page)
  - `docusaurus/docs/chapter1/setup.md` through `docusaurus/docs/chapter5/advanced.md` (placeholder)
  - `docusaurus/docs/labs/lab1.md` through `docusaurus/docs/labs/lab5.md` (placeholder)
- Each placeholder includes YAML front-matter:
  ```yaml
  ---
  id: chapter1-setup
  title: "Chapter 1: Setup & Installation"
  sidebar_position: 1
  ---
  ```
- Test sidebar rendering in local dev

→ **DoD**:
  - ✅ Sidebar displays all chapters + labs in correct hierarchy
  - ✅ Navigation links work (click → page loads)
  - ✅ Breadcrumb shows: `Docs > Chapter 1 > Setup`
  - ✅ Commit: "scaffold: Add sidebar structure + placeholder docs (Chapters 1–5, Labs)"

---

### [A-DX-005] [Deps: A-DX-001, A-DX-003] [Est: 1.5h] Configure i18n workflows (English → Urdu translation prep)

**Description**:
- Initialize Docusaurus i18n locale structure:
  ```bash
  npm run docusaurus write-translations -- --locale ur
  ```
- Create `docusaurus/i18n/ur/docusaurus-plugin-content-docs/current.json` (translation namespace)
- Document translation workflow in `docusaurus/TRANSLATION.md`:
  - English is source language; Urdu is target
  - Placeholders: `docusaurus/i18n/ur/docusaurus-plugin-content-docs/current/chapter1/setup.md`
  - Process: Extract strings → translate → commit → deploy
- Add `scripts/translate.sh`:
  - Extracts untranslated strings from docs
  - Outputs JSON for translator
  - Validates Urdu JSON syntax
- Test: Change `docusaurus.config.js` locale to `ur` → page renders in Urdu (placeholder text)

→ **DoD**:
  - ✅ Urdu locale initialized and configured
  - ✅ Translation workflow documented (source strings → JSON → translated markdown)
  - ✅ `scripts/translate.sh` runs without errors
  - ✅ Local dev: switching locales changes UI language
  - ✅ Commit: "i18n: Configure Docusaurus i18n workflows + translation setup"

---

### [A-DX-006] [Deps: A-DX-002, A-DX-004, A-DX-005] [Est: 1h] Add versioning + SEO metadata

**Description**:
- Configure versioning in `docusaurus.config.js`:
  - Versions dir: `docusaurus/versioned_docs/`
  - Current version: 1.0.0
  - Comment: "Future releases (1.0.1, 1.1.0, 2.0.0) managed via `npm run docusaurus docs:version`"
- Add SEO metadata to all doc templates:
  - `docusaurus/src/theme/DocLayout/index.tsx`: inject meta tags for chapter `description`, `keywords`, `author`
  - Example: `<meta name="description" content="Chapter 1: ROS 2 installation and setup guides for Ubuntu 22.04" />`
- Create `robots.txt` + `sitemap.xml` generator (Docusaurus auto-generates; verify in build output)
- Add canonical URL support: `<link rel="canonical" href="https://[user].github.io/ai-book-paid-claude/docs/intro" />`

→ **DoD**:
  - ✅ Version config added (comments indicate future versioning workflow)
  - ✅ SEO metadata present in HTML head (inspect via `npm run build → build/index.html`)
  - ✅ `robots.txt` and `sitemap.xml` present in build/ after build
  - ✅ GitHub Pages site appears in search results preview (after indexing, 1–2 weeks)
  - ✅ Commit: "seo: Add versioning config + SEO metadata + sitemap"

---

**Checkpoint M1.A**: Docusaurus foundation complete — site builds, deploys to GitHub Pages, supports i18n translation workflows.

---

## Section B: Chapter Content Development (B-CH-001 to B-CH-006)

**Purpose**: Author 5 core chapters + 5 lab guides with code examples, ROS 2 scripts, and i18n scaffolding

**Milestone**: M1 (partially), M3 (completion)

### [B-CH-001] [Deps: A-DX-004] [Est: 2h] Chapter 1: Setup & Installation (core content)

**Description**:
- Author `docusaurus/docs/chapter1/setup.md` (English):
  - Section 1.1: Ubuntu 22.04 installation walkthrough (VirtualBox or cloud)
  - Section 1.2: ROS 2 Humble repository setup + apt install
  - Section 1.3: Verification: `ros2 --version`, `source /opt/ros/humble/setup.bash`
  - Section 1.4: Workspace setup (`ros2_ws/src/`, colcon build)
  - Code examples: bash installation commands, Dockerfile alternative
  - Callouts: "⚠️ DO NOT use ROS 1" + "✅ ROS 2 Humble is stable + recommended"
- Create placeholder `docusaurus/i18n/ur/docusaurus-plugin-content-docs/current/chapter1/setup.md` (to be translated)
- Create lab script `docusaurus/docs/labs/lab1.md`:
  - "Lab 1: Verify ROS 2 Installation"
  - Validation commands: `ros2 topic list`, `ros2 service list`
  - Expected output snippets
  - Estimated time: 30 minutes

→ **DoD**:
  - ✅ Chapter 1 renders correctly in dev server; no TypeScript/syntax errors
  - ✅ Code blocks syntax-highlighted (bash, python)
  - ✅ Lab validation commands documented with expected output
  - ✅ Urdu placeholder exists; translation ready
  - ✅ Commit: "content: Chapter 1 — Setup & Installation (English + Urdu scaffold)"

---

### [B-CH-002] [Deps: B-CH-001] [Est: 2.5h] Chapter 2: ROS 2 Architecture & Core Concepts

**Description**:
- Author `docusaurus/docs/chapter2/architecture.md`:
  - Section 2.1: Nodes, topics, services, actions (conceptual overview)
  - Section 2.2: Middleware abstraction (DDS)
  - Section 2.3: Messages + QoS policies (Reliability, History, Durability)
  - Section 2.4: Executors + threading model
  - Diagrams: ASCII art or Mermaid flowcharts (e.g., publisher → topic → subscriber)
  - Code examples: minimal ROS 2 publisher/subscriber Python
- Create lab script `docusaurus/docs/labs/lab2.md`:
  - "Lab 2: Create Your First Publisher & Subscriber"
  - Step-by-step: write `talker.py`, `listener.py` in workspace
  - Run `ros2 run package_name talker` + `ros2 run package_name listener`
  - Verify messages flow; check latency with `ros2 topic echo /topic --print-all-fields`
- Add Urdu placeholder

→ **DoD**:
  - ✅ Chapter 2 diagrams render (Mermaid or embedded images)
  - ✅ Python code examples runnable (verified syntax)
  - ✅ Lab 2 validation commands documented + tested locally
  - ✅ Urdu placeholder in place
  - ✅ Commit: "content: Chapter 2 — ROS 2 Architecture (with Mermaid diagrams)"

---

### [B-CH-003] [Deps: B-CH-002] [Est: 2.5h] Chapter 3: Publisher-Subscriber Pattern (Deep Dive)

**Description**:
- Author `docusaurus/docs/chapter3/pubsub.md`:
  - Section 3.1: Message filtering + QoS matching
  - Section 3.2: Latency optimization (message size, DDS tuning)
  - Section 3.3: Multi-topic subscriptions (callbacks)
  - Section 3.4: Built-in message types (sensor_msgs/JointState, geometry_msgs/Twist)
  - Code examples: Pub-Sub with QoS settings, callback registration
  - Citation format per spec: `[Chapter 3, Section 3.2, lines 50–75]`
- Create lab script `docusaurus/docs/labs/lab3.md`:
  - "Lab 3: Build a Multi-Sensor Publisher Network"
  - Use `sensor_msgs/JointState` for joint angles
  - Multiple publishers → single topic → multiple subscribers
  - Measure throughput, latency (use `ros2 topic stat`)
- Add Urdu placeholder

→ **DoD**:
  - ✅ Chapter 3 code examples run without errors (syntax verified)
  - ✅ QoS examples show clear before/after latency improvement
  - ✅ Lab 3 validates `sensor_msgs/JointState` message structure
  - ✅ Citation format matches spec (Chapter/Section/line-range)
  - ✅ Commit: "content: Chapter 3 — Pub-Sub Deep Dive (QoS + sensor_msgs)"

---

### [B-CH-004] [Deps: B-CH-003] [Est: 2.5h] Chapter 4: Services & Actions (Request-Response)

**Description**:
- Author `docusaurus/docs/chapter4/services-actions.md`:
  - Section 4.1: Service definition (.srv files)
  - Section 4.2: Service servers + clients (blocking/async)
  - Section 4.3: Actions vs services; goal-feedback-result pattern
  - Section 4.4: Built-in action types (e.g., control_msgs/FollowJointTrajectory for robot arm)
  - Code examples: Simple service server (add two ints), action server with feedback
- Create lab script `docusaurus/docs/labs/lab4.md`:
  - "Lab 4: Implement a Robot Arm Control Service"
  - Service: `move_arm(joint_angles)` → `success: bool`
  - Action: `move_arm_trajectory(goal)` → progress feedback
  - Test with `ros2 service call`, `ros2 action send_goal`
- Add Urdu placeholder

→ **DoD**:
  - ✅ Chapter 4 code compiles (Python syntax verified)
  - ✅ Lab 4 validates service call + action flow
  - ✅ Feedback loop in action example produces console output
  - ✅ Urdu placeholder added
  - ✅ Commit: "content: Chapter 4 — Services & Actions (request-response patterns)"

---

### [B-CH-005] [Deps: B-CH-004] [Est: 3h] Chapter 5: Advanced Topics (Transform, Simulation, Testing)

**Description**:
- Author `docusaurus/docs/chapter5/advanced.md`:
  - Section 5.1: TF2 (transform library) for coordinate frames
  - Section 5.2: Gazebo simulation introduction (simulation vs real)
  - Section 5.3: Testing ROS 2 nodes (pytest + launch_pytest)
  - Section 5.4: Debugging tools (rqt, rviz2 basics)
  - Code examples: TF2 listener/broadcaster, Gazebo world file, pytest for node
- Create lab script `docusaurus/docs/labs/lab5.md`:
  - "Lab 5: Simulate a Robot Arm in Gazebo + Run Tests"
  - Launch Gazebo with URDF model
  - Publish joint commands via ROS 2
  - Run pytest to validate command execution
  - Measured: simulation runs 100 steps; all tests PASS
- Add Urdu placeholder

→ **DoD**:
  - ✅ Chapter 5 code examples validate (syntax + semantics)
  - ✅ Lab 5: Gazebo simulation launches without errors
  - ✅ Lab 5: pytest runs and reports ≥3 passing tests
  - ✅ All labs 1–5 have documented expected outputs
  - ✅ Commit: "content: Chapter 5 — Advanced (TF2, Gazebo, Testing)"

---

### [B-CH-006] [Deps: B-CH-001 to B-CH-005] [Est: 1.5h] Translate Urdu versions (English → Urdu)

**Description**:
- Coordinate with translator (native Urdu speaker) or use professional translation service:
  - Translate all Chapter 1–5 markdown + code comments into Urdu
  - Preserve code syntax (Python, bash unchanged)
  - Preserve ROS 2 terminology where applicable (e.g., "node", "topic" → Urdu transliteration + explanation)
  - Place translations in: `docusaurus/i18n/ur/docusaurus-plugin-content-docs/current/chapter*/`
- Validate Urdu rendering:
  - Run `npm run build` with `i18n.defaultLocale = 'ur'` in config
  - Check that all chapter pages display in Urdu
  - Verify RTL (right-to-left) text rendering

→ **DoD**:
  - ✅ All Chapter 1–5 + Lab 1–5 translated to Urdu
  - ✅ Docusaurus builds with Urdu as default locale; no rendering errors
  - ✅ RTL text displayed correctly
  - ✅ Code examples remain in English (no translation)
  - ✅ Commit: "i18n: Translate Chapters 1–5 + Labs 1–5 to Urdu (RTL + locale)"

---

**Checkpoint M1.B**: All chapter content authored (English + Urdu scaffolding); labs 1–5 have validation commands. Ready for RAG chunking + indexing.

---

## Section C: FastAPI Backend (C-API-001 to C-API-006)

**Purpose**: Build REST API for chat, session management, metrics, and OpenAI integration

**Milestone**: M1 (partial setup), M2–M3 (full implementation)

### [C-API-001] [Est: 1.5h] Setup FastAPI project structure + dependencies

**Description**:
- Create `backend/` directory at repository root
- Initialize Python project:
  ```bash
  mkdir backend
  cd backend
  python3.11 -m venv venv
  source venv/bin/activate  # or . venv\Scripts\activate on Windows
  ```
- Create `backend/requirements.txt`:
  ```
  fastapi==0.109.0
  uvicorn==0.27.0
  pydantic==2.5.0
  sqlalchemy==2.0.23
  asyncpg==0.29.0  # Async PostgreSQL driver
  qdrant-client==2.7.0
  openai==1.6.0
  opentelemetry-api==1.21.0
  opentelemetry-sdk==1.21.0
  opentelemetry-exporter-otlp==0.42b0
  python-dotenv==1.0.0
  pytest==7.4.3
  pytest-asyncio==0.21.1
  ```
- Install: `pip install -r requirements.txt`
- Create project structure:
  ```
  backend/
  ├── app/
  │   ├── __init__.py
  │   ├── main.py  (FastAPI app)
  │   ├── models/
  │   │   ├── __init__.py
  │   │   ├── user.py
  │   │   ├── session.py
  │   │   └── message.py
  │   ├── services/
  │   │   ├── __init__.py
  │   │   ├── rag_service.py
  │   │   └── openai_service.py
  │   ├── api/
  │   │   ├── __init__.py
  │   │   └── chat.py (endpoints)
  │   ├── db/
  │   │   ├── __init__.py
  │   │   ├── database.py (Neon connection)
  │   │   └── migrations/ (Alembic scripts)
  │   └── config.py (settings, .env)
  ├── tests/
  │   ├── __init__.py
  │   ├── test_chat_api.py
  │   └── test_rag_service.py
  ├── .env (example; .env.example committed, .env ignored)
  ├── .env.example
  └── README.md
  ```
- Create `backend/app/config.py`:
  ```python
  from pydantic_settings import BaseSettings

  class Settings(BaseSettings):
      QDRANT_URL: str = "https://YOUR_QDRANT.qdrant.io"
      QDRANT_API_KEY: str
      DATABASE_URL: str  # postgresql://...@neon.tech
      OPENAI_API_KEY: str
      RAG_REFUSAL_THRESHOLD: float = 0.35

      class Config:
          env_file = ".env"

  settings = Settings()
  ```

→ **DoD**:
  - ✅ Python 3.11 venv created + all dependencies installed
  - ✅ Project structure matches template
  - ✅ `config.py` reads from `.env` without errors
  - ✅ Commit: "init: FastAPI backend project structure + dependencies"

---

### [C-API-002] [Deps: C-API-001] [Est: 1.5h] Setup database connection + Alembic migrations

**Description**:
- Initialize Alembic:
  ```bash
  cd backend
  alembic init db/migrations
  ```
- Configure `backend/db/migrations/alembic.ini`:
  - `sqlalchemy.url = driver://user:pass@localhost/dbname`
  - Reference `config.py` to load `DATABASE_URL` from `.env`
- Create `backend/db/database.py`:
  ```python
  from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
  from sqlalchemy.orm import sessionmaker
  from app.config import settings

  engine = create_async_engine(settings.DATABASE_URL, echo=False)
  AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

  async def get_db():
      async with AsyncSessionLocal() as session:
          yield session
  ```
- Create initial migration: `backend/db/migrations/versions/001_initial_schema.py`
  - Define all 6 tables from ADR-006: users, sessions, messages, feedback, personalization, i18n_prefs
  - Use SQLAlchemy ORM + Alembic autogenerate:
    ```bash
    alembic revision --autogenerate -m "Create initial schema"
    ```
- Apply migration:
  ```bash
  alembic upgrade head
  ```
- Test connection:
  ```python
  python -c "
  import asyncio
  from backend.app.db.database import engine
  async def test(): await engine.connect()
  asyncio.run(test())
  # Output: Connected to Neon
  ```

→ **DoD**:
  - ✅ Alembic initialized + migration scripts auto-generated
  - ✅ `alembic upgrade head` runs without errors
  - ✅ All 6 tables created in Neon with correct schema (verify via psql)
  - ✅ Async session manager functional
  - ✅ Commit: "db: Add Alembic migration + initial schema (6 tables)"

---

### [C-API-003] [Deps: C-API-002] [Est: 2h] Implement chat endpoint + session management

**Description**:
- Create `backend/app/api/chat.py`:
  ```python
  from fastapi import APIRouter, Depends, HTTPException
  from app.models.message import ChatRequest, ChatResponse
  from app.services.rag_service import rag_retrieve
  from app.db.database import get_db

  router = APIRouter(prefix="/api/v1", tags=["chat"])

  @router.post("/chat", response_model=ChatResponse)
  async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db)):
      # 1. Retrieve from Qdrant
      # 2. Generate response via OpenAI
      # 3. Store in Neon (session, message, citation)
      # 4. Return ChatResponse with citations + grounded flag
      pass
  ```
- Create `backend/app/models/message.py`:
  ```python
  from pydantic import BaseModel
  from typing import List, Optional

  class ChatRequest(BaseModel):
      query: str
      session_id: Optional[str] = None
      language: str = "en"  # "en" or "ur"

  class Citation(BaseModel):
      chapter: int
      section: str
      lines: tuple[int, int]  # (start, end)
      score: float

  class ChatResponse(BaseModel):
      answer: str
      citations: List[Citation]
      grounded: bool
      refusal_reason: Optional[str] = None
  ```
- Implement session creation:
  - GET `/api/v1/sessions/{session_id}` → returns session details
  - POST `/api/v1/sessions` → creates new session (user_id, language, locale)
- Add request logging middleware (FastAPI):
  ```python
  @app.middleware("http")
  async def log_requests(request: Request, call_next):
      start = time.time()
      response = await call_next(request)
      latency_ms = (time.time() - start) * 1000
      logger.info(f"Endpoint: {request.url.path} | Latency: {latency_ms:.1f}ms")
      return response
  ```

→ **DoD**:
  - ✅ FastAPI app starts: `uvicorn app.main:app --reload` (port 8000)
  - ✅ POST `/api/v1/chat` accepts ChatRequest; returns ChatResponse (skeleton, no RAG yet)
  - ✅ POST `/api/v1/sessions` creates session in Neon; returns session_id
  - ✅ Request latency logged to console
  - ✅ Tests pass: `pytest tests/test_chat_api.py::test_chat_endpoint`
  - ✅ Commit: "api: Implement chat endpoint + session management (skeleton)"

---

### [C-API-004] [Deps: C-API-003] [Est: 2h] Add Qdrant retrieval + refusal threshold logic

**Description**:
- Create `backend/app/services/rag_service.py`:
  ```python
  from qdrant_client import QdrantClient
  from app.config import settings

  client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)

  async def rag_retrieve(query: str, language: str, limit_k=5):
      # 1. Embed query via OpenAI embedding API
      embedding = await embed_query(query)

      # 2. Search Qdrant collection (e.g., book_v1_module1_en)
      collection_name = f"book_v1_module1_{language}"
      results = client.search(
          collection_name=collection_name,
          query_vector=embedding,
          limit=limit_k,
          score_threshold=None  # Retrieve all; filter in app
      )

      # 3. Check refusal threshold (ADR-005: >= 0.35)
      max_score = results[0].score if results else 0
      if max_score < settings.RAG_REFUSAL_THRESHOLD:
          return {
              "answer": f"I cannot answer '{query}' from the textbook.",
              "citations": [],
              "grounded": False,
              "refusal_reason": f"Low similarity: {max_score:.2f} < {settings.RAG_REFUSAL_THRESHOLD}"
          }

      # 4. Extract citations + re-rank (ADR-002: MMR top-k=8 → k=4)
      filtered_results = [r for r in results if r.score >= settings.RAG_REFUSAL_THRESHOLD]
      reranked = mmr_rerank(filtered_results, k=4)

      return format_retrieval_result(reranked)
  ```
- Implement `embed_query()`:
  ```python
  from openai import AsyncOpenAI

  openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

  async def embed_query(query: str, cache=True):
      # With caching (1hr TTL) to reduce API calls
      if cache:
          cached = await redis.get(f"embedding:{hash(query)}")
          if cached: return json.loads(cached)

      response = await openai_client.embeddings.create(
          model="text-embedding-3-small",
          input=query
      )
      embedding = response.data[0].embedding

      if cache:
          await redis.setex(f"embedding:{hash(query)}", 3600, json.dumps(embedding))

      return embedding
  ```
- Implement `mmr_rerank()` (Maximal Marginal Relevance):
  - Select top-k=4 results that maximize relevance while minimizing redundancy
  - Formula: MMR(i) = λ * sim(query, doc_i) - (1-λ) * max(sim(doc_j, doc_i)) for j in selected

→ **DoD**:
  - ✅ `rag_retrieve()` connects to Qdrant; retrieves + filters by threshold
  - ✅ Refusal threshold logic works: query with score <0.35 → refusal
  - ✅ Embedding cached (mock Redis in tests)
  - ✅ MMR re-ranking reduces top-8 → top-4 results
  - ✅ Tests pass: `pytest tests/test_rag_service.py::test_refusal_threshold`
  - ✅ Commit: "api: Add Qdrant retrieval + refusal threshold (ADR-005)"

---

### [C-API-005] [Deps: C-API-004] [Est: 2h] Integrate OpenAI Agents API for response generation

**Description**:
- Create `backend/app/services/openai_service.py`:
  ```python
  from openai import AsyncOpenAI
  from app.config import settings

  openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

  async def generate_response(query: str, context: str, language: str = "en"):
      # 1. Build prompt with context
      system_prompt = f"""You are a helpful ROS 2 learning assistant for Module 1 (ROS 2 Fundamentals).
      Answer questions ONLY based on the provided textbook context.
      If context is insufficient, refuse politely and suggest relevant chapters.
      Language: {language}
      """

      user_prompt = f"""Question: {query}

      Textbook context:
      {context}

      Answer (cite specific chapters/sections):"""

      # 2. Call OpenAI Agents API
      response = await openai_client.beta.assistants.messages.create(
          model="gpt-4",
          instructions=system_prompt,
          messages=[{"role": "user", "content": user_prompt}],
          max_tokens=2000  # ADR-004: token cap
      )

      # 3. Extract response + token usage
      answer_text = response.content[0].text
      tokens_used = response.usage.completion_tokens + response.usage.prompt_tokens

      # 4. Estimate cost
      cost = tokens_used * 0.0001  # Approximate; check OpenAI pricing

      return {
          "answer": answer_text,
          "tokens": tokens_used,
          "cost": cost
      }
  ```
- Integrate into chat endpoint:
  ```python
  @router.post("/api/v1/chat", response_model=ChatResponse)
  async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db)):
      # 1. RAG retrieve
      retrieval_result = await rag_retrieve(request.query, request.language)

      if retrieval_result["refusal_reason"]:
          return ChatResponse(**retrieval_result)

      # 2. Generate response
      context = "\n".join([r.payload["content"] for r in retrieval_result["chunks"]])
      openai_result = await generate_response(request.query, context, request.language)

      # 3. Store in Neon
      session = await db.execute(select(Session).where(Session.id == request.session_id))
      message = Message(
          session_id=request.session_id,
          role="user",
          content=request.query,
          created_at=datetime.now()
      )
      db.add(message)
      await db.commit()

      # 4. Return response
      return ChatResponse(
          answer=openai_result["answer"],
          citations=extract_citations(retrieval_result["chunks"]),
          grounded=True
      )
  ```

→ **DoD**:
  - ✅ OpenAI Agents API integration functional
  - ✅ Response generation respects 2000-token limit
  - ✅ Cost logging: `tokens_used` + `api_cost` recorded
  - ✅ Chat flow end-to-end: query → RAG → OpenAI → response stored in DB
  - ✅ Tests pass: `pytest tests/test_chat_api.py::test_chat_with_rag`
  - ✅ Commit: "api: Integrate OpenAI Agents API + cost tracking (ADR-004)"

---

### [C-API-006] [Deps: C-API-005] [Est: 1.5h] Add OpenTelemetry instrumentation + metrics logging

**Description**:
- Setup OpenTelemetry SDK in `backend/app/main.py`:
  ```python
  from opentelemetry import trace, metrics
  from opentelemetry.sdk.trace import TracerProvider
  from opentelemetry.sdk.trace.export import BatchSpanProcessor
  from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
  from opentelemetry.sdk.metrics import MeterProvider

  trace.set_tracer_provider(TracerProvider())
  trace.get_tracer_provider().add_span_processor(
      BatchSpanProcessor(OTLPSpanExporter(otlp_endpoint="http://localhost:4317"))
  )

  tracer = trace.get_tracer(__name__)
  meter = metrics.get_meter(__name__)
  ```
- Add middleware to log latency + tokens:
  ```python
  @app.middleware("http")
  async def trace_middleware(request: Request, call_next):
      with tracer.start_as_current_span("http.request") as span:
          start = time.time()
          response = await call_next(request)
          latency_ms = (time.time() - start) * 1000

          span.set_attribute("http.endpoint", request.url.path)
          span.set_attribute("http.latency_ms", latency_ms)

          # Store in Neon metrics table
          await log_metric({
              "endpoint": request.url.path,
              "latency_ms": latency_ms,
              "status": response.status_code
          })

          return response
  ```
- Create `backend/app/db/metrics.py`:
  ```python
  async def log_metric(data: dict):
      # Insert into metrics table (Neon)
      # Fields: latency_ms, tokens_used, api_cost, created_at
      pass
  ```
- Create metrics report script `backend/scripts/metrics-report.py`:
  - Query Neon metrics table for past 7 days
  - Calculate P50, P95 latency
  - Sum API costs
  - Generate markdown report
  - Output: `history/prompts/general/metrics-YYYY-MM-DD.md`

→ **DoD**:
  - ✅ OpenTelemetry traces all HTTP requests
  - ✅ Latency metrics recorded in Neon `metrics` table
  - ✅ Weekly metrics report generated (P50, P95, cost)
  - ✅ No performance regression: middleware overhead <10ms
  - ✅ Tests pass: `pytest tests/test_metrics.py`
  - ✅ Commit: "observability: Add OpenTelemetry + metrics logging (ADR-004)"

---

**Checkpoint M3.C**: FastAPI backend complete with RAG retrieval, OpenAI integration, session management, and observability.

---

## Section D: RAG Validation & Testing (D-RAG-001 to D-RAG-004)

**Purpose**: Validate chunking strategy, re-ranking, refusal accuracy, and groundedness

**Milestone**: M3

### [D-RAG-001] [Deps: B-CH-005, C-API-004] [Est: 1.5h] Validate chunking strategy (768 tokens ± 256 range)

**Description**:
- Create `backend/scripts/validate-chunking.py`:
  - Read all chapter markdown files from `docusaurus/docs/chapter*/`
  - Split using langchain's `RecursiveCharacterTextSplitter` with:
    - `chunk_size=768` tokens
    - `chunk_overlap=128` tokens
  - Validate:
    - All chunks within 768 ± 256 range (512–1024 tokens)
    - Overlap exactly 128 tokens
    - Content_hash stable (same chapter → same hash)
  - Output: `backend/reports/chunking-validation.json`
    ```json
    {
      "total_chunks": 156,
      "avg_chunk_size": 768,
      "chunks_in_range": 155,
      "out_of_range": 1,
      "overlap_avg": 128.2
    }
    ```
- Run validation:
  ```bash
  python backend/scripts/validate-chunking.py
  ```

→ **DoD**:
  - ✅ All chapters chunked consistently (768 ± 256 tokens)
  - ✅ Chunks persisted to file for embedding
  - ✅ Validation report: ≥95% chunks in range
  - ✅ Commit: "test: Add chunking strategy validation (ADR-002)"

---

### [D-RAG-002] [Deps: D-RAG-001, F-VS-003] [Est: 1.5h] Validate re-ranking algorithm (MMR: k=8 → k=4)

**Description**:
- Create `backend/scripts/validate-reranking.py`:
  - Use test queries (10–15 diverse questions across all chapters)
  - For each query:
    - Retrieve top-k=8 results from Qdrant
    - Apply MMR re-ranking → top-k=4
    - Measure:
      - Relevance score drop (original top-8 avg vs. MMR top-4 avg)
      - Diversity improvement (max pairwise cosine distance in top-4 vs. top-8)
  - Output: `backend/reports/reranking-validation.json`
    ```json
    {
      "test_queries": 15,
      "avg_relevance_drop_percent": 2.3,
      "diversity_improvement_percent": 15.7,
      "status": "PASS"
    }
    ```

→ **DoD**:
  - ✅ MMR re-ranking reduces from 8 → 4 results
  - ✅ Relevance drop <5%; diversity improvement >10%
  - ✅ Reranking adds <50ms latency (acceptable per ADR-004)
  - ✅ Commit: "test: Add MMR re-ranking validation (ADR-002)"

---

### [D-RAG-003] [Deps: C-API-004] [Est: 1.5h] Validate refusal accuracy (threshold=0.35, 50-query test set)

**Description**:
- Create `backend/scripts/eval-refusal-correctness.py`:
  - Define test set: 50 queries (25 in-scope Module 1, 25 out-of-scope)
    - **In-scope**: "What is a ROS 2 node?", "How do I create a publisher?", etc. (from chapters)
    - **Out-of-scope**: "How do I use ROS 1?", "What is deep learning?", etc. (outside scope)
  - For each query:
    - Call chat endpoint
    - Check: is_refused = (response.refusal_reason is not None)
    - Expected: is_refused == (not is_in_scope)
  - Output: `backend/reports/refusal-validation.json`
    ```json
    {
      "total_queries": 50,
      "correct_decisions": 48,
      "accuracy": 0.96,
      "false_positives": 1,
      "false_negatives": 1,
      "status": "PASS (≥90% target met)"
    }
    ```

→ **DoD**:
  - ✅ Refusal accuracy ≥90% (target per ADR-005)
  - ✅ Test queries documented + reproducible
  - ✅ Test result logged; CI/CD fails if accuracy <90%
  - ✅ Commit: "test: Add refusal accuracy evaluation (ADR-005)"

---

### [D-RAG-004] [Deps: D-RAG-002, D-RAG-003] [Est: 1h] Generate groundedness + hallucination audit report

**Description**:
- Create `backend/scripts/audit-groundedness.py`:
  - Run 20 test queries through full chat pipeline
  - For each response:
    - Verify: citations include only retrieved chunks (no hallucinations)
    - Measure: citation coverage (% of response sentences supported by citations)
    - Log: query → top-k chunks → response → citations → groundedness score
  - Output: `backend/reports/groundedness-audit.json`
    ```json
    {
      "test_queries": 20,
      "avg_citation_coverage": 0.95,
      "hallucinations_detected": 0,
      "status": "PASS (0 hallucinations, ≥90% citation coverage)"
    }
    ```
- Produce final report: `history/prompts/general/rag-validation-report.md`
  - Summary: chunking valid, re-ranking effective, refusal accurate, groundedness verified
  - Sections: D-RAG-001 results, D-RAG-002 results, D-RAG-003 results, D-RAG-004 results
  - Conclusion: "Module 1 RAG pipeline ready for user testing"

→ **DoD**:
  - ✅ All D-RAG validation reports generated
  - ✅ Groundedness audit: 0 hallucinations, ≥90% citation coverage
  - ✅ Final report published: `history/prompts/general/rag-validation-report.md`
  - ✅ All D-RAG acceptance criteria met
  - ✅ Commit: "test: Add groundedness audit + final RAG validation report (ADR-005)"

---

**Checkpoint M3.D**: RAG pipeline validated — chunking, re-ranking, refusal, groundedness all meet acceptance criteria.

---

## Section E: User Testing & i18n Validation (E-UV-001 to E-UV-005)

**Purpose**: Validate chatbot with real learners; test i18n workflows; prepare for launch

**Milestone**: M4

### [E-UV-001] [Deps: C-API-006, D-RAG-004] [Est: 1.5h] Setup user testing infrastructure (feedback collection)

**Description**:
- Deploy feedback form in Docusaurus:
  - Add sticky component at bottom of each chapter: "Was this chapter helpful?"
  - Feedback form (Google Forms or inline):
    - Q1: "How clear was this chapter? (1–5 stars)"
    - Q2: "Did the labs work for you? (Yes/No)"
    - Q3: "What confused you?" (open text)
    - Q4: "Language preference? (en/ur)" (auto-filled based on locale)
- Store feedback in Neon `feedback` table:
  - `user_id` (anonymous)
  - `session_id`
  - `message_id` (if feedback on specific chat message)
  - `rating` (1–5)
  - `comment` (text)
  - `created_at`
- Create feedback dashboard endpoint:
  - GET `/api/v1/feedback/summary` → return: avg_rating, comment_count, language_distribution
- Test collection: 10 beta testers (5 English, 5 Urdu)

→ **DoD**:
  - ✅ Feedback form deployed in Docusaurus + integrated with FastAPI
  - ✅ Feedback stored in Neon; retrieval working
  - ✅ Dashboard endpoint returns meaningful summaries
  - ✅ Commit: "feat: Add user feedback collection + dashboard (E-UV)"

---

### [E-UV-002] [Deps: E-UV-001] [Est: 2h] Conduct user testing session (10 beta testers, 1 hour each)

**Description**:
- Recruit 10 beta testers:
  - 5 English speakers (varied ROS 2 experience: 0–5 years)
  - 5 Urdu speakers (same experience distribution)
- Testing protocol (per tester):
  - 1. Read Chapter 1 + run Lab 1 (15 min)
  - 2. Ask chatbot 5 questions about Chapter 1–2 content (15 min)
  - 3. Submit feedback form (5 min)
  - 4. Interview: "What was confusing? Any hallucinations? Language OK?" (10 min)
  - 5. Collect session logs (for later analysis)
- Metrics collected:
  - **Clarity**: avg chapter rating (target: ≥4/5)
  - **Accuracy**: hallucination count (target: 0)
  - **Accessibility**: refusal accuracy (target: ≥90%)
  - **i18n**: Urdu rendering issues (target: 0 critical)
- Document findings in `history/prompts/general/user-testing-report.md`

→ **DoD**:
  - ✅ 10 testers complete testing sessions
  - ✅ Feedback collected: ratings, comments, logs
  - ✅ Clarity ≥4/5 on average
  - ✅ Zero hallucinations reported
  - ✅ Refusal accuracy validated by testers (e.g., "chatbot correctly refused ROS 1 question")
  - ✅ Urdu rendering confirmed working (RTL text, no encoding issues)
  - ✅ Commit: "test: User testing report (10 beta testers, en/ur)"

---

### [E-UV-003] [Deps: E-UV-002] [Est: 1.5h] Fix i18n issues + validate Urdu RTL rendering

**Description**:
- Address findings from E-UV-002:
  - Any missing Urdu translations → complete translation
  - Any RTL rendering issues (e.g., punctuation placement) → CSS fixes
  - Any encoding errors (UTF-8 validation) → verify in HTML meta tags
- Regression testing:
  - Build Docusaurus with Urdu locale
  - Screenshot all chapter pages
  - Verify: no text overflow, correct RTL, proper glyph rendering
- Test in multiple browsers:
  - Chrome (desktop + mobile)
  - Firefox
  - Safari (iOS)
- Document fixes in commit message

→ **DoD**:
  - ✅ All Urdu translation gaps filled
  - ✅ RTL rendering correct across browsers
  - ✅ UTF-8 encoding validated
  - ✅ Mobile responsive (no overflow on <480px screens)
  - ✅ Commit: "i18n: Fix Urdu rendering + RTL layout (E-UV-003)"

---

### [E-UV-004] [Deps: E-UV-003] [Est: 1h] Deploy to production (GitHub Pages) + validate live

**Description**:
- Merge `001-ros2-fundamentals` branch to `master` (or main):
  ```bash
  git checkout master
  git merge 001-ros2-fundamentals --no-ff -m "Release: Module 1 (ROS 2 Fundamentals) to production"
  git push origin master
  ```
- CI/CD automatically triggers:
  - Build Docusaurus + FastAPI backend
  - Run all tests (E-RAG, user testing, i18n validation)
  - Deploy to GitHub Pages (Docusaurus frontend)
  - Deploy FastAPI backend to [cloud provider, e.g., Render, Railway, Fly.io]
- Validate live deployment:
  - Access Docusaurus site: `https://[user].github.io/ai-book-paid-claude/`
  - Test chat endpoint: POST `https://api-[domain]/api/v1/chat`
  - Verify: response latency <2.5s (per ADR-004, P95 SLO)
  - Check GitHub Pages indexing (may take 1–2 weeks for SEO)
- Document deployment in `DEPLOYMENT.md`

→ **DoD**:
  - ✅ Code merged to master; CI/CD pipeline successful
  - ✅ Docusaurus site live at GitHub Pages URL
  - ✅ FastAPI backend live; chat endpoint responds <2.5s
  - ✅ Smoke tests pass (manual testing of 5 queries)
  - ✅ Commit: "release: Deploy Module 1 to production (GitHub Pages + API)"

---

### [E-UV-005] [Deps: E-UV-004] [Est: 0.5h] Create quickstart + launch documentation

**Description**:
- Create `QUICKSTART.md`:
  - Link to live Docusaurus site
  - Screenshots of key chapters + chat interface
  - First 5-minute walkthrough: read Chapter 1, ask a question
  - Expected response time, citation format
  - Known limitations (Urdu translation still in progress)
- Create `LAUNCH.md`:
  - Module 1 scope: 5 chapters, 5 labs, chat on all content
  - Success criteria met: all D-RAG + E-UV tests pass
  - Performance: P50 ≤1200ms, P95 ≤2500ms (from ADR-004 metrics)
  - Feedback summary: 10 testers, avg rating 4.2/5, 0 hallucinations
  - Next steps: Module 2 planning, scale testing, optimization
- Update `README.md` at repository root:
  - Link to QUICKSTART.md + LAUNCH.md
  - Module 1 status: "🚀 Live"
  - Links to Docusaurus + GitHub Pages

→ **DoD**:
  - ✅ QUICKSTART.md complete + tested (walk-through works)
  - ✅ LAUNCH.md documents success criteria + next steps
  - ✅ README.md updated with live links
  - ✅ All documentation published
  - ✅ Commit: "docs: Add QUICKSTART + LAUNCH documentation"

---

**Checkpoint M4.E**: Module 1 launched to production. User testing complete. Documentation published.

---

## Section F: Vector Search & Indexing (F-VS-001 to F-VS-004)

**Purpose**: Index chapters into Qdrant; validate vector quality; prepare for retrieval

**Milestone**: M2 (precedes chat API)

### [F-VS-001] [Deps: B-CH-005, D-RAG-001] [Est: 1.5h] Setup Qdrant collections + schema

**Description**:
- Initialize Qdrant collections per ADR-003:
  - `book_v1_module1_en` (English vectors)
  - `book_v1_module1_ur` (Urdu vectors, future)
- Create `backend/scripts/init-qdrant-collections.py`:
  ```python
  from qdrant_client import QdrantClient
  from qdrant_client.models import VectorParams, Distance, HnswConfigDiff

  client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

  for language in ["en", "ur"]:
      collection_name = f"book_v1_module1_{language}"
      client.recreate_collection(
          collection_name=collection_name,
          vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
          hnsw_config=HnswConfigDiff(m=16, ef_construct=200, ef_search=200)
      )
      print(f"Created collection: {collection_name}")
  ```
- Run script:
  ```bash
  python backend/scripts/init-qdrant-collections.py
  ```
- Validate collections exist:
  - Query Qdrant API: GET `/collections`
  - Verify: 2 collections with correct schema (HNSW, cosine, 1536 dims)

→ **DoD**:
  - ✅ Both collections created in Qdrant Cloud free tier
  - ✅ Schema validated (1536 dims, cosine distance, HNSW index)
  - ✅ Collections ready for indexing
  - ✅ Commit: "setup: Initialize Qdrant collections (en, ur) with schema"

---

### [F-VS-002] [Deps: F-VS-001] [Est: 2h] Index chapters into Qdrant (768-token chunks, OpenAI embeddings)

**Description**:
- Create `backend/scripts/index-chapters.py`:
  ```python
  from langchain.embeddings.openai import OpenAIEmbeddings
  from qdrant_client import QdrantClient
  import hashlib

  embeddings = OpenAIEmbeddings(model="text-embedding-3-small", api_key=OPENAI_API_KEY)
  client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

  # 1. Load + chunk all chapters
  chunks = load_and_chunk_chapters(
      doc_dir="docusaurus/docs/",
      chunk_size=768,
      chunk_overlap=128
  )

  # 2. Generate embeddings (batch for efficiency)
  vectors = embeddings.embed_documents([c["content"] for c in chunks])

  # 3. Upsert to Qdrant with metadata
  for idx, (chunk, vector) in enumerate(zip(chunks, vectors)):
      payload = {
          "module": 1,
          "chapter": chunk["chapter"],
          "section": chunk["section"],
          "concepts": chunk["concepts"],
          "line_range": chunk["line_range"],
          "citation": chunk["citation"],
          "language": "en",
          "book_version": "1.0.0",
          "content_hash": hashlib.sha256(chunk["content"].encode()).hexdigest(),
          "content": chunk["content"]
      }
      client.upsert(
          collection_name="book_v1_module1_en",
          points=[PointStruct(id=idx, vector=vector, payload=payload)]
      )
      print(f"Indexed chunk {idx}/{len(chunks)}")
  ```
- Run indexing:
  ```bash
  python backend/scripts/index-chapters.py
  ```
- Validate:
  - Query Qdrant: GET `/collections/book_v1_module1_en/points?limit=5`
  - Verify: ≥150 chunks indexed, each with payload

→ **DoD**:
  - ✅ All chapters (1–5) indexed into Qdrant
  - ✅ Embeddings generated via OpenAI API
  - ✅ Metadata (chapter, section, citation) populated for all chunks
  - ✅ Indexing latency: <5 min for all content
  - ✅ Vector count: ~200–300 per language (free tier safe)
  - ✅ Commit: "data: Index Module 1 chapters into Qdrant (768-token chunks)"

---

### [F-VS-003] [Deps: F-VS-002] [Est: 1.5h] Validate vector quality + retrieval latency

**Description**:
- Create `backend/scripts/validate-vectors.py`:
  - Generate test query embeddings (5 queries per chapter)
  - Search Qdrant; measure:
    - **Latency**: query time (target: <200ms per ADR-004)
    - **Quality**: do top-k results match expected chapters?
    - **Coverage**: does each chapter have at least 3 retrievable queries?
  - Output: `backend/reports/vector-validation.json`
    ```json
    {
      "total_test_queries": 25,
      "avg_search_latency_ms": 85,
      "p95_latency_ms": 150,
      "quality_score": 0.96,
      "chapter_coverage": [1, 2, 3, 4, 5],
      "status": "PASS"
    }
    ```
- Manual spot-check:
  - Query: "What is a ROS 2 node?"
  - Expected top result: Chapter 2, Section 2.1
  - Verify: embedding search returns Chapter 2 content as top-1

→ **DoD**:
  - ✅ Search latency <200ms (p95)
  - ✅ Quality score ≥0.9 (top results match expected chapters)
  - ✅ All chapters covered by retrievable queries
  - ✅ Spot-checks confirm semantic relevance
  - ✅ Commit: "test: Validate vector quality + search latency (F-VS)"

---

### [F-VS-004] [Deps: F-VS-003, D-RAG-001] [Est: 1h] Create indexing + rollback procedures

**Description**:
- Document indexing procedure in `backend/docs/INDEXING.md`:
  1. Backup current collection: `book_v1_module1_en_backup_YYYYMMDD`
  2. Create new collection: `book_v1_module1_en_v2`
  3. Index fresh chunks
  4. Run validation (F-VS-003)
  5. If valid: update API config to use `book_v1_module1_en_v2`
  6. Archive old collection (keep backup)
- Create rollback script `backend/scripts/rollback-index.py`:
  ```python
  # Revert API to use previous collection if new indexing fails
  update_api_config(ACTIVE_COLLECTION="book_v1_module1_en")
  ```
- Test rollback:
  - Index chapter with intentional error
  - Trigger rollback
  - Verify API reverts to previous working collection

→ **DoD**:
  - ✅ Indexing procedure documented + reproducible
  - ✅ Rollback script tested; successfully reverts to prior collection
  - ✅ Zero-downtime re-indexing possible (swap at API layer)
  - ✅ Backup collections retained per ADR-003
  - ✅ Commit: "ops: Add indexing + rollback procedures (F-VS-004)"

---

**Checkpoint M2.F**: Vector search operational — Qdrant collections indexed, quality validated, retrieval <200ms.

---

## Cross-Section Dependencies & Critical Path

### Dependency Graph

```
Setup Phase:
  A-DX-001 ──→ A-DX-002, A-DX-003, A-DX-004, A-DX-005
  C-API-001 ──→ C-API-002, C-API-003, C-API-004, C-API-005, C-API-006

Content Phase (Parallel):
  A-DX-004 ──→ B-CH-001 ──→ B-CH-002 ──→ ... ──→ B-CH-005 ──→ B-CH-006

Vector Phase (Precedes Chat):
  B-CH-005 + D-RAG-001 ──→ F-VS-001 ──→ F-VS-002 ──→ F-VS-003, F-VS-004

Chat Phase:
  C-API-002 + F-VS-003 ──→ C-API-004 ──→ C-API-005, C-API-006

Validation Phase:
  D-RAG-001 ──→ D-RAG-002 ──→ D-RAG-003 ──→ D-RAG-004

User Testing Phase:
  C-API-006 + D-RAG-004 ──→ E-UV-001 ──→ E-UV-002 ──→ E-UV-003, E-UV-004 ──→ E-UV-005
```

### Critical Path (Longest Dependency Chain)

1. A-DX-001 (1.5h)
2. B-CH-001 (2h) — depends on A-DX-004, which depends on A-DX-001
3. B-CH-002 (2.5h)
4. B-CH-003 (2.5h)
5. B-CH-004 (2.5h)
6. B-CH-005 (3h)
7. F-VS-001 (1.5h) — depends on B-CH-005
8. F-VS-002 (2h)
9. C-API-004 (2h) — depends on F-VS-003 (1.5h) + C-API-002 (1.5h, depends on C-API-001)
10. C-API-005 (2h)
11. D-RAG-004 (1h)
12. E-UV-002 (2h)
13. E-UV-004 (1h)

**Total Critical Path**: ~38–40 hours (if single developer; parallelizable sections reduce with team)

---

## Milestone Gantt (Estimated, Single Developer)

```
Week 1:
  M1.A (Docusaurus) ██████ 7.5h
  M1.B.1 (Ch1–2) █████ 4.5h

Week 2:
  M1.B.2 (Ch3–4) █████ 5h
  M1.B.3 (Ch5 + Urdu) ████ 4.5h

Week 3:
  M2.F (Vector indexing) ██████ 6h
  C-API-001, C-API-002 ███ 3h

Week 4:
  C-API-003, C-API-004 ████ 4h
  D-RAG-001, D-RAG-002 ███ 3h

Week 5:
  C-API-005, C-API-006 ███ 3.5h
  D-RAG-003, D-RAG-004 ██ 2.5h

Week 6:
  E-UV-001 to E-UV-005 █████ 6.5h
  (Production deployment + docs)
```

**Estimate**: 5–6 weeks (single developer, serial execution) or 3–4 weeks (2–3 developers, parallel sections)

---

## Acceptance Criteria Summary

### Section A: Docusaurus ✅
- [ ] Site builds locally + deploys to GitHub Pages via CI/CD
- [ ] i18n configured (en/ur locales with sidebar + navigation)
- [ ] Math + search plugins functional
- [ ] SEO metadata + versioning configured

### Section B: Chapters ✅
- [ ] All 5 chapters authored (English) with code examples
- [ ] All 5 labs scripted with validation commands
- [ ] Urdu translations completed (RTL rendering verified)
- [ ] Citations follow spec format

### Section C: FastAPI ✅
- [ ] Chat endpoint responds with RAG-generated answers + citations
- [ ] Session management (create/retrieve sessions)
- [ ] Qdrant retrieval + OpenAI integration functional
- [ ] OpenTelemetry instrumentation logs latency + costs
- [ ] All endpoints tested; no TypeScript errors

### Section D: RAG Validation ✅
- [ ] Chunking: all chunks 768 ± 256 tokens; ≥95% in range
- [ ] Re-ranking: MMR reduces 8→4 with <5% relevance drop; >10% diversity gain
- [ ] Refusal: ≥90% accuracy on 50-query test set
- [ ] Groundedness: 0 hallucinations; ≥90% citation coverage

### Section E: User Testing & i18n ✅
- [ ] 10 beta testers complete sessions (5 en, 5 ur)
- [ ] Feedback: avg rating ≥4/5; zero hallucinations reported
- [ ] Urdu RTL rendering validated across browsers
- [ ] Production deployment live; chat latency <2.5s p95
- [ ] QUICKSTART + LAUNCH documentation published

### Section F: Vector Search ✅
- [ ] Qdrant collections (en/ur) created with correct schema
- [ ] ~200–300 chunks indexed per language
- [ ] Search latency <200ms p95
- [ ] Vector quality ≥0.9; all chapters covered
- [ ] Indexing + rollback procedures documented

---

## Notes & Risk Mitigations

### Risks

1. **OpenAI API Quota Exceeded** (ADR-004)
   - Mitigation: Monitor weekly spend; set $50/month budget alert
   - Fallback: Reduce context window (2000 → 1000 tokens)

2. **Qdrant Free Tier Performance Degradation**
   - Mitigation: Keep vector count <200/language; monitor latency
   - Fallback: Migrate to Qdrant paid tier if latency breaches 200ms threshold

3. **Urdu Translation Quality Issues** (E-UV-003)
   - Mitigation: Use professional translator; test with native speakers
   - Fallback: Defer Urdu launch to Module 2; focus on English MVP

4. **User Testing Low Scores** (E-UV-002)
   - Mitigation: Iterate on chapter clarity; gather specific feedback
   - Fallback: Extend user testing to 20 testers; identify pain points

### Assumptions

- All developers have Python 3.11+ + Node 18+ installed
- GitHub token available for Actions workflows
- Neon, Qdrant, OpenAI API credentials configured in `.env`
- Internet connectivity stable (for API calls)

---

## Execution Checklist

- [ ] **Phase M1**: Sections A + B complete (scaffolding + content)
- [ ] **Phase M2**: Section F complete (vector indexing ready)
- [ ] **Phase M3**: Sections C + D complete (API + validation)
- [ ] **Phase M4**: Section E complete (user testing + launch)

---

## Next Steps (Post-Launch)

1. **Gather User Feedback**: Monitor analytics, feedback form, support channels
2. **Plan Module 2**: Scale architecture; add new content modules
3. **Performance Optimization**: Profile latency; optimize chunking or re-ranking
4. **Expand Languages**: Add Hindi (hi) translation + collections
5. **Automation**: Improve CI/CD; implement continuous validation

---
