# Feature Specification: Module 1 – ROS 2 Fundamentals

**Feature Branch**: `001-ros2-fundamentals`
**Created**: 2026-01-03
**Status**: Draft
**Module**: Physical AI & Humanoid Robotics / Module 1
**Input**: Teach ROS 2 as the robotic nervous system connecting AI agents, sensors, and actuators

## Overview

Module 1 teaches ROS 2 fundamentals to AI-literate, robotics-beginner learners. By the end, learners can explain ROS 2 architecture, build Python nodes, use topics/services/actions, and model robots with URDF. All content is simulation-first (Gazebo/Isaac Sim), executable code examples, and grounded in the textbook for RAG indexing.

**Target Audience**: Python-proficient, AI-literate learners with no prior robotics experience

**Environment**: Ubuntu 22.04, ROS 2 Humble, Python 3.11+, Gazebo 11.10+
**Deployment**: GitHub Pages (static, free, auto-deploy from main branch)
**RAG Platform**: Qdrant Cloud (Free Tier) + Neon Serverless Postgres + OpenAI Agents
**CI/CD**: GitHub Actions (free tier) for code validation and documentation builds

## Learning Journeys & Validation *(mandatory)*

Each learning journey represents one chapter or section that can be authored, tested, and indexed independently.

### Journey 1 - Physical AI Concepts & ROS 2 Positioning (Priority: P1)

**Scope**: Chapter 1 conceptual content

Learner understands Physical AI as embodied intelligence and ROS 2's role as the nervous system. No code; pure concepts.

**Why P1**: Foundation for all subsequent chapters. Without this mental model, ROS 2 appears arbitrary.

**Independent Validation**: Learner can explain the nervous system analogy (brain = AI agent, nerves = ROS 2, reflexes = topic messages) without implementation details.

**Acceptance Criteria**:

1. **Given** learner reads Chapter 1, **When** asked "What is Physical AI?", **Then** learner can distinguish physical AI (embodied) from digital-only AI with examples
2. **Given** nervous system analogy explained, **When** learner maps brain→agent, nerves→ROS 2, **Then** mapping is accurate and consistent
3. **Given** ROS 2 introduction at conceptual level, **When** learner is asked "What problem does ROS 2 solve?", **Then** learner answers correctly (connects distributed real-time systems to robotics)

---

### Journey 2 - ROS 2 Architecture Deep Dive (Priority: P1)

**Scope**: Chapter 2 architecture and core concepts

Learner understands nodes, executors, DDS, domains, and when to use topics vs. services vs. actions. Clear definitions and comparisons.

**Why P1**: Required knowledge for hands-on node building (Journey 3). No implementation possible without this.

**Independent Validation**: Learner can describe ROS 2 architecture diagram (nodes, executors, DDS) and select the correct communication pattern (topic/service/action) for 3 different robot control scenarios.

**Acceptance Criteria**:

1. **Given** nodes and executors explained, **When** learner describes node lifecycle, **Then** description includes creation, spinning, and shutdown
2. **Given** pub/sub model introduced, **When** learner explains topic communication, **Then** explanation includes asynchronous, many-to-many, fire-and-forget semantics
3. **Given** topics vs. services vs. actions comparison, **When** learner is given 3 scenarios (sensor streaming, arm motor control request-reply, long-running navigation), **Then** learner selects correct pattern for each

---

### Journey 3 - Building ROS 2 Nodes in Python (Priority: P1)

**Scope**: Chapter 3 hands-on with rclpy

Learner creates and runs a working ROS 2 node: subscriber, publisher, simple parameter usage, logging. All code is minimal, executable, and documented.

**Why P1**: Prerequisite for Journey 4 (URDF integration). Learner must verify ROS 2 installation and workflow before data modeling.

**Independent Validation**: Learner can run provided code examples in a ROS 2 environment (Docker or local Humble installation) and successfully publish/subscribe to topics. No modifications needed for first run.

**Acceptance Criteria**:

1. **Given** workspace setup instructions, **When** learner follows steps, **Then** `ros2 node list` shows the created node running
2. **Given** minimal publisher example (copy-paste from textbook), **When** learner runs it, **Then** node publishes messages to a topic (verified by `ros2 topic echo`)
3. **Given** minimal subscriber example, **When** learner runs it alongside publisher, **Then** subscriber receives and logs messages
4. **Given** parameter documentation, **When** learner queries or sets a parameter, **Then** behavior changes correctly

---

### Journey 4 - Humanoid Robot Modeling with URDF (Priority: P2)

**Scope**: Chapter 4 robot structure definition

Learner understands URDF as a robot description format, models a simplified humanoid (torso, head, arms), and loads it in Gazebo. [SIM] tag present; URDF is pure data structure, no physics simulation yet.

**Why P2**: Follows node building. Enables future control and physics chapters. Not blocking because Journeys 1–3 deliver value independently.

**Independent Validation**: Learner can parse provided URDF, identify links/joints, explain coordinate frames, and visualize the robot in rviz or Gazebo.

**Acceptance Criteria**:

