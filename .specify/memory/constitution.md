<!--
  Sync Impact Report (2026-01-03)
  ================================
  Version bump: 0.0.1 → 1.0.0 (MAJOR: Initial constitution for Physical AI project)

  Modified principles:
  - Added: I. Content Grounding (RAG/textbook alignment)
  - Added: II. Technical Accuracy
  - Added: III. Pedagogical Progression
  - Added: IV. Simulation-First (safety/clarity)
  - Added: V. Cost-Conscious Architecture
  - Added: VI. Modular RAG Pipeline

  New sections:
  - Pedagogical Requirements
  - Engineering Standards
  - Safety & Guardrails

  Templates requiring updates:
  - ✅ plan-template.md: No changes needed (Constitution Check section applies)
  - ✅ spec-template.md: No changes needed (user story format applies universally)
  - ✅ tasks-template.md: No changes needed (phase structure applies universally)

  Follow-ups:
  - None deferred; all placeholders resolved
-->

# Physical AI & Humanoid Robotics Constitution

## Core Principles

### I. Content Grounding (Textbook as Source of Truth)

All course content must be:
- Technically accurate and internally consistent with the textbook
- Indexed and retrievable for RAG chatbot responses
- Explicitly sourced when referenced in course materials

The textbook is the authoritative source. RAG responses MUST refuse to answer questions not covered by indexed content. Do not hallucinate or extrapolate beyond the textbook scope.

**Rationale**: Learners must trust that textbook + chatbot form a coherent knowledge base. Contradictions destroy confidence.

### II. Technical Accuracy (Correctness First)

Every code example, system diagram, and technical claim must be:
- Executable (code tested in appropriate environment)
- Aligned with the latest stable versions of ROS 2, Gazebo, NVIDIA Isaac, and VLA frameworks
- Verified against real-world deployment patterns (not aspirational)
- Clearly marked with version numbers and deprecation warnings if relevant

Incorrect information is worse than missing information; always prefer "we don't cover this" to guessing.

**Rationale**: Robotics is safety-critical. Learners apply this knowledge to physical systems. Technical debt in documentation leads to runtime failures.

### III. Pedagogical Progression (Concept → System → Implementation)

Content flow MUST follow:

1. **Concept**: Why does this matter? (intuition, mental model)
2. **System**: How do the pieces fit? (architecture, data flow, contracts)
3. **Implementation**: How do I build this? (code, commands, workflows)

Within each module, lessons build sequentially; later chapters assume mastery of earlier material. Glossary entries and prerequisites must be explicit.

**Rationale**: AI-literate but robotics-beginner learners need scaffolding. Skipping levels causes confusion and burnout.

### IV. Simulation-First with Clear Boundaries

- **In simulation**: All demos, experiments, and learning activities happen in Gazebo or NVIDIA Isaac
- **In the real world**: Only validated, safety-hardened code and explicit transfer learning with domain randomization
- **Distinction MUST be marked**: Every chapter/section clearly states "This runs in simulation" or "This requires real hardware + safety review"

Do NOT overstate autonomy or real-world readiness. Learners must know when they're 80% of the way there vs. production-ready.

**Rationale**: Sim-to-real transfer is non-trivial; clarity prevents accidents and false confidence.

### V. Cost-Conscious Architecture

RAG system, storage, and compute MUST be:
- Deployable on free/low-cost tiers (OpenAI free tier for agents, Qdrant Cloud Free Tier, Neon Serverless Postgres free tier)
- Scalable to paying tiers without architectural refactor
- Bandwidth-optimized (chunking, metadata tagging for efficient retrieval)
- Monitored for cost drift and evaluated quarterly

The stack choice reflects pedagogical goals: lightweight, open-source-friendly, cloud-native.

**Rationale**: Removes barriers to adoption; fits academic and independent learner budgets.

### VI. Modular RAG Pipeline (Clear Separation of Concerns)

RAG system components MUST be:
- **Content layer**: Indexed textbook + metadata
- **Retrieval layer**: Qdrant + FastAPI + query expansion
- **Agent layer**: OpenAI Agents + ChatKit orchestration
- **Storage layer**: Neon Postgres for vector metadata, conversation state

Changes to one layer (e.g., re-chunking strategy) MUST NOT require rewrites of others. API contracts between layers are versioned.

**Rationale**: Enables independent optimization (e.g., better chunking, new embedding models) and debugging.

## Pedagogical Requirements

### Scope

**In Scope**:
- ROS 2 fundamentals (nodes, topics, services, actions)
- Gazebo simulation and physics
- NVIDIA Isaac Sim for visual simulation
- Humanoid robot kinematics, dynamics, and control loops
- Embodied AI concepts (vision-language models, end-to-end learning, offline RL)
- Sim-to-real transfer (domain randomization, fine-tuning)
- Deployment workflows (Docker, cloud robotics platforms)

