---
id: chapter5-tf2-transforms
title: "TF2: Coordinate Transforms"
sidebar_position: 3
description: "Master coordinate frame management with TF2"
keywords: ["TF2", "transforms", "frames", "coordinate systems", "transforms tree"]
---

# TF2: Coordinate Transforms

TF2 (Transform Library 2) manages coordinate frames and transformations between them. Every robot system has multiple frames, and TF2 answers: "Where is X relative to Y?"

## Why Transforms Matter

Robots work with many coordinate frames:

```
world (global reference)
  └─ map (navigation frame)
      └─ odom (odometry from sensors)
          └─ base_link (robot body)
              ├─ lidar_link (sensor)
              ├─ camera_link (sensor)
              └─ gripper_link (end effector)

Question: "Where is the gripper relative to the camera?"
Answer: TF2 looks up the transform chain!
```

## Transform Trees

### Visualizing Transforms

```bash
# View transform tree
ros2 run tf2_tools view_frames

# Save to PDF
ros2 run tf2_tools view_frames > frames.pdf

# Output shows:
# - All frames
# - Transform relationships
# - Publication rates
# - Transform delays
```

## Broadcasting Transforms

### Static Transforms

Fixed relationships (sensor mounting):

```python
from tf2_ros import StaticTransformBroadcaster
from geometry_msgs.msg import TransformStamped

class SensorMounting(Node):
    def __init__(self):
        super().__init__('sensor_mounting')
        self.br = StaticTransformBroadcaster(self)

        # Camera 0.1m forward, 0.05m up from base
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'base_link'
        t.child_frame_id = 'camera_link'
        t.transform.translation.x = 0.1
        t.transform.translation.z = 0.05
        t.transform.rotation.w = 1.0

        self.br.sendTransform(t)
```

### Dynamic Transforms

Time-varying relationships (robot motion):

```python
from tf2_ros import TransformBroadcaster
from geometry_msgs.msg import TransformStamped

class RobotMotion(Node):
    def __init__(self):
        super().__init__('robot_motion')
        self.br = TransformBroadcaster(self)
        self.create_timer(0.1, self.publish_transform)
        self.position_x = 0.0

    def publish_transform(self):
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'map'
        t.child_frame_id = 'base_link'

        # Update position
        self.position_x += 0.01
        t.transform.translation.x = self.position_x
        t.transform.rotation.w = 1.0

        self.br.sendTransform(t)
```

## Looking Up Transforms

### Basic Lookup

```python
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener

class TransformUser(Node):
    def __init__(self):
        super().__init__('transform_user')

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.create_timer(1.0, self.lookup)

    def lookup(self):
        try:
            # Get transform from camera to gripper
            transform = self.tf_buffer.lookup_transform(
                'camera_link',        # target frame
                'gripper_link',       # source frame
                rclpy.time.Time()     # latest time
            )

            self.get_logger().info(
                f'Gripper is at ({transform.transform.translation.x:.2f}, '
                f'{transform.transform.translation.y:.2f}, '
                f'{transform.transform.translation.z:.2f})'
            )

        except Exception as e:
            self.get_logger().warn(f'Transform lookup failed: {e}')
```

### Time Queries

```python
# Get historical transforms
try:
    # Transform from 2 seconds ago
    past_time = self.get_clock().now() - rclpy.duration.Duration(seconds=2)

    transform = self.tf_buffer.lookup_transform(
        'map',
        'base_link',
        past_time
    )

except Exception:
    self.get_logger().error('Historical transform not available')
```

## Transform Chains

TF2 automatically chains transforms:

```
Query: "Where is gripper relative to map?"

Map → OdometryFrame → BaseLink → GripperLink
      (transform 1) (transform 2) (transform 3)

TF2 automatically combines all three!
```

## Common Issues

### Issue 1: "No transform from A to B"

```
Cause: Transform not being published
Solution:
1. Check if broadcaster is running:
   ros2 topic list | grep tf

2. Verify frame names match (case-sensitive):
   ros2 run tf2_tools view_frames

3. Check for typos in frame names
```

### Issue 2: Transform Delay

```
Cause: Querying too-old transforms
Solution:
1. Wait for transforms to be available:
   self.tf_buffer.wait_for_transform('target', 'source', timeout=1.0)

2. Use latest time:
   rclpy.time.Time()  # Latest, not Time(0)
```

## Best Practices

✅ **DO**
- Use descriptive frame names
- Test transform tree with view_frames
- Handle transform exceptions
- Broadcast at 10-50 Hz for dynamic transforms

❌ **DON'T**
- Don't hardcode frame names
- Don't publish conflicting transforms
- Don't create circular transform chains
- Don't ignore transform lookup failures

## Key Takeaways

✅ **Transform trees** manage coordinate relationships
✅ **Static transforms** fixed, publishonce
✅ **Dynamic transforms** updated regularly
✅ **Lookup transforms** to find relative positions
✅ **Handle exceptions** when transforms unavailable

---

## Next Section

→ [Gazebo Simulation](./gazebo-simulation.md)
