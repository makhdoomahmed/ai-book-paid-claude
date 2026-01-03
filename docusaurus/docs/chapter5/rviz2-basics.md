---
id: chapter5-rviz2-basics
title: "RViz2 Visualization"
sidebar_position: 2
description: "Visualize robot state, sensors, and debug information with RViz2"
keywords: ["RViz2", "visualization", "markers", "URDF", "sensor data", "debugging"]
---

# RViz2 Visualization

RViz2 (ROS Visualization) is the standard tool for visualizing robot systems. It renders 3D robot models, overlays sensor data, and displays debug information in real-time.

## Why Visualization Matters

Without visualization, debugging is like flying blind:

```
❌ Without RViz2:
├─ Robot publishes /scan (LiDAR data)
├─ You: "Is the scan correct?"
├─ Check log output... (40 pages of numbers)
└─ Can't tell what's happening!

✅ With RViz2:
├─ Robot publishes /scan
├─ Visualize as point cloud
├─ See LiDAR data in 3D space instantly
└─ Spot issues immediately!
```

---

## Installing RViz2

RViz2 comes with most ROS 2 installations:

```bash
# Already installed? Check:
which rviz2

# If not installed:
sudo apt install ros-humble-rviz2
```

## Starting RViz2

### Basic Launch

```bash
# Start RViz2 with default configuration
rviz2

# Start with specific config file
rviz2 -d $(ros2 pkg prefix my_package)/share/my_package/rviz/my_config.rviz

# From launch file
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', '<PATH_TO_CONFIG>']
        )
    ])
```

---

## RViz2 Interface

```
RViz2 Main Window:
┌──────────────────────────────────────────┐
│ Displays           │  3D View    │ Tool  │
│ ├─ RobotModel      │  (renders   │ Props │
│ ├─ Image           │   topics)   │       │
│ ├─ LaserScan       │             │       │
│ ├─ PointCloud2     │             │       │
│ └─ Marker          │             │       │
│                    │             │       │
└──────────────────────────────────────────┘
```

### Key Components

1. **Displays panel** (left): Add/configure visualization
2. **3D view** (center): Robot and sensor data rendered
3. **Tool properties** (right): Current tool settings
4. **Time/status** (bottom): ROS time, message counts

---

## Visualizing Topics

### RobotModel Display

Display your robot using URDF:

```python
# 1. Configure in RViz2:
# Displays → Add → RobotModel
#   ├─ Robot Description: /robot_description
#   └─ TF Prefix: (leave empty or set frame prefix)

# 2. Publish robot description (in your launch file):
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import Command
import os

return LaunchDescription([
    Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': Command([
                'xacro ',
                FindPackageShare('my_robot').find('my_robot'),
                '/urdf/robot.urdf.xacro'
            ])
        }]
    ),
    # RViz2 will use /robot_description topic
])
```

### LaserScan Visualization

Visualize 2D laser scanner data:

```python
# In RViz2:
# Displays → Add → LaserScan
#   ├─ Topic: /scan
#   ├─ Decay Time: 0 (no fade, show only current)
#   ├─ Color: Fixed (shows range as color)
#   └─ Size: 2-5 pixels

# Publisher example:
from sensor_msgs.msg import LaserScan
import math

class LaserPublisher(Node):
    def __init__(self):
        super().__init__('laser_pub')
        self.pub = self.create_publisher(LaserScan, '/scan', 10)
        self.create_timer(0.1, self.publish_scan)

    def publish_scan(self):
        scan = LaserScan()
        scan.header.frame_id = 'laser_link'
        scan.header.stamp = self.get_clock().now().to_msg()

        # Scan parameters
        scan.angle_min = -math.pi / 2
        scan.angle_max = math.pi / 2
        scan.angle_increment = math.pi / 180  # 1 degree
        scan.range_min = 0.1
        scan.range_max = 10.0
        scan.time_increment = 0.0

        # Generate fake scan data
        ranges = []
        for i in range(181):  # 180 degrees
            angle = scan.angle_min + i * scan.angle_increment
            # Simulate circular obstacle
            distance = 5.0 + 2.0 * math.sin(angle)
            ranges.append(distance)

        scan.ranges = ranges
        self.pub.publish(scan)
```

