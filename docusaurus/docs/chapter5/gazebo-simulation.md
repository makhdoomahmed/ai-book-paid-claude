---
id: chapter5-gazebo-simulation
title: "Gazebo Simulation"
sidebar_position: 4
description: "Simulate robots with realistic physics in Gazebo"
keywords: ["Gazebo", "simulation", "physics", "URDF", "sensors"]
---

# Gazebo Simulation

Gazebo is a 3D robotics simulator with physics simulation. Test your code safely before deploying to real hardware.

## Why Simulate?

```
Real Hardware Testing:
├─ Cost: $100K-$1M+
├─ Time: Hours for each test run
├─ Risk: Robot could break!
└─ Iterations: Slow

Simulation Testing:
├─ Cost: Free
├─ Time: Seconds per test
├─ Risk: None
└─ Iterations: Fast (run 1000 tests overnight!)
```

## Installing Gazebo

```bash
# Install Gazebo
sudo apt install ros-humble-gazebo-ros

# Install common models
sudo apt install ros-humble-gazebo-ros-pkgs

# Test installation
gazebo
```

## Creating a Robot Model

### Simple URDF Model

```xml
<?xml version="1.0"?>
<robot name="my_robot">
  <!-- Base link -->
  <link name="base_link">
    <inertial>
      <mass value="10.0"/>
      <inertia ixx="0.1" ixy="0.0" ixz="0.0"
               iyy="0.1" iyz="0.0"
               izz="0.1"/>
    </inertial>

    <visual>
      <geometry>
        <box size="0.5 0.5 0.3"/>
      </geometry>
      <material name="blue">
        <color rgba="0 0 1 1"/>
      </material>
    </visual>

    <collision>
      <geometry>
        <box size="0.5 0.5 0.3"/>
      </geometry>
    </collision>
  </link>

  <!-- Wheel 1 -->
  <link name="wheel_left">
    <inertial>
      <mass value="1.0"/>
      <inertia ixx="0.01" ixy="0" ixz="0"
               iyy="0.01" iyz="0"
               izz="0.01"/>
    </inertial>
    <visual>
      <geometry>
        <cylinder radius="0.1" length="0.05"/>
      </geometry>
    </visual>
    <collision>
      <geometry>
        <cylinder radius="0.1" length="0.05"/>
      </geometry>
    </collision>
  </link>

  <!-- Joint connecting wheel to base -->
  <joint name="wheel_left_joint" type="continuous">
    <parent link="base_link"/>
    <child link="wheel_left"/>
    <axis xyz="0 1 0"/>
    <origin xyz="-0.2 0.15 0"/>
  </joint>
</robot>
```

## Launching in Gazebo

### Launch File

```python
from launch import LaunchDescription
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import Command

def generate_launch_description():
    urdf_file = (
        FindPackageShare('my_robot') / 'urdf' / 'robot.urdf'
    )

    return LaunchDescription([
        # Start Gazebo
        Node(
            package='gazebo_ros',
            executable='gazebo',
            arguments=['--verbose', '-s', 'libgazebo_ros_factory.so']
        ),

        # Publish robot description
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{
                'robot_description': Command(['xacro ', urdf_file])
            }]
        ),

        # Spawn robot in Gazebo
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=['-entity', 'my_robot', '-x', '0', '-y', '0', '-z', '0.5',
                      '-topic', '/robot_description']
        ),

        # Start RViz2
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', FindPackageShare('my_robot') / 'rviz' / 'sim.rviz']
        )
    ])
```

## Simulating Sensors

### Simulating LiDAR

```xml
<!-- In URDF -->
<link name="lidar_link"/>

<joint name="lidar_joint" type="fixed">
  <parent link="base_link"/>
  <child link="lidar_link"/>
  <origin xyz="0 0 0.2"/>
</joint>

<!-- Gazebo plugin for simulated sensor -->
<gazebo reference="lidar_link">
  <sensor name="lidar" type="ray">
    <pose>0 0 0 0 0 0</pose>
    <ray>
      <scan>
        <horizontal>
          <samples>360</samples>
          <resolution>1</resolution>
          <min_angle>-3.14159</min_angle>
          <max_angle>3.14159</max_angle>
        </horizontal>
      </scan>
      <range>
        <min>0.1</min>
        <max>10</max>
      </range>
    </ray>
    <always_on>1</always_on>
    <visualize>true</visualize>
    <update_rate>10</update_rate>
    <plugin name="lidar_plugin" filename="libgazebo_ros_ray_sensor.so">
      <ros>
        <namespace>/lidar</namespace>
        <remapping>~/out:=scan</remapping>
      </ros>
      <output_type>sensor_msgs/LaserScan</output_type>
      <frame_name>lidar_link</frame_name>
    </plugin>
  </sensor>
</gazebo>
```

## Running Simulations

```bash
# Launch everything
ros2 launch my_robot sim.launch.py

# The robot appears in Gazebo with sensors working
# View in RViz2 simultaneously
```

## Common Issues

```
Issue: Robot not appearing
Solution: Check spawn_entity arguments and URDF validity

Issue: Sensors not publishing
Solution: Check gazebo plugin names and namespaces

Issue: Physics unstable
Solution: Increase simulator rate or adjust physics parameters
```

## Best Practices

✅ Test in simulation first
✅ Use realistic sensor parameters
✅ Save world files for reproducible tests
✅ Record rosbags for analysis

❌ Don't use simulator as excuse for poor code
❌ Don't ignore sim-to-real transfer issues
❌ Don't skip real hardware testing

## Key Takeaways

✅ **Gazebo** provides physics simulation
✅ **URDF** describes robot structure
✅ **Sensors** can be simulated with plugins
✅ **Launch files** automate simulation startup
✅ **Real-to-sim transfer** requires planning

---

## Next Section

→ [Debugging Tools](./debugging-tools.md)
