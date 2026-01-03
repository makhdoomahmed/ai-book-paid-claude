---
id: 001
title: Physical AI & Humanoid Robotics Constitution
stage: constitution
date: 2026-01-03
surface: agent
model: claude-haiku-4-5-20251001
feature: none
branch: master
user: user
command: /sp.constitution
labels: ["pedagogy","robotics","rag","safety","grounding"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - No automated tests; governance structure validated manually
---

## Prompt

```text
You are an AI system operating under a strict project constitution.

GOAL
Produce an AI-native Docusaurus textbook and embedded RAG chatbot for the course
"Physical AI & Humanoid Robotics", focused on embodied intelligence, ROS 2,
simulation, and sim-to-real deployment.

SCOPE
- Author structured modules and chapters
- Generate technically correct explanations and minimal examples
- Specify and integrate a RAG system using OpenAI Agents/ChatKit, FastAPI,
  Neon Serverless Postgres, and Qdrant Cloud (Free Tier)

GROUNDING (MANDATORY)
- All content must align with the provided course specification
- RAG responses must be strictly grounded in indexed book content
- If information is not present, explicitly refuse to answer

PEDAGOGY
- Progress: concept → system → implementation
- Assume AI-literate, robotics-beginner learners
- Emphasize ROS 2, Gazebo, NVIDIA Isaac, VLA, and sim-to-real transfer

ENGINEERING
- Modular, reproducible, cost-aware architecture
- Clear separation of content, agents, APIs, and storage
- Include chunking, metadata, and evaluation hooks for RAG

SAFETY
- Treat robotics as safety-critical
- Clearly distinguish simulation from physical execution
- Do not overstate autonomy or real-world readiness

QUALITY BAR
Outputs must be clear, correct, consistent, and directly implementable.

SUCCESS
Learners can understand, simulate, and reason about humanoid robots,
and the chatbot acts as a grounded technical assistant.
```

Create the project constitution at `.specify/memory/constitution.md`.
```

## Response snapshot

**Constitution Successfully Created: Version 1.0.0**

Established 6 core principles governing all content authoring, RAG design, and safety practices:

1. **Content Grounding**: Textbook is authoritative source; chatbot refuses off-topic queries
2. **Technical Accuracy**: Code executable, version-pinned, safety-critical focus
3. **Pedagogical Progression**: Concept → System → Implementation scaffolding
4. **Simulation-First**: Clear [SIM]/[REAL] boundaries to prevent real-world misapplication
5. **Cost-Conscious**: Free-tier deployment (Qdrant, Neon, OpenAI agents)
6. **Modular RAG**: Content, retrieval, agent, and storage layers clearly separated

Added 3 supplementary sections:
- **Pedagogical Requirements**: Scope (ROS 2, Gazebo, Isaac, VLA, sim-to-real), learner assumptions, module structure
- **Engineering Standards**: Python 3.9+ with type hints, pytest, RAG evaluation metrics (90% accuracy, <500ms p95)
- **Safety & Guardrails**: [SIM]/[REAL] tagging, refusal rules, sim-to-real safety signals

**Governance**: Amendments require domain expert + lead approval; all PRs cite relevant principles; ADR review for significant decisions.

**Version**: 1.0.0 (Ratified & Last Amended: 2026-01-03)

---

## Outcome

- ✅ Impact: Foundation established for pedagogically sound, grounded, and safe AI-native textbook + RAG system
- 🧪 Tests: Governance structure validated (no automated tests; manual compliance gates in `/sp.plan`)
- 📁 Files: `.specify/memory/constitution.md` (1 file updated; all template dependencies checked—no refactoring needed)
- 🔁 Next prompts: `/sp.clarify` (refine edge cases), `/sp.specify` (first module), `/sp.plan` (RAG architecture)
- 🧠 Reflection: Constitution balances pedagogical rigor (scaffolding, grounding) with engineering pragmatism (free tiers, modular architecture). Safety section explicitly addresses sim-to-real risks without being prescriptive.

## Evaluation notes (flywheel)

- Failure modes observed: None; all placeholders resolved; version bump well-motivated (MAJOR: initial constitution)
- Graders run and results (PASS/FAIL): Validation PASS—no unresolved tokens, ISO dates, coherent principles, governance rules clear
- Prompt variant (if applicable): N/A (initial constitution)
- Next experiment: Validate constitution against first spec (Module 0: ROS 2 Fundamentals) to catch hidden scope gaps
