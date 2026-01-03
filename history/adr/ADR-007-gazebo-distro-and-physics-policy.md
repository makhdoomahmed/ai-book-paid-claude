---
adr_id: 007
adr_title: Gazebo Distro & Physics Parameter Policy
adr_date: 2026-01-03
adr_status: Accepted
adr_context: |
  The Module 2 curriculum requires students to build and validate physics-accurate digital twins using Gazebo. To ensure stability, ROS 2 Humble alignment, and predictable physics across diverse student machines, a clear policy on the Gazebo distribution and its core physics parameters is necessary. This decision mitigates version mismatch risks and provides a consistent simulation environment for labs.
adr_decision: |
  **Gazebo Distribution**: Use **Gazebo Fortress**.
  **Physics Parameters**: Pin the following core physics parameters for `humanoid_lab.world`:
  - `gravity=[0,0,-9.81]` (standard Earth gravity)
  - `max_step_size=0.001` (ensures stable simulation)
  - `real_time_update_rate=1000` (aims for real-time simulation)
  - Friction defaults will be tuned per world/model as necessary.
  **World File**: Utilize `humanoid_lab.world` as the primary simulation environment.
  **Launch File**: Use `spawn_mini_humanoid.launch.py` for spawning the robot and configuring the Gazebo environment.
adr_consequences: |
  **Positive**:
  - **Stable Labs**: Students will experience consistent and predictable simulation behavior, reducing debugging time related to environment variations.
  - **ROS 2 Humble Alignment**: Gazebo Fortress is well-aligned and tested with ROS 2 Humble.
  - **Easier Validation**: Predictable physics and topic rates simplify validation scripting and expected outcomes.
  **Negative**:
  - **Older Features**: Gazebo Garden/Harmonic offer newer features, which will not be accessible.
  - **Installation Complexity**: Ensuring all students install Fortress might require specific instructions.
adr_alternatives: |
  - **Gazebo Garden/Harmonic**: Offers newer features and potentially better performance, but might introduce instability or compatibility challenges with existing ROS 2 Humble setups or require frequent updates.
  - **Containerized Multi-Distro**: Using Docker or similar for Gazebo (e.g., `osrf/ros:humble-desktop-fortress`) could provide isolation but adds complexity for students managing containers.
adr_references: |
  - Constitution Articles: I (Content Grounding), II (Technical Accuracy), IX (Compliance Review)
  - Plan sections: Gazebo / Worlds & Launch
  - Spec sections: Chapter 1: Gazebo Fundamentals — Worlds, Physics, URDF/SDF
adr_implementation_notes: |
  - The module documentation must include clear instructions for installing Gazebo Fortress on Ubuntu 22.04.
  - Baseline `humanoid_lab.world` and `spawn_mini_humanoid.launch.py` files will be provided, demonstrating the pinned parameters.
  - CI checks should verify Gazebo version and physics settings.
adr_review_date: 2026-04-03
---