### PointCloud2 Visualization

Visualize 3D point cloud data:

```python
# In RViz2:
# Displays → Add → PointCloud2
#   ├─ Topic: /camera/depth/points
#   ├─ Style: Spheres (or Points)
#   └─ Size: 3-5mm

# Example publisher:
from sensor_msgs.msg import PointCloud2
import sensor_msgs.point_cloud2 as pc2
import struct

class PointCloudPublisher(Node):
    def __init__(self):
        super().__init__('pc_pub')
        self.pub = self.create_publisher(PointCloud2, '/camera/depth/points', 10)
        self.create_timer(0.1, self.publish_cloud)

    def publish_cloud(self):
        points = []

        # Generate point cloud (grid pattern)
        for x in range(-5, 5):
            for y in range(-5, 5):
                z = 5.0  # Distance ahead
                points.append([float(x), float(y), float(z)])

        header_frame_id = 'camera_link'
        cloud_msg = pc2.create_cloud_xyz32(
            Header(frame_id=header_frame_id),
            points
        )
        self.pub.publish(cloud_msg)
```

### Image Visualization

Display camera images:

```python
# In RViz2:
# Displays → Add → Image
#   └─ Topic: /camera/image_raw

# Publisher example:
from sensor_msgs.msg import Image
import cv2
import numpy as np

class ImagePublisher(Node):
    def __init__(self):
        super().__init__('image_pub')
        self.pub = self.create_publisher(Image, '/camera/image_raw', 10)
        self.create_timer(0.1, self.publish_image)

    def publish_image(self):
        # Create dummy image
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        img[:, :] = [0, 255, 0]  # Green

        # Convert to ROS message
        msg = Image()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'camera_link'
        msg.height = 480
        msg.width = 640
        msg.encoding = 'bgr8'
        msg.is_bigendian = False
        msg.step = 640 * 3
        msg.data = img.tobytes()

        self.pub.publish(msg)
```

---

## Custom Visualizations with Markers

Markers let you draw custom shapes for debugging:

```python
from visualization_msgs.msg import Marker, MarkerArray
from geometry_msgs.msg import Point

class MarkerDebugger(Node):
    def __init__(self):
        super().__init__('marker_debug')
        self.marker_pub = self.create_publisher(
            MarkerArray, '/visualization_marker_array', 10
        )
        self.create_timer(0.1, self.publish_markers)

    def publish_markers(self):
        markers = MarkerArray()

        # Marker 1: Point (goal position)
        goal_marker = Marker()
        goal_marker.header.frame_id = 'map'
        goal_marker.header.stamp = self.get_clock().now().to_msg()
        goal_marker.ns = 'goal'
        goal_marker.id = 1
        goal_marker.type = Marker.SPHERE
        goal_marker.action = Marker.ADD
        goal_marker.pose.position.x = 5.0
        goal_marker.pose.position.y = 3.0
        goal_marker.pose.position.z = 0.0
        goal_marker.scale.x = 0.2
        goal_marker.scale.y = 0.2
        goal_marker.scale.z = 0.2
        goal_marker.color.r = 1.0
        goal_marker.color.g = 0.0
        goal_marker.color.b = 0.0
        goal_marker.color.a = 1.0
        markers.markers.append(goal_marker)

        # Marker 2: Line (path)
        path_marker = Marker()
        path_marker.header.frame_id = 'map'
        path_marker.header.stamp = self.get_clock().now().to_msg()
        path_marker.ns = 'path'
        path_marker.id = 2
        path_marker.type = Marker.LINE_STRIP
        path_marker.action = Marker.ADD

        # Add points
        for i in range(10):
            p = Point()
            p.x = float(i)
            p.y = float(i) * 0.3
            p.z = 0.0
            path_marker.points.append(p)

        path_marker.scale.x = 0.05  # Line width
        path_marker.color.g = 1.0
        path_marker.color.a = 1.0
        markers.markers.append(path_marker)

        # Marker 3: Text
        text_marker = Marker()
        text_marker.header.frame_id = 'map'
        text_marker.header.stamp = self.get_clock().now().to_msg()
        text_marker.ns = 'text'
        text_marker.id = 3
        text_marker.type = Marker.TEXT_VIEW_FACING
        text_marker.action = Marker.ADD
        text_marker.pose.position.x = 2.5
        text_marker.pose.position.y = 2.5
        text_marker.pose.position.z = 1.0
        text_marker.scale.z = 0.5  # Text size
        text_marker.text = 'Navigation Goal'
        text_marker.color.b = 1.0
        text_marker.color.a = 1.0
        markers.markers.append(text_marker)

        self.marker_pub.publish(markers)
```