1. **Given** URDF structure explained with examples, **When** learner reads a provided humanoid URDF, **Then** learner correctly identifies 3+ links and 2+ joints
2. **Given** URDF file for simplified humanoid, **When** learner loads it in Gazebo, **Then** robot appears with correct structure (torso, head, arms)
3. **Given** coordinate frame discussion, **When** learner is asked "What is the base_link?", **Then** answer correctly identifies it as the root frame for the robot

---

### Edge Cases & Contingencies

- Learner's ROS 2 environment fails to install (Journey 3): Provide Docker container or cloud IDE as fallback
- URDF visualization broken in local Gazebo (Journey 4): Fallback to rviz or embedded SVG descriptions in textbook
- Learner unfamiliar with Linux CLI: Assume knowledge per constitution; provide reference links in prerequisites

## Requirements *(mandatory)*

### Content Requirements (per Module Structure)

- **CR-001**: Chapter 1 MUST define Physical AI, embodied intelligence, and ROS 2 positioning with no code
- **CR-002**: Chapter 2 MUST include definitions of nodes, executors, DDS, domains, and decision table (topics vs. services vs. actions)
- **CR-003**: Chapter 3 MUST provide 3+ minimal, copy-paste-runnable Python code examples (publisher, subscriber, parameter usage) with no external dependencies beyond rclpy
- **CR-004**: Chapter 4 MUST include a complete but simplified URDF example (humanoid with torso, head, arms) that loads without errors in Gazebo Humble

### Technical Requirements

- **TR-001**: All code examples MUST execute on Ubuntu 22.04 + ROS 2 Humble + Python 3.11+ without modification
- **TR-002**: All code MUST include type hints (PEP 604 union syntax) and docstrings (Google style)
- **TR-003**: All external diagrams MUST be described in text (for RAG chunking); ASCII art or SVG descriptions acceptable
- **TR-004**: All learning materials MUST be tagged with [SIM] or [REAL] indicators per constitution
- **TR-005**: Chapter 3 code examples MUST use only `sensor_msgs/JointState`, `std_msgs` types with QoS policy: Reliable, History=KeepLast(10)
- **TR-006**: Each code example MUST be validated by: `ros2 run` + `ros2 topic list` + log grep for ≥5 messages received; 100% pass rate for unmodified code

### RAG & Indexing Requirements

- **RR-001**: Content MUST be chunked at chapter level (512–1024 tokens per chunk) with metadata tags: module, chapter, concept
- **RR-002**: Each chapter MUST be retrievable and coherent in isolation (no implicit cross-chapter dependencies)
- **RR-003**: Code examples MUST be separately indexed with concept tags for targeted retrieval
- **RR-004**: All RAG citations MUST follow format: `[Chapter X, Section Y.Z, lines NN–MM]` for grounding traceability (per Constitution I: Content Grounding)
- **RR-005**: Chatbot responses citing code examples MUST include exact line range and file reference; explicit refusal if content not indexed

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 90% of learners successfully complete Chapter 1 (Physical AI overview) and explain the nervous system analogy in their own words
- **SC-002**: 85% of learners correctly select the right communication pattern (topic/service/action) for 3 given robot control scenarios after Chapter 2
- **SC-003**: 80% of learners successfully run provided ROS 2 Python examples without errors on first attempt (Chapter 3); validated by `ros2 run` + `ros2 topic list` + log grep for ≥5 messages
- **SC-004**: 75% of learners load and visualize the provided humanoid URDF in Gazebo without modification (Chapter 4); validated by `ros2 launch` + rviz shows robot structure
- **SC-005**: 100% of code examples are executable; 0 syntax errors when run in documented environment (Ubuntu 22.04 + ROS 2 Humble + Python 3.11+)
- **SC-006**: RAG chatbot retrieves correct Chapter 2 content for 90% of "What is a ROS 2 topic?" queries (within top 5 results); all responses include citation `[Chapter X, Section Y.Z, lines NN–MM]`
- **SC-007**: Textbook and chatbot definitions align exactly (ROS 2 architecture, URDF structure); 0 contradictions detected in spot checks
- **SC-008**: All code examples load and execute in <2s on standard GitHub Actions CI (Ubuntu 22.04, ROS 2 Humble); no timeouts or resource exhaustion

### Lab Validation Commands

**Chapter 3 (ROS 2 Nodes) Validation**:
```bash
# Setup
source /opt/ros/humble/setup.bash
cd ~/ros2_ws
colcon build

# Publisher example validation
ros2 run minimal_pub_sub talker &
sleep 2
ros2 topic list | grep -q '/topic' && echo "PASS: Topic created" || echo "FAIL: Topic not found"
ros2 topic echo /topic --max-count 5 | grep -c "data:" && echo "PASS: Data published"
kill %1

# Subscriber + Publisher validation
ros2 run minimal_pub_sub talker &
sleep 1
ros2 run minimal_pub_sub listener > listener.log 2>&1 &
sleep 3
grep -c "I heard" listener.log | awk '{if ($1 >= 5) print "PASS: Received 5+ messages"; else print "FAIL: Insufficient messages"}'
kill %1 %2
```

