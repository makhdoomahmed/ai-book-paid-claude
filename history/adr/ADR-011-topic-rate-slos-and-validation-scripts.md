---
adr_id: 011
adr_title: Topic-Rate SLOs & Validation Scripts
adr_date: 2026-01-03
adr_status: Accepted
adr_context: |
  Students learning about digital twins need to verify that their simulated sensor data is accurate and consistent. This requires quantifiable Service Level Objectives (SLOs) for ROS 2 topic publication rates and robust validation scripts to ensure TF (Transform) integrity. Aligning with the integration-first testing principle, these SLOs and validation methods are crucial for repeatable lab results and reliable CI checks.
adr_decision: |
  **Topic Rate SLOs**:
  - `/scan` (LiDAR): Within ±10% of 10 Hz target.
  - `/camera/depth/image_raw` (Depth Camera): Within ±10% of 15 Hz target.
  - `/imu` (IMU): Within ±10% of 100 Hz target.

  **TF Frame Validation**:
  - A Python validation script will assert that standard TF frames (`base_link`, `odom`, `imu_link`, `camera_link`, `lidar_link`) are present and correctly linked in the TF tree.
  - The script will also verify that new static frames, when added, are correctly published.

  **Bag Recording**:
  - Each lab requiring data capture will include instructions to record a 30-second ROS 2 bag file to facilitate post-processing validation.
adr_consequences: |
  **Positive**:
  - **Quantifiable Lab Criteria**: Provides students with clear, measurable targets for their simulation outputs.
  - **Repeatable CI Checks**: Enables automated validation of simulation behavior and sensor performance in CI pipelines.
  - **Quicker Troubleshooting**: Helps students and instructors quickly diagnose issues related to incorrect sensor configuration or simulation performance.
  **Negative**:
  - **Configuration Sensitivity**: Minor changes in Gazebo or ROS 2 setup could cause SLO violations, requiring careful debugging.
  - **Script Maintenance**: The validation script will need to be maintained and updated as the module evolves.
adr_alternatives: |
  - **Wider Tolerances**: Using wider ±20% tolerances for topic rates.
    - *Consequence*: Less rigor in validation, potentially masking subtle performance issues.
  - **Manual Calibration**: Requiring students to manually calibrate their systems to achieve target rates.
    - *Consequence*: Adds significant complexity to the student experience and reduces reproducibility.
  - **No TF Validation**: Relying solely on visual inspection or `rviz2`.
    - *Consequence*: Prone to human error, not suitable for automated testing, and can lead to silent integration bugs.
adr_references: |
  - Constitution Articles: V (Cost-Conscious Architecture), VIII (Observability & Safety - implicitly for data quality), IX (Compliance Review)
  - Plan sections: Test Plan & Sensor CI
  - Spec sections: Chapter 4: Digital Twin Validation & Sync
adr_implementation_notes: |
  - Documentation should clearly provide CLI commands (`ros2 topic hz`) for students to check rates manually.
  - The Python validation script (`lab_validation.py`) will be provided in the lab materials.
  - CI jobs will parse the output of `ros2 topic hz` and the validation script, storing results in a summary JSON format.
  - Guidance on interpreting results and troubleshooting common issues will be included in the documentation.
adr_review_date: 2026-03-03
---