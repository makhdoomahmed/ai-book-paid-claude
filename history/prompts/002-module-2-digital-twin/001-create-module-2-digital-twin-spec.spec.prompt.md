---
id: 001
title: Create Module 2 Digital Twin Spec
stage: spec
date: 2026-01-03
surface: agent
model: gemini-pro
feature: 002-module-2-digital-twin
branch: 002-module-2-digital-twin
user: unknown
command: /sp.specify
labels: ["spec", "module-2", "digital-twin", "gazebo", "unity"]
links:
  spec: specs/002-module-2-digital-twin/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/002-module-2-digital-twin/spec.md
 - specs/002-module-2-digital-twin/checklists/requirements.md
tests:
 - none
---

## Prompt

You are running inside a Spec-Kit-Plus project with Claude Code. Create the executable **feature specification** for **Module-2: The Digital Twin (Gazebo & Unity)** with 4 chapters. ## Feature **Module-2: The Digital Twin (Gazebo & Unity)** ## Source Context Use the attached “Hackathon I: Physical AI & Humanoid Robotics Textbook” document as the authoritative scope, learning outcomes, weekly breakdown, and hardware constraints for Module-2 (Gazebo physics, environment building, LiDAR/Depth/IMU sensor simulation, Unity visualization & human-robot interaction). ## Write - File: `specs/module-2-digital-twin/spec.md` - Structure: Use Spec-Kit-Plus spec template sections and headings. - Keep concise but complete; provide **testable** details aligned to the ratified constitution. ## Required Sections (fill with concrete, testable details) 1. **Summary** - What Module-2 teaches: physics-accurate digital twins with Gazebo & Unity. - How it bridges Module-1 (ROS 2) to Module-3 (Isaac) and Module-4 (VLA). 2. **Objectives & Outcomes** - Students can: configure Gazebo worlds, use URDF/SDF, simulate sensors (LiDAR, Depth, IMU), visualize in Unity with ROS 2 topics, and validate the twin against acceptance tests. 3. **Audience & Prerequisites** - Assumes Module-1 completion (ROS 2 basics, rclpy). - Ubuntu 22.04, Python 3.10+, ROS 2 Humble/Iron installed; Gazebo (Fortress/Garden) and Unity LTS. 4. **Scope / Non-Goals** - In-scope: Gazebo physics setup, sensor plugins/noise models, TF frames, Unity visualization and simple user interaction. - Out-of-scope: advanced Nav2, Isaac ROS acceleration, full dataset generation pipelines (introduced later). 5. **Chapter Outline (4 Chapters)** - **Ch1: Gazebo Fundamentals — Worlds, Physics, URDF/SDF** - Outcomes: world creation, physics engine params, spawn humanoid from URDF/SDF. - Content bullets: gravity/friction; joints; collision/visual; launch integration. - Lab: Build `humanoid_lab.world` and spawn “mini-humanoid” with a launch file. - Docusaurus slug: `module-2/gazebo-basics`. - **Ch2: Sensor Simulation — LiDAR, Depth, IMU** - Outcomes: configure plugins; publish topics; tune QoS & noise. - Content: `gpu_lidar`/`ray` configs; depth camera; IMU orientation & drift; recording bag files. - Lab: Spawn sensors, verify topics in `ros2 topic list`, record 30s of data. - Slug: `module-2/sensors-simulation`. - **Ch3: Unity Visualization & Interaction** - Outcomes: import robot/environment; connect ROS 2; visualize streams; simple UI. - Content: Unity LTS, ROS-TCP-Connector (or equivalent bridge); camera & LiDAR overlays; basic user input. - Lab: Build a Unity scene that subscribes to `/scan` and `/camera/depth`. - Slug: `module-2/unity-visualization`. - **Ch4: Digital Twin Validation & Sync** - Outcomes: align TF frames; validate twin metrics (topic rates, latency); round-trip tweaks. - Content: TF tree checks; time sync; performance profiling; recording + playback. - Lab: Create validation script to assert frame transforms and topic rates meet thresholds. - Slug: `module-2/digital-twin-validation`. 6. **Content Requirements for Docusaurus** - Per chapter: headings (H2/H3), code blocks, diagrams, and frontmatter with `module`, `tags`, `hardware`, `language`. - i18n: Urdu translation toggle at chapter start; store translation metadata and language payload for indexing. 7. **RAG Integration Requirements** - Chunking: 512-1024-token chunks per H2/H3; payload includes `{path, slug, heading, anchors, module=2, chapter, language}`. - Retrieval policy: cite chunk-level sources (path + anchor); support “selected-text only” QA mode; refuse when ungrounded. - Collections: Qdrant Cloud Free Tier, **versioned per book release**; new collections for Module-2 EN/UR. - Postgres: sessions, feedback, personalization (background, language) continue from Module-1. 8. **Acceptance Criteria (testable)** - Gazebo: `humanoid_lab.world` launches; humanoid spawns; physics params applied. - Sensors: topics present (`/scan`, `/camera/depth/image_raw`, `/imu`); rates within ±10% target; bag recorded. - Unity: scene subscribes to Module-2 topics; renders streams; simple interaction works. - Validation: TF frames consistent; latency bounds documented; RAG answers include ≥1 citation or refusal when evidence insufficient. - Docusaurus pages render with i18n (Urdu) and a11y (WCAG AA) checks. 9. **Dependencies** - ROS 2 Humble/Iron, Gazebo Fortress/Garden, Unity LTS, rclpy, ROS-TCP-Connector (or equivalent), Qdrant client, Postgres driver. 10. **Risks & Mitigations** - Gazebo/Unity version mismatch → pin tested versions; provide install notes. - Sensor performance/latency issues → throttle or QoS tuning; profile in validation chapter. - Retrieval quality → re-ranking & citation validation; explicit refusal thresholds. 11. **Evaluation & Telemetry** - Metrics: topic rate correctness, TF consistency, latency P50/P95 for `/chat`, groundedness coverage, refusal correctness. - Weekly PHR entries: what changed, measured metrics, and deltas. 12. **Milestones** - M1: Gazebo world + URDF/SDF spawn. - M2: Sensor simulation & data recording. - M3: Unity scene visualization + interaction. - M4: Validation scripts + RAG indexing + evaluation suite. ## Constraints - Keep `spec.md` ~800-1200 words, no placeholders, ISO dates where relevant. - Align fully with the ratified constitution (Articles I-IX) and Phase -1 gates. - Use Markdown headings; include explicit, **testable** criteria. ## Output Return: 1) The full `specs/module-2-digital-twin/spec.md` content (complete and testable). 2) A brief summary of decisions. 3) Suggested commit message: `feat(spec): add Module-2 (Digital Twin: Gazebo & Unity) spec with 4 chapters, labs, RAG/i18n requirements`

## Response snapshot

I have created the feature specification for "Module-2: The Digital Twin (Gazebo & Unity)".
The specification file is located at `specs/002-module-2-digital-twin/spec.md`.
I have also created a quality checklist at `specs/002-module-2-digital-twin/checklists/requirements.md`.

## Outcome

- ✅ Impact: Created a detailed, testable feature specification for Module 2, enabling the development team to proceed with planning and implementation.
- 🧪 Tests: none
- 📁 Files: 
  - `specs/002-module-2-digital-twin/spec.md`
  - `specs/002-module-2-digital-twin/checklists/requirements.md`
- 🔁 Next prompts: `/sp.plan`
- 🧠 Reflection: The process for creating a PHR needs to be more robust. The initial attempt to use a script failed because the script did not exist, and the documentation was misleading. Falling back to the agent-native flow worked, but highlights a dependency on potentially outdated project-specific tooling.

## Evaluation notes (flywheel)

- Failure modes observed: The `create-phr.sh` script mentioned in the documentation does not exist, causing a failure in the primary workflow. The agent had to fall back to a manual process.
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Update the project documentation to either remove the reference to the non-existent script or provide the correct script and its usage instructions.
