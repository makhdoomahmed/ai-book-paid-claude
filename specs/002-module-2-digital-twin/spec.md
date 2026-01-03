# Feature Specification: Module-2: The Digital Twin (Gazebo & Unity)

**Feature Branch**: `002-module-2-digital-twin`
**Created**: 2026-01-03
**Status**: Draft

## Clarifications

### Session 2026-01-03
- Q: Which specific versions of Gazebo and Unity should be the standard for this module? → A: Gazebo Garden and Unity 2022.3.x LTS
- Q: What are the target publication rates for the simulated sensors: `/scan` (LiDAR), `/camera/depth/image_raw` (Depth Camera), and `/imu`? → A: `/scan`: 10 Hz, `/camera/depth/image_raw`: 15 Hz, `/imu`: 100 Hz
- Q: Which ROS-Unity bridge should be the standard for this module? → A: ROS-TCP-Connector
- Q: What are the standard TF frame names to be used for the humanoid robot model (e.g., `base_link`, `imu_link`, `camera_link`, `lidar_link`)? → A: `base_link`, `odom`, `imu_link`, `camera_link`, `lidar_link`, `gripper_link`, `tool0`
- Q: What is the exact naming convention for Qdrant collections for Module 2? Should `book_version` and `content_hash` be added to the RAG metadata payload? → A: Qdrant Collection Naming: `book_v{MAJOR_VERSION}_module{MODULE_NUMBER}_{LANGUAGE_CODE}`; Metadata Payload: Yes, add `book_version` and `content_hash`.

## 1. Summary

This module teaches students how to build and validate physics-accurate digital twins using Gazebo for simulation and Unity for visualization and interaction. It serves as a bridge between Module 1 (ROS 2 Fundamentals), Module 3 (NVIDIA Isaac Sim), and Module 4 (VLA Capstone). Students will learn to create simulation environments, model robot sensors, and establish a bi-directional data flow between the simulation and a visualization front-end.

## 2. Objectives & Outcomes

Upon completion, students will be able to:
- Configure and launch Gazebo worlds with specified physics parameters.
- Create or import robot models using URDF/SDF, including sensor definitions.
- Simulate common robotic sensors like LiDAR, depth cameras, and IMUs, and publish their data as ROS 2 topics.
- Visualize sensor data and robot models in a Unity environment by subscribing to ROS 2 topics.
- Implement basic human-robot interaction (HRI) within the Unity front-end.
- Write validation scripts to test the integrity and performance of the digital twin.

## 3. Audience & Prerequisites

- **Audience**: Students who have completed Module 1.
- **Prerequisites**:
  - Completion of Module 1: ROS 2 Basics (Nodes, Topics, Services, `rclpy`).
  - Ubuntu 22.04 or later.
  - Python 3.10 or later.
  - ROS 2 Humble or Iron installed.
  - Gazebo Garden.
  - Unity 2022.3.x LTS.

## 4. Scope

### In-Scope
- Gazebo world setup, including lighting, physics (gravity, friction), and basic geometry.
- Spawning robots from URDF/SDF files using ROS 2 launch files.
- Configuration and use of Gazebo sensor plugins for `gpu_lidar`/`ray`, depth cameras, and IMUs.
- Modeling sensor noise and performance characteristics.
- Ensuring correct TF (Transform) frame publication for all simulated components.
- Connecting Unity to a ROS 2 graph using a TCP bridge.
- Visualizing robot models, sensor data streams (e.g., LiDAR point clouds), and TF frames in Unity.
- Simple UI in Unity for basic user interaction.

### Out-of-Scope (Non-Goals)
- Advanced navigation stacks (e.g., Nav2).
- GPU-accelerated simulation with Isaac ROS.
- Complex physics (e.g., fluid dynamics, soft bodies).
- Large-scale synthetic data generation pipelines.
- Photorealistic rendering techniques.

## 5. Chapter Outline

