---
id: chapter5-debugging-tools
title: "Debugging & Profiling Tools"
sidebar_position: 5
description: "Master ROS 2 debugging and profiling tools"
keywords: ["debugging", "rqt", "rosbag", "profiling", "troubleshooting"]
---

# Debugging & Profiling Tools

When things go wrong, these tools help you find out why.

## RQT Suite

Qt-based graphical tools for ROS 2:

```bash
# Topic monitor
rqt_topic

# Message graph
rqt_graph

# Service caller
rqt_service_caller

# Parameter dynamic reconfiguration
rqt_reconfigure

# Logging console
rqt_console

# Data plotter
rqt_plot /topic/field
```

## Using rqt_graph

Visualize node and topic relationships:

```bash
rqt_graph

# Shows:
# - All running nodes
# - Topic connections
# - Service calls
# - Action relationships
```

## Recording and Replaying Data

### Record rosbag

```bash
# Record all topics
ros2 bag record -a

# Record specific topics
ros2 bag record /scan /camera/image /joint_states

# Record to named directory
ros2 bag record -o my_run -a
```

### Replay rosbag

```bash
# Play back at normal speed
ros2 bag play my_run

# Play at 2x speed
ros2 bag play my_run --rate 2.0

# Play from specific time
ros2 bag play my_run --start-offset 10
```

## Common Debugging Workflows

### Workflow 1: Service Not Responding

```bash
# 1. Check if service exists
ros2 service list

# 2. Call manually
ros2 service call /my_service my_pkg/srv/MyService "{}"

# 3. Check service statistics
ros2 service info /my_service

# 4. Monitor calls
rqt_service_caller
```

### Workflow 2: Topic Not Publishing

```bash
# 1. Check topic list
ros2 topic list

# 2. Echo topic to see messages
ros2 topic echo /topic_name

# 3. Check publication rate
ros2 topic hz /topic_name

# 4. Check message type
ros2 topic info /topic_name
```

### Workflow 3: Transform Errors

```bash
# 1. View transform tree
ros2 run tf2_tools view_frames

# 2. Debug transform buffer
ros2 run tf2_ros static_transform_publisher 0 0 0 0 0 0 frame1 frame2

# 3. Save to file
ros2 run tf2_tools view_frames > frames.pdf
```

## Performance Profiling

### Measure Message Latency

```python
from std_msgs.msg import Float32
import time

class LatencyMeasurer(Node):
    def __init__(self):
        super().__init__('latency_measurer')
        self.create_subscription(Float32, '/topic', self.callback, 10)

    def callback(self, msg):
        now = time.time()
        # Compare with message timestamp to find latency
        elapsed = now - (msg.data / 1000.0)
        self.get_logger().info(f'Latency: {elapsed*1000:.1f}ms')
```

### Profiling CPU Usage

```bash
# Top-level system monitoring
top

# ROS-specific profiling
ros2 run ros2_tracing tracetools_launch  # if available
```

## Best Practices

✅ Always record rosbags for analysis
✅ Use rqt for visual debugging
✅ Check topics before assuming code is broken
✅ Monitor transformation trees regularly
✅ Profile before optimizing

---

## Next Section

→ [Testing ROS 2](./testing-ros2.md)
