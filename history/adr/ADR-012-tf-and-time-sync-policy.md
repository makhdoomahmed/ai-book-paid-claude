---
adr_id: 012
adr_title: TF Frame Conventions & Time Synchronization Policy
adr_date: 2026-01-03
adr_status: Accepted
adr_context: |
  Accurate Unity visualization, Gazebo simulation playback, and robust validation scripts critically depend on consistent TF (Transform) frame conventions and reliable time synchronization across all ROS 2 nodes. This ADR formalizes the policy for standard TF frames and time handling to prevent misalignments and ensure predictable behavior in the digital twin.
adr_decision: |
  **Standard TF Frames**:
  - The following standard TF frames will be used for the humanoid robot model and associated sensors: `base_link`, `odom`, `imu_link`, `camera_link`, `lidar_link`, `gripper_link`, `tool0`.
  - These frames must be consistently published by the Gazebo simulation and respected by the Unity visualization.

  **Time Synchronization**:
  - ROS 2 nodes publishing sensor data (especially in Gazebo) will use the ROS 2 steady clock.
  - It is highly recommended that the host system running ROS 2 and Gazebo has NTP (Network Time Protocol) enabled for accurate system clock synchronization.
  - Validation scripts will include explicit checks for time synchronization between relevant nodes and topics.
adr_consequences: |
  **Positive**:
  - **Fewer Frame Mismatches**: Standardized frame names significantly reduce errors in transformations between sensors, robot parts, and the world.
  - **Accurate Overlays**: Ensures that Unity visualizations correctly overlay sensor data onto the robot model and environment.
  - **Reliable Playback**: Consistent time synchronization is crucial for accurate recording and playback of `ros2 bag` files.
  **Negative**:
  - **Learning Curve**: Students need to understand TF concepts and debugging tools like `rviz2` and `tf2_echo`.
  - **Host Configuration**: Requiring NTP on the host system adds a prerequisite for students, which might be overlooked.
adr_alternatives: |
  - **Custom Frame Naming**: Allowing arbitrary frame names.
    - *Consequence*: Leads to interoperability issues and makes debugging transformations significantly harder.
  - **Ad-hoc Time Handling**: Relying on default clock settings without explicit synchronization.
    - *Consequence*: Introduces non-determinism, especially in distributed ROS 2 systems, leading to unreliable simulation results and visualization.
adr_references: |
  - Constitution Articles: II (Technical Accuracy), VIII (Observability & Safety - implicitly for reliable data), IX (Compliance Review)
  - Plan sections: Digital Twin Validation
  - Spec sections: Chapters 3-4 (Unity Visualization & Interaction, Digital Twin Validation & Sync)
adr_implementation_notes: |
  - Documentation will include tutorials on TF concepts and how to use `rviz2` and `tf2_echo` for debugging.
  - CI pipelines will include jobs to export and check the TF tree structure for consistency.
  - Troubleshooting sections in the docs will address common TF and time synchronization issues.
  - Examples in the `spawn_mini_humanoid.launch.py` and `model.sdf` will clearly define the TF tree.
adr_review_date: 2026-03-03
---