### Chapter 1: Gazebo Fundamentals — Worlds, Physics, URDF/SDF
- **Slug**: `module-2/gazebo-basics`
- **Outcomes**:
  - Create a custom Gazebo world file.
  - Configure physics engine parameters (e.g., gravity, friction).
  - Spawn a humanoid robot from a URDF/SDF file using a ROS 2 launch file.
- **Content**:
  - Introduction to Gazebo worlds (`.world` files).
  - Defining static and dynamic models.
  - Configuring global physics properties (e.g., `gravity=[0,0,-9.81]`, `real_time_update_rate=1000`, `max_step_size=0.001`).
  - URDF vs. SDF: joints, links, collision, visual, and TF frames (e.g., `base_link`, `odom`, `imu_link`).
  - Integrating Gazebo with ROS 2 launch files.
- **Lab**: Build `humanoid_lab.world` and spawn a "mini-humanoid" robot model.

### Chapter 2: Sensor Simulation — LiDAR, Depth, IMU
- **Slug**: `module-2/sensors-simulation`
- **Outcomes**:
  - Configure and attach sensor plugins to a robot model.
  - Publish sensor data to corresponding ROS 2 topics.
  - Tune QoS policies and noise models for simulated sensors.
- **Content**:
  - Gazebo sensor plugins (`libgazebo_ros_ray_sensor`, `libgazebo_ros_depth_camera`, `libgazebo_ros_imu_sensor`).
  - Configuring sensor parameters (e.g., `update_rate=10` for LiDAR, `update_rate=15` for depth, `update_rate=100` for IMU).
  - Understanding and modeling sensor noise and QoS profiles (e.g., `Reliable/BestEffort`, `History=KeepLast(10)`).
  - Verifying topic publication with `ros2 topic` commands.
  - Recording simulation data with `ros2 bag`.
- **Lab**: Add LiDAR, depth camera, and IMU sensors to the humanoid model, verify their topics, and record a 30-second bag file.

### Chapter 3: Unity Visualization & Interaction
- **Slug**: `module-2/unity-visualization`
- **Outcomes**:
  - Import a robot model and environment into a Unity scene.
  - Establish a connection between Unity and the ROS 2 network.
  - Visualize live sensor streams in the Unity scene.
  - Implement a simple UI for user input.
- **Content**:
  - Setting up Unity LTS with ROS-TCP-Connector.
  - Subscribing to ROS 2 topics within Unity scripts.
  - Rendering point clouds from `/scan` data.
  - Displaying depth images from `/camera/depth` data.
  - Creating a basic UI panel for simple commands.
- **Lab**: Build a Unity scene that subscribes to `/scan` and `/camera/depth` topics and visualizes the data in real-time.

### Chapter 4: Digital Twin Validation & Sync
- **Slug**: `module-2/digital-twin-validation`
- **Outcomes**:
  - Align and validate the TF frame consistency between Gazebo and Unity.
  - Measure and profile digital twin performance metrics (e.g., topic rates, message latency).
  - Implement round-trip data validation between simulation and visualization.
- **Content**:
  - The importance of a consistent TF tree, including standard frames like `base_link`, `odom`, `imu_link`, `camera_link`, `lidar_link`, `gripper_link`, `tool0`.
  - Tools for debugging TF: `tf2_echo`, `rviz2`.
  - Strategies for time synchronization.
  - Performance profiling techniques.
  - Using `ros2 bag` for record, playback, and analysis.
- **Lab**: Create a Python validation script that subscribes to key topics, asserts that TF transforms are correct, and verifies that topic publication rates meet specified thresholds.

## 6. Content Requirements for Docusaurus

- **Structure**: Each chapter must use clear H2/H3 headings, commented code blocks, and diagrams where appropriate.
- **Frontmatter**: Every page must include frontmatter with `module: 2`, `tags`, `hardware` requirements, and `language`.
- **Internationalization (i18n)**:
  - An Urdu (ur) translation toggle must be available at the start of each chapter.
  - Translation metadata and language payloads must be structured for proper indexing and retrieval.

## 7. RAG Integration Requirements