**Out of Scope**:
- Advanced reinforcement learning theory (RL fundamentals only)
- Custom hardware design or fabrication
- Manipulation of arbitrary objects (focus on structured environments)
- Multi-robot swarm coordination
- Regulatory/legal frameworks for autonomous systems

### Learner Assumptions

- Proficient in Python 3.9+
- Familiar with deep learning basics (backprop, gradients, CNNs)
- Basic Linux command line
- No prior ROS or robotics experience assumed

### Module Structure

Each module contains:

1. **Overview**: 1–2 sentence goal + prerequisites
2. **Concepts**: Diagrams, equations, intuitions
3. **System Design**: APIs, data contracts, message formats
4. **Hands-On**: Minimal reproducible examples in Gazebo
5. **Evaluation**: Self-check quiz + one integration task
6. **Further Reading**: Links (textbook, external resources, safety considerations)

## Engineering Standards

### Code Quality

- **Python 3.9+**: Type hints MUST be present (checked with mypy)
- **Testing**: Unit tests (pytest) for all non-trivial functions; integration tests for ROS workflows
- **Linting**: Ruff + Black for style; ruff check for correctness
- **Reproducibility**: All examples include Docker files or conda environments; pin versions
- **Documentation**: Docstrings for all public functions (Google style); README for each module

### RAG & Retrieval Evaluation

- **Chunk size**: 512–1024 tokens; metadata includes module, chapter, concept tags
- **Embedding model**: OpenAI text-embedding-3-small (or equivalently sized open-source alternative)
- **Retrieval evaluation**: 90%+ of user queries answered with top-5 chunks; explicit refusals when off-topic
- **Latency target**: <500ms p95 for query + retrieval + agent response (cold start acceptable)

### Content Authoring

- All code MUST execute without modification in specified environment (Gazebo + ROS 2 Humble or newer, Python 3.9+)
- All diagrams and equations use consistent notation (define glossary in Chapter 1)
- All external links tested quarterly; broken links escalated within 1 sprint
- Version numbers in content reflect package versions tested (e.g., "ROS 2 Humble, Gazebo 11.10")

## Safety & Guardrails

### Simulation vs. Reality

- **Section headers** MUST include `[SIM]` or `[REAL]` tags
- **Code examples** marked with comments: `# SIM: This runs in Gazebo` vs. `# REAL: Hardware required`
- **Warnings**: Any cross-over (sim code that might be misapplied to hardware) flagged with `⚠️ SAFETY: [warning]`

### Overreach Prevention

- Chatbot responses include: "This is covered in [Chapter X]" + explicit refusal if outside scope
- Chatbot NEVER generates novel robotics code (only retrieves and explains textbook examples)
- Chatbot NEVER claims to understand real-world safety considerations not in the textbook

### Learner Safety Signals

- **"Ready for hardware?"** questions explicitly answered: "No—[prerequisites not met]" or "Yes, with these safety steps: [...]"
- **Sim-to-real transfer** always includes: domain randomization strategy + offline RL reference + simulator fidelity notes

## Development Workflow

### Content Creation

1. **Spec**: Author writes learning objectives, assumptions, scope
2. **Plan**: Decide on simulations, examples, tooling; identify prerequisites
3. **Tasks**: Outline chapter structure, code examples, evaluation rubric
4. **Implementation**: Write prose, code, diagrams, tests
5. **Review**: Technical accuracy check (domain expert + peer review)
6. **Index**: Add to Qdrant + ChatKit knowledge base

### RAG Iteration

- **Monthly**: Evaluate chatbot response accuracy; capture failure modes
- **Quarterly**: Re-chunk if necessary; update metadata tags; audit for hallucinations
- **Annually**: Major content refresh; re-evaluate embedding models and retrieval strategy

## Governance

### Amendment Procedure

Constitution amendments MUST be:
- Proposed with rationale and impact assessment
- Approved by project lead + at least one domain expert (roboticist or ML engineer)
- Recorded in a commit to `.specify/memory/constitution.md` with reason in commit message
- Reflected in affected spec/plan/task templates within same commit or following sprint

### Compliance Review

- All PRs cite which principle(s) they implement or rely on
- "Constitution Check" gates in `/sp.plan` MUST pass before Phase 0 research
- Architectural decisions impacting content grounding, safety, or pedagogy are logged as ADRs

### PHR Routing & Approval

- All content authoring recorded as PHRs in `history/prompts/general/` or feature-specific directories
- Significant pedagogical or safety decisions flagged for ADR review (run `/sp.adr`)

---

**Version**: 1.0.0 | **Ratified**: 2026-01-03 | **Last Amended**: 2026-01-03
