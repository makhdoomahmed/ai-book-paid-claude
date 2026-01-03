---
adr_id: 008
adr_title: Unity LTS & ROS Bridge Choice
adr_date: 2026-01-03
adr_status: Accepted
adr_context: |
  Module 2 requires students to visualize simulated LiDAR and depth data, and implement simple human-robot interaction within a Unity environment. The choice of Unity version and the ROS bridge is critical for minimizing integration complexity for students, ensuring stable performance, and leveraging official support channels.
adr_decision: |
  **Unity Version**: Use **Unity 2022 LTS (Long Term Support)**.
  **ROS Bridge**: Use **ROS-TCP-Connector**.
  **Integration**: The Unity scene will subscribe to `/scan`, `/camera/depth/image_raw`, and `/camera/depth/camera_info` topics. It will render overlays of sensor data and display a basic latency indicator for ROS 2 communication.
adr_consequences: |
  **Positive**:
  - **Stable Development Environment**: Unity LTS versions offer extended support and stability, reducing unexpected issues.
  - **Well-Documented Bridge**: ROS-TCP-Connector is the officially supported Unity package for ROS 2, providing robust features and clear documentation.
  - **Simplified Setup**: Straightforward scene setup and scripting for students, allowing them to focus on learning concepts rather than troubleshooting integration.
  **Negative**:
  - **Newer Unity Features**: Students will not have access to features in Unity 2023 LTS or newer.
  - **Bridge Limitations**: Reliance on the capabilities and performance of ROS-TCP-Connector, which might not be optimal for very high-bandwidth or low-latency scenarios (though sufficient for this module).
adr_alternatives: |
  - **Newer Unity LTS versions (e.g., 2023/2024 LTS)**: Might offer performance improvements or new features but could introduce compatibility issues with existing ROS-TCP-Connector versions or other dependencies.
  - **ROS# or custom gRPC bridge**: Provides more flexibility and control over the communication protocol but significantly increases complexity for students and the development team.
adr_references: |
  - Constitution Articles: II (Technical Accuracy), VII (Safety & Guardrails - implicitly, as stable tools contribute to safety), IX (Compliance Review)
  - Plan sections: Unity Visualization
  - Spec sections: Chapter 3: Unity Visualization & Interaction
adr_implementation_notes: |
  - The module documentation must provide clear instructions for installing Unity 2022 LTS and integrating ROS-TCP-Connector.
  - A baseline Unity scene template (`module-2-visualization`) will be provided, pre-configured with ROS-TCP-Connector and example subscriptions.
  - A small UI prefab for displaying topic status or latency will be included in the template.
adr_review_date: 2026-03-03
---