**Chapter 4 (URDF) Validation**:
```bash
# URDF load and visualization
ros2 launch urdf_tutorial display.launch.py model:=simplified_humanoid.urdf
# Manual: Verify robot appears in rviz with torso, head, arms visible; all links named correctly
```

## Content Structure & Assumptions

### Module Scope

**In Scope**:
- ROS 2 concepts (nodes, topics, services, actions, executors, DDS domains)
- rclpy Python API for building nodes
- Pub/Sub messaging and simple parameter usage
- URDF robot modeling for kinematic structure
- Simulation-first execution (Gazebo, rviz)

**Out of Scope**:
- ROS 2 advanced features (composition, lifecycle, security)
- Real-time tuning or DDS configuration
- Physics simulation (covered in later modules)
- Custom message definitions (use built-in types only)
- Deployment to physical robots

### Learner Prerequisites (per Constitution)

- Python 3.11+ proficiency (required for type hint syntax and modern stdlib)
- Deep learning basics (backprop, gradients, CNNs)
- Linux command line comfort
- No prior ROS or robotics experience
- Git and package management (pip, apt) familiarity

### Technical Assumptions

- ROS 2 Humble stable release available and installed
- Gazebo 11.10+ for simulation visualization
- rviz2 for URDF visualization
- Docker or local Linux environment (Windows WSL2 acceptable with ROS 2 support)

## Deliverables Summary

| Chapter | Content Type | Deliverable | Success Metric |
|---------|--------------|-------------|-----------------|
| 1 | Concepts | Nervous system analogy + architecture diagram description + terminology list | Learners can explain analogy; 0 ambiguous terms |
| 2 | Definitions | ROS 2 architecture explanation + pub/sub model + decision table (topics vs services vs actions) + message flow diagram description | Learners select correct pattern 85%+ of time |
| 3 | Code + Concepts | ROS 2 workspace setup guide + 3+ minimal rclpy examples (pub, sub, params, logging) + common errors guide | 80%+ learners run examples without errors |
| 4 | Code + Data | URDF structure explanation + simplified humanoid URDF + loading/visualization instructions | 75%+ learners visualize URDF successfully |

---

## Clarifications

### Session 2026-01-03 (Post-Spec)

- **Q1**: Python version → **A**: Python 3.11+ required (modern type hints, ROS 2 Humble CI baseline alignment)
- **Q2**: Message types & QoS → **A**: `sensor_msgs/JointState` + `std_msgs` types; QoS=Reliable, History=KeepLast(10)
- **Q3**: RAG citation format → **A**: `[Chapter X, Section Y.Z, lines NN–MM]` for grounding traceability
- **Q4**: Lab validation commands → **A**: `ros2 run` + `ros2 topic list` + log grep for ≥5 messages; 100% pass for unmodified code
- **Q5**: Deployment target → **A**: GitHub Pages (free, static, auto-deploy from main branch)

**Integrated sections**: Environment (Python 3.11+, Gazebo 11.10+, deployment, RAG platform, CI/CD); Technical Requirements (TR-001 updated to 3.11+, TR-005/TR-006 added for message types/validation); RAG Requirements (RR-004/RR-005 added for citation format); Success Criteria (SC-003/SC-004/SC-006/SC-008 updated with validation commands); Learner Prerequisites (Python 3.11+ explicit); Lab Validation Commands section added.

---

## Validation Checklist (Pre-Planning)

- [x] All 4 chapters can be authored independently
- [x] Each chapter's learning outcomes are measurable and testable
- [x] Code examples are minimal and executable (no external dependencies)
- [x] URDF example is complete and Gazebo-compatible
- [x] Constitution principles are satisfied (grounding, accuracy, pedagogy, simulation-first, cost-awareness, RAG modularity)
- [x] No [NEEDS CLARIFICATION] markers remain (all 5 clarifications resolved)

---

## Spec Quality Summary

| Category | Status | Notes |
|----------|--------|-------|
| Functional Scope & Behavior | ✅ Clear | 4 independent chapters with explicit learning outcomes |
| Domain & Data Model | ✅ Clear | Message types, QoS policies, URDF structure pinned |
| Interaction & UX Flow | ✅ Clear | Lab validation commands explicit; pass/fail metrics defined |
| Non-Functional Quality Attributes | ✅ Clear | Latency <2s, 90% RAG accuracy, 0% code errors, Python 3.11+ |
| Integration & External Dependencies | ✅ Clear | Qdrant + Neon + GitHub Actions + GitHub Pages specified |
| Edge Cases & Failure Handling | ✅ Clear | Docker/cloud IDE fallback, rviz fallback for URDF |
| Constraints & Tradeoffs | ✅ Clear | Cost-conscious (free tiers), pedagogical progression, simulation-first |
| Terminology & Consistency | ✅ Clear | Constitution terms used consistently (Content Grounding, Technical Accuracy, etc.) |
| Completion Signals | ✅ Clear | 8 success criteria, 6 lab validation commands, citation format |
| Misc / Placeholders | ✅ Clear | 0 unresolved placeholders or TODO markers |

**Overall**: ✅ **SPECIFICATION COMPLETE & CLARIFIED** — Ready for `/sp.plan`