### Common Marker Types

```
Marker.ARROW       → Direction with arrowhead
Marker.CUBE        → Box shape
Marker.SPHERE      → Sphere shape
Marker.LINE_STRIP  → Connected line segments
Marker.POINTS      → Point cloud-like display
Marker.TEXT_VIEW_FACING → Text facing camera
Marker.MESH_RESOURCE    → Load from mesh file (URDF, STL)
```

---

## Saving and Loading Configurations

### Save Current Configuration

```bash
# In RViz2:
# File → Save Config As...
# Specify filename: ~/my_robot.rviz

# Saved YAML format contains:
# - Active displays
# - Camera view
# - Panel layouts
# - Topic subscriptions
```

### Load Configuration in Launch

```python
from launch import LaunchDescription
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    config_file = (
        FindPackageShare('my_robot') / 'config' / 'my_robot.rviz'
    )

    return LaunchDescription([
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', config_file]
        )
    ])
```

---

## Common Issues & Solutions

### Issue 1: Robot Model Not Displaying

```
Symptoms: RobotModel display shows nothing
Solution:
1. Check /robot_description is being published:
   ros2 topic echo /robot_description
2. Verify frame exists:
   ros2 run tf2_tools view_frames
3. Ensure Fixed Frame is set correctly in RViz2
```

### Issue 2: TF Errors (Red Warnings)

```
Symptoms: "No transform from A to B"
Solution:
1. Check transform tree:
   ros2 run tf2_tools view_frames > frames.pdf
2. Verify tf broadcaster is running:
   ros2 run tf2_ros static_transform_publisher
3. Check frame names match (case-sensitive!)
```

### Issue 3: Slow Performance

```
Symptoms: RViz2 is lagging/stuttering
Solution:
1. Reduce point cloud size (use Decay Time)
2. Lower image publish rate
3. Disable unnecessary displays
4. Check topic publication rates (should be < 50 Hz)
```

---

## Best Practices

### ✅ DO

- **Use Fixed Frame correctly** (usually `map` or `base_link`)
- **Save configurations** for reproducible debugging
- **Use meaningful namespaces** for markers
- **Publish debug info when needed** (don't always broadcast)

### ❌ DON'T

- **Don't publish 100 Hz markers** - kills performance
- **Don't mix coordinate frames** - causes confusion
- **Don't leave all displays enabled** - slows RViz2
- **Don't hardcode frame names** - use parameters

---

## Key Takeaways

✅ **RViz2** is essential for robot visualization and debugging
✅ **Displays** show topics (images, point clouds, laser scans)
✅ **RobotModel** renders your URDF in 3D
✅ **Markers** allow custom debug visualizations
✅ **Configurations** are reusable and shareable
✅ **Performance** matters - optimize topic rates

---

## Next Section

→ [TF2: Coordinate Transforms](./tf2-transforms.md)

Learn to work with multiple coordinate frames in your robot system.
