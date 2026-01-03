---
adr_id: 009
adr_title: Sensor Plugins & QoS Profiles (LiDAR, Depth, IMU)
adr_date: 2026-01-03
adr_status: Accepted
adr_context: |
  Consistent topic behavior and reliable data streams are crucial for the digital twin's validation and subsequent use in learning activities. This ADR defines the specific Gazebo sensor plugins, their configurations, and corresponding ROS 2 QoS (Quality of Service) profiles for LiDAR, depth cameras, and IMUs, balancing data fidelity with free-tier performance expectations.
adr_decision: |
  **LiDAR Sensor**:
  - **Plugin**: `libgazebo_ros_ray_sensor.so` (or `libgazebo_ros_gpu_laser.so` if GPU-accelerated ray tracing is desired and supported).
  - **ROS Topic**: `/scan`
  - **QoS Profile**: `BestEffort` with `History=KeepLast(10)`.
  - **Update Rate**: 10 Hz.

  **Depth Camera Sensor**:
  - **Plugin**: `libgazebo_ros_depth_camera.so`.
  - **ROS Topics**: `/camera/depth/image_raw` (image data), `/camera/depth/camera_info` (camera intrinsics).
  - **QoS Profile**: `Reliable` with `History=KeepLast(10)`.
  - **Update Rate**: 15 Hz.

  **IMU Sensor**:
  - **Plugin**: `libgazebo_ros_imu_sensor.so`.
  - **ROS Topic**: `/imu`
  - **QoS Profile**: `Reliable` with `History=KeepLast(10)`.
  - **Update Rate**: 100 Hz.
  - **Data**: Include orientation, angular velocity, and linear acceleration. Noise parameters will be explicitly documented and can be tuned in the model SDF.
adr_consequences: |
  **Positive**:
  - **Predictable Topic Rates**: Students can rely on consistent sensor data rates, which is essential for validation scripts and real-time applications.
  - **Fewer Dropped Frames**: `Reliable` QoS for depth and IMU ensures critical data delivery, while `BestEffort` for LiDAR optimizes for real-time stream with potential frame drops if network is saturated.
  - **Reproducible Lab Results**: Standardized QoS and sensor configurations lead to consistent and comparable results across student environments.
  **Negative**:
  - **Resource Usage**: `Reliable` QoS can consume more network resources and memory if not carefully managed, especially for high-frequency topics.
  - **QoS Complexity**: Students need to understand QoS concepts, adding to the learning curve.
adr_alternatives: |
  - **All Reliable QoS**: Could ensure maximum data delivery for all sensors but might introduce higher latency and increased resource consumption, potentially stressing free-tier environments.
  - **Larger History Depth**: Increasing `History` size could provide more buffer but also increase memory footprint, especially for image data.
  - **Different Sensor Plugins**: Using older or less optimized plugins might offer simpler configuration but could lead to reduced realism or performance.
adr_references: |
  - Constitution Articles: II (Technical Accuracy), V (Cost-Conscious Architecture), VIII (Observability & Safety - implicitly, for predictable data)
  - Plan sections: Sensor Simulation
  - Spec sections: Chapter 2: Sensor Simulation — LiDAR, Depth, IMU
adr_implementation_notes: |
  - Provide clear `ros2 topic hz` targets for each sensor in the documentation.
  - Bag recording scripts should explicitly demonstrate how to record data from these topics with the defined QoS.
  - QoS profiles should be explicitly declared in the robot's SDF or in associated launch files to ensure consistency.
  - Documentation should guide students on how to interpret sensor data and verify QoS settings.
adr_review_date: 2026-03-03
---