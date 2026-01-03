# Tasks: Module-2: The Digital Twin (Gazebo & Unity)

**Input**: Design documents from `specs/002-module-2-digital-twin/`
**Prerequisites**: `plan.md`, `spec.md`

## Phase 1: Module 2 Implementation

-   [x] **WBS-DT-001**: Create 4 chapter pages in Docusaurus (`gazebo-basics.md`, `sensors-simulation.md`, `unity-visualization.md`, `digital-twin-validation.md`) with frontmatter and slugs. Enable Urdu stubs and add an accessibility checklist.
    *   **Acceptance**: The four markdown files exist in `docusaurus/docs/module-2/` with correct frontmatter. Urdu stubs are present.
    *   **Test**: Manually inspect the files and the Docusaurus build.

-   [x] **WBS-DT-002**: Author `humanoid_lab.world` with specified physics parameters. Create `spawn_mini_humanoid.launch.py` to spawn the robot and configure TF frames.
    *   **Acceptance**: The world file is created in `docusaurus/assets/module-2/worlds/`. The launch file is created in `docusaurus/assets/module-2/launch/`. The robot spawns in Gazebo when the launch file is executed.
    *   **Test**: Run the launch file and observe the robot in Gazebo. Use `ros2 topic echo /tf` to verify frame publication.

-   [x] **WBS-DT-003**: Configure LiDAR, depth camera, and IMU sensor plugins in the robot's SDF/URDF file. Set QoS profiles for each sensor.
    *   **Acceptance**: The sensor topics (`/scan`, `/camera/depth/image_raw`, `/imu`) are published with the correct message types and at the specified rates.
    *   **Test**: Use `ros2 topic list`, `ros2 topic hz`, and `ros2 topic echo` to verify the topics.

-   [x] **WBS-DT-004**: Create a Unity scene that connects to the ROS 2 network using ROS-TCP-Connector. Subscribe to `/scan` and `/camera/depth` and visualize the data.
    *   **Acceptance**: The Unity scene displays the sensor data from Gazebo in real-time.
    *   **Test**: Run the Gazebo simulation and the Unity scene simultaneously. Observe the visualization in Unity.

-   [x] **WBS-DT-005**: Implement the indexing pipeline for Module 2 content. Create a script to chunk the markdown files and index them into Qdrant using the specified payload structure and collection names.
    *   **Acceptance**: The `POST /index/module-2` endpoint successfully indexes the content into the `book_v1_module2_en` and `book_v1_module2_ur` collections.
    *   **Test**: Call the endpoint and then query Qdrant to verify the data has been indexed correctly.

-   [x] **WBS-DT-006**: Verify that the existing `/chat` endpoint can retrieve and cite content from the new Module 2 collections. Test the refusal mechanism for out-of-scope questions.
    *   **Acceptance**: The chatbot provides accurate, cited answers for questions related to Module 2 and refuses to answer questions outside the scope of the indexed content.
    *   **Test**: Use a set of predefined questions to test the chatbot's RAG capabilities.

-   [x] **WBS-DT-007**: Add OpenTelemetry tracing to the indexing and chat pipelines. Implement an evaluation suite to measure groundedness, refusal correctness, and latency.
    *   **Acceptance**: Traces are visible in an observability platform. The evaluation suite produces a report with the specified metrics.
    *   **Test**: Run the evaluation suite and inspect the observability platform.

-   [x] **WBS-DT-008**: Extend the CI/CD pipeline to include building the Docusaurus content for Module 2, running the indexing process, and executing the RAG evaluation suite.
    *   **Acceptance**: The CI pipeline runs successfully and includes the new steps for Module 2.
    *   **Test**: Trigger the CI pipeline and verify that all steps are executed correctly.
