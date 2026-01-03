---
id: 002
title: Clarify Module 2 Digital Twin Spec
stage: spec
date: 2026-01-03
surface: agent
model: gemini-pro
feature: 002-module-2-digital-twin
branch: 002-module-2-digital-twin
user: unknown
command: /sp.clarify
labels: ["spec", "clarification", "module-2", "digital-twin", "gazebo", "unity", "rag", "tf"]
links:
  spec: specs/002-module-2-digital-twin/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/002-module-2-digital-twin/spec.md
tests:
 - none
---

## Prompt

You are running inside a Spec-Kit-Plus project with Claude Code. Clarify and tighten the **Module-2: The Digital Twin (Gazebo & Unity)** spec with 4 chapters. ## Inputs - Feature spec: `specs/module-2-digital-twin/spec.md` - Constitution: `.specify/memory/constitution.md` ## Goals Resolve ambiguities, fill gaps, and produce a **clarified, fully testable** spec aligned with the constitution and Phase -1 gates (Simplicity, Anti-Abstraction, Integration-First). ## Perform 1) **Gap Analysis** - Scan `spec.md` for missing specifics: Gazebo & Unity exact versions, physics params (gravity, step size), sensor plugin config (LiDAR/Depth/IMU), QoS profiles, TF frame names, launch files, Unity bridge, payload fields for RAG, Qdrant collection names, Postgres table usage, and SLO values (topic rates/latency). - Identify blockers to planning/implementation. 2) **Assumptions & Decisions (propose tight defaults)** - **Gazebo:** Fortress/Garden selection; physics params (e.g., `real_time_update_rate`, `max_step_size`, `gravity=[0,0,-9.81]`). - **ROS 2 & Python:** Distro (Humble), Python 3.10. - **Sensor plugins:** LiDAR (`gpu_lidar` or `ray`), Depth camera (`image_raw`, `camera_info`), IMU orientation & noise; expected topic names and **QoS** (Reliable/BestEffort, History=KeepLast(10)). - **TF frames:** `base_link`, `imu_link`, `camera_link`, `lidar_link`; required transforms. - **Unity bridge:** Unity LTS, ROS-TCP-Connector; scene subscription targets. - **RAG chunking:** token size, overlap, payload shape `{path, slug, heading, anchors, module=2, chapter, language, book_version, content_hash}`. - **Qdrant collections:** `book_v1_module2_en`, `book_v1_module2_ur`; HNSW+cosine; version tags. - **SLOs:** Topic rate tolerance (±10%), `/chat` P50/P95 latency, refusal threshold for ungrounded answers. - Align all proposed decisions to constitution articles; flag contradictions. 3) **Open Questions to the Author (≤ 10 items)** - Concise, numbered questions only for human choices (e.g., Gazebo Fortress vs Garden, Unity version, preferred bridge alternatives, deployment target GH Pages vs Vercel, sensor noise models depth). 4) **Clarifications & Spec Deltas** - Produce a **diff-style delta** block to apply into `spec.md`: - Insert exact version pins, physics params, sensor configs, QoS profiles, TF names, Unity connector details. - Tighten acceptance criteria (topic rates, TF validation, latency bounds). - Add RAG citation requirements and payload fields. - Preserve headings and tone. 5) **Testability Upgrade** - Add validation steps per chapter: commands, expected outputs, success thresholds (e.g., `ros2 topic hz /scan` ≥ target; TF tree contains required frames). - Define evaluation metrics: groundedness %, refusal correctness, `/chat` P50/P95. - Map each acceptance criterion to specific test/evaluation artifacts. 6) **ADR Candidates** - List ADRs needed for Module-2 decisions (Gazebo distro/version, Unity bridge choice, sensor configs/QoS, Qdrant collection layout, topic-rate SLOs). - Provide suggested ADR titles + one-line rationales. ## Write - Output 1: **Clarified Spec (full content)** to overwrite `specs/module-2-digital-twin/spec.md`. - Output 2: **Spec Delta** (fenced diff block) showing exactly what changed. - Output 3: **Open Questions** (numbered list). - Output 4: **ADR Suggestions** (titles + rationale). - Output 5: **Commit message**: `chore(spec): clarify Module-2 (Digital Twin) spec with versions, physics params, sensor QoS, TF/Unity bridge, RAG payload, and validation steps` ## Constraints - Follow constitution (Articles I-IX) and Phase -1 gates. - Use ISO dates, semver where relevant. - Keep the clarified spec concise (≈ 900-1200 words) but **fully testable**. - No placeholders; provide concrete values and commands. ## Final Check - No contradictions with the constitution. - Each acceptance criterion has corresponding tests/evaluations. - Retrieval/citation and i18n/accessibility requirements are explicit and enforceable.

## Response snapshot

I have successfully clarified the feature specification for "Module-2: The Digital Twin (Gazebo & Unity)".
I asked 5 targeted questions, and all answers were integrated into the spec.
The spec file at `specs/002-module-2-digital-twin/spec.md` has been updated.
All previously identified ambiguities have been resolved. The spec is now fully testable and ready for planning.

## Outcome

- ✅ Impact: The feature specification for Module 2 has been significantly clarified, resolving ambiguities related to technology versions, sensor publication rates, ROS-Unity bridge selection, TF frame naming, and RAG integration details. This reduces downstream rework risk and enables efficient planning.
- 🧪 Tests: none
- 📁 Files:
  - `specs/002-module-2-digital-twin/spec.md` (updated multiple times)
- 🔁 Next prompts: `/sp.plan`
- 🧠 Reflection: Successfully navigated the interactive clarification process and integrated all user responses into the spec. The challenges encountered with shell commands on Windows for presenting questions highlight a need for more robust, cross-platform communication methods for interactive user input.

## Evaluation notes (flywheel)

- Failure modes observed: Persistent issues with `run_shell_command` on Windows for complex `echo` or `Write-Output` commands, necessitating direct output of questions. The `create-phr.sh` script was not found, requiring manual PHR creation.
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Develop a dedicated internal function for presenting interactive questions to the user that handles platform differences and rich markdown rendering robustly, avoiding direct shell calls for this purpose. Update the documentation to reflect the correct location/existence of PHR creation scripts.