- **Chunking**: Content will be chunked by H2/H3 sections into 512–1024 token segments.
- **Metadata Payload**: Each chunk's metadata must include `{path, slug, heading, anchors, module: 2, chapter, language, book_version, content_hash}`.
- **Retrieval Policy**:
  - The RAG system must cite chunk-level sources (path and anchor link) with every answer.
  - A "selected-text only" QA mode will be supported, limiting answers to direct quotes.
  - The system must refuse to answer if no grounded evidence is found in the retrieved context.
- **Vector Store**:
  - Collections will be hosted on Qdrant Cloud (Free Tier).
  - Collections will be versioned per book release.
  - Separate collections will be maintained using the convention: `book_v{MAJOR_VERSION}_module{MODULE_NUMBER}_{LANGUAGE_CODE}` (e.g., `book_v1_module2_en`, `book_v1_module2_ur`).
- **Database**: PostgreSQL will continue to be used for storing user sessions, feedback, and personalization data (e.g., background, language preference).

## 8. Acceptance Criteria

- **AC-1 (Gazebo)**: The `humanoid_lab.world` environment launches without errors, and the humanoid robot spawns correctly with its physics properties applied.
- **AC-2 (Sensors)**: The topics `/scan` (10 Hz), `/camera/depth/image_raw` (15 Hz), and `/imu` (100 Hz) are all present and publishing data at rates within ±10% of their configured targets. A bag file can be successfully recorded.
- **AC-3 (Unity)**: The Unity scene successfully subscribes to the specified ROS 2 topics and renders the corresponding sensor data streams. Basic user interaction in the UI is functional.
- **AC-4 (Validation)**: The TF tree is consistent between all nodes. Latency bounds for data transfer are documented and met.
- **AC-5 (RAG)**: The RAG system provides answers with at least one citation for relevant queries or refuses to answer when evidence is insufficient.
- **AC-6 (Docusaurus)**: All Module 2 Docusaurus pages render correctly, include the i18n (Urdu) toggle, and pass WCAG AA accessibility checks.

## 9. Dependencies

- **Software**:
  - ROS 2 Humble/Iron
  - Gazebo Garden
  - Unity 2022.3.x LTS
  - `rclpy`
  - ROS-TCP-Connector
  - Qdrant Python client (`qdrant-client`)
  - PostgreSQL driver (`psycopg2-binary`)

## 10. Risks & Mitigations

- **Risk 1**: Version mismatches between Gazebo, Unity, and ROS 2 distributions.
  - **Mitigation**: The documentation will specify and pin the exact tested versions. Detailed installation and setup notes will be provided.
- **Risk 2**: Performance bottlenecks or high latency in sensor data pipelines.
  - **Mitigation**: The validation chapter will include sections on profiling and performance tuning. QoS settings and data throttling will be used as primary tuning mechanisms.
- **Risk 3**: Poor retrieval quality or hallucinations from the RAG system.
  - **Mitigation**: Implement a re-ranking stage in the retrieval pipeline. Validate citations to ensure they support the generated answer. Set a strict refusal threshold.

## 11. Evaluation & Telemetry

- **Metrics**:
  - **Topic Rate Correctness**: Percentage of time that topic publication rates are within the target range.
  - **TF Consistency**: Uptime of a fully connected and consistent TF tree.
  - **Chat Latency**: P50 and P95 latency for `/chat` RAG queries.
  - **Groundedness Coverage**: Percentage of RAG answers that are grounded in cited sources.
  - **Refusal Correctness**: Percentage of unanswerable questions that are correctly refused.
- **Reporting**: Weekly Prompt History Record (PHR) entries will document changes, measured metrics, and deltas from the previous week.

## 12. Milestones

- **M1**: Gazebo world and URDF/SDF-based robot spawning complete.
- **M2**: All sensors simulated and publishing data correctly; data recording is functional.
- **M3**: Unity scene visualizes all required data streams and includes basic interaction.
- **M4**: Validation scripts, RAG indexing, and the full evaluation suite are implemented and operational.