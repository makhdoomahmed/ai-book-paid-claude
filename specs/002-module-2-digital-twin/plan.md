# Implementation Plan: Module-2: The Digital Twin (Gazebo & Unity)

**Branch**: `002-module-2-digital-twin` | **Date**: 2026-01-03 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/002-module-2-digital-twin/spec.md`

## Phase -1 Constitutional Gates

1) **Simplicity Gate**
   - **Decision**: Use **direct, concrete** Gazebo world + launch files and a **single** Unity bridge (ROS-TCP-Connector). No extra abstraction layers beyond module boundaries (docs / api / rag / storage).
   - **Verdict**: **PASS**. The plan adheres to using simple, direct implementations without premature abstraction, aligning with the simplicity principle.

2) **Anti-Abstraction Gate**
   - **Decision**: Defer generic cross-module plugin systems. Implement only what Module-2 requires (Gazebo configs, sensor plugins, Unity scene wiring).
   - **Verdict**: **PASS**. The plan focuses on the immediate needs of Module 2, avoiding the creation of a generalized system, which aligns with the anti-abstraction principle.

3) **Integration-First Testing Gate**
   - **Decision**: Prefer **end-to-end** tests: Gazebo spawn → sensors publish → Unity subscribes → content documented → indexed → `/chat` answers with citations/refusal.
   - **Verdict**: **PASS**. The test plan is designed around integration tests that validate the flow of data through the entire system, from simulation to RAG.

## Architecture & Components

- **Docs (Docusaurus):**
  - Four chapter pages with frontmatter `{module=2, chapter, tags, hardware, language}`.
  - Urdu i18n toggle; Accessibility checklist (WCAG AA).

- **Gazebo / Worlds & Launch:**
  - World: `humanoid_lab.world` (gravity, friction, step size).
  - Launch: `spawn_mini_humanoid.launch.py` loads URDF/SDF; parameters for physics and sensor plugins.
  - TF frames: `base_link`, `imu_link`, `camera_link`, `lidar_link`.

- **Sensor Simulation:**
  - Plugins: LiDAR (gpu/ray), Depth camera, IMU; publish topics: `/scan`, `/camera/depth/image_raw`, `/camera/depth/camera_info`, `/imu`.
  - QoS profiles: Reliable for IMU/depth, BestEffort for LiDAR; History=KeepLast(10).

- **Unity Visualization:**
  - Unity LTS scene with **ROS-TCP-Connector**; subscribe to `/scan` + `/camera/depth`; simple UI indicator; latency display.

- **Indexing Pipeline (Module-2 content):**
  - Chunk H2/H3 (512-1024 tokens) with payload `{path, slug, heading, anchors, module=2, chapter, language, book_version, content_hash}`.
  - Qdrant **collections**: `book_v1_module2_en`, `book_v1_module2_ur` (HNSW, cosine).
  - Version tags: `book_version`, `content_hash`.

- **Agents & API (reuse baseline):**
  - Endpoint: `POST /index/module-2` → index Module-2 pages to Qdrant.
  - Existing `POST /chat` supports **selected-text only** and full modes; returns citations or refusal.
  - `POST /feedback` persists session feedback in Neon.

- **Storage:**
  - **Neon Postgres** uses existing tables (`users`, `sessions`, `messages`, `feedback`, `personalization`, `i18n_prefs`).
  - **Qdrant** payload per above.

- **Observability & Safety:**
  - OpenTelemetry trace IDs across indexing and chat; structured logs.
  - Refusal policy: “cannot answer from book” when evidence < threshold.
  - Rate-limits per session; minimal PII; encryption at rest.

## Work Breakdown (WBS) & Sequencing

1) **WBS-DT-001 Docs & Slugs**
   - Create 4 chapter pages with frontmatter & slugs:
     - `module-2/gazebo-basics`
     - `module-2/sensors-simulation`
     - `module-2/unity-visualization`
     - `module-2/digital-twin-validation`
   - Enable Urdu stubs; add a11y checklist.

2) **WBS-DT-002 Gazebo World & Launch**
   - Author `humanoid_lab.world`; set physics params (gravity, `max_step_size`, `real_time_update_rate`).
   - `spawn_mini_humanoid.launch.py` → spawn URDF/SDF; configure TF frames.

3) **WBS-DT-003 Sensor Plugins & QoS**
   - Configure LiDAR/depth/IMU plugins; verify topics with `ros2 topic list` and `ros2 topic hz`; set QoS per spec.

4) **WBS-DT-004 Unity Scene & Bridge**
   - Import environment; wire **ROS-TCP-Connector**; subscribe to `/scan` & depth; display simple interaction/latency.

5) **WBS-DT-005 Indexing & Qdrant**
   - Implement chunker for Module-2; payload builder; collections for EN/UR; idempotent indexing endpoint `POST /index/module-2`.

6) **WBS-DT-006 RAG & Chat**
   - Verify `/chat` returns citations anchored to Module-2 chunks; enforce refusal threshold; support selected-text mode.

7) **WBS-DT-007 Observability & Evaluation**
   - Add traces/logs; evaluation suite for groundedness/refusal + `/chat` latency P50/P95.

8) **WBS-DT-008 CI Hooks**
   - Extend CI to build docs, index Module-2, run vector search sanity, and RAG evaluation.

## Milestones & Timeboxes

- **M1 (Day 1-2):** WBS-DT-001..002 (docs + Gazebo spawn).
- **M2 (Day 3-4):** WBS-DT-003..004 (sensors + Unity).
- **M3 (Day 5):** WBS-DT-005..006 (indexing + chat verification).
- **M4 (Day 6-7):** WBS-DT-007..008 (eval + CI + validation report).

## Interfaces & Contracts

- **`POST /index/module-2`**
  - Req: `{language: "en"|"ur", book_version}`
  - Resp: `{indexed: count, collection, version}`

- **`POST /chat`** (unchanged)
  - Req: `{session_id, query, mode: "full"|"selected", selected_text?}`
  - Resp: `{answer, citations:[{path,anchor,score}], metrics:{tokens,latency_ms}, refused:boolean}`

- **Gazebo Launch Contract**
  - Inputs: world file path, URDF/SDF model, params (gravity, step_size, update_rate).
  - Outputs: TF frames present; topics publishing at target rates.

## Test Plan

- **Gazebo CI:** spawn humanoid; assert TF frames exist; physics params applied.
- **Sensors CI:** `ros2 topic hz` rates within ±10% target for `/scan`, depth, IMU.
- **Unity CI:** scene subscribes; screenshot/export check (smoke).
- **Index CI:** idempotent indexing; payload schema validated; collection existence check.
- **Chat CI:** grounded answers include ≥1 citation or refusal when ungrounded; selected-text mode restricts retrieval; `/chat` latency SLOs met (P50/P95).
- **i18n CI:** Urdu pages render; payload `language="ur"` for indexed content.

## Risks & Mitigations

- **Version drift (Gazebo/Unity):** pin tested versions; document install steps; add CI checks.
- **Sensor latency & frame mismatch:** tune QoS, throttle, validate TF tree; add profiling in validation chapter.
- **Retrieval quality:** re-rank results; ensure anchors present; adjust chunk size with content-hash for reindexing.
- **Free Tier performance variance:** rate-limit; cap context tokens; cache embeddings where acceptable.

## ADRs (create if needed)

- ADR-007: Gazebo distro/version + physics parameter policy.
- ADR-008: Unity LTS + ROS-TCP-Connector choice & scene subscription standards.
- ADR-009: Module-2 Qdrant collections & payload schema specifics.
- ADR-010: Topic rate SLOs and validation scripts.