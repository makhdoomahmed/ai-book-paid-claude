---
id: chapter3-message-filtering
title: "Message Filtering"
sidebar_position: 2
description: "Implement content-based filtering to selectively process messages in ROS 2"
keywords: ["filtering", "predicates", "conditional", "message filters", "selective processing"]
---

# Message Filtering

**Message filtering** allows you to selectively process only the messages that matter, reducing computational load and improving system responsiveness.

## Why Filter Messages?

Consider a temperature sensor publishing at 100 Hz:

```
Scenario 1: No filtering
├─ Receive all 100 messages/second
├─ Process all (even duplicates, noise)
├─ Send alerts every second
└─ System: 100 callbacks/sec = high CPU usage

Scenario 2: With filtering
├─ Only process if temperature > threshold
├─ Receive 100 messages, process ~5
├─ Send alerts only when needed
└─ System: ~5 callbacks/sec = lower CPU usage
```

---

## Basic Conditional Processing

### Pattern 1: Check Inside Callback

Simplest approach - filter inside the callback function:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

class TemperatureFilter(Node):
    def __init__(self):
        super().__init__('temp_filter')
        self.subscription = self.create_subscription(
            Float32,
            '/temperature',
            self.callback,
            10
        )
        self.alert_count = 0

    def callback(self, msg):
        # Filter: only process if temperature > 30°C
        if msg.data > 30.0:
            self.alert_count += 1
            self.get_logger().warn(
                f'ALERT: Temperature {msg.data}°C (#{self.alert_count})'
            )

def main():
    rclpy.init()
    node = TemperatureFilter()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
```

**Advantages**:
- ✅ Simple, no external dependencies
- ✅ Flexible filtering logic
- ✅ Direct access to node context

**Disadvantages**:
- ❌ All messages still received (network overhead)
- ❌ Callback executes every time (even if filtered out)

---

## Advanced Filtering: Message Filters

The **message_filters** library enables sophisticated filtering patterns:

```bash
# Install message_filters
sudo apt-get install ros-humble-message-filters
```

### Pattern 2: Topic Filtering

Only process certain topic types:

```python
from message_filters import Subscriber
from sensor_msgs.msg import Image

class ImageFilter(Node):
    def __init__(self):
        super().__init__('image_filter')

        # Subscribe but don't immediately invoke callback
        self.image_sub = Subscriber(self, Image, '/camera/image')

        # Register callback only for messages that match condition
        self.image_sub.registerCallback(self.process_image)

    def process_image(self, msg):
        # Only called for messages that passed filter
        self.get_logger().info(
            f'Processing image: {msg.width}x{msg.height}'
        )
```

### Pattern 3: Predicate Filtering

Use predicates to create reusable filters:

```python
from message_filters import Subscriber
from std_msgs.msg import Float32

class ThresholdFilter(Node):
    def __init__(self):
        super().__init__('threshold_filter')

        self.subscription = Subscriber(self, Float32, '/sensor')

        # Create predicate: pass messages > 25.0
        self.predicate = lambda msg: msg.data > 25.0

        # Store last result for efficiency
        self.last_passed = False

    def callback(self, msg):
        # Check predicate before processing
        if self.predicate(msg):
            self.get_logger().info(f'Value: {msg.data}')

        self.subscription.registerCallback(self.callback)
```

---

## Complex Filtering Patterns

### Pattern 4: Field-Based Filtering

Filter composite messages by specific fields:

```python
from rclpy.node import Node
from geometry_msgs.msg import Twist

class VelocityFilter(Node):
    def __init__(self):
        super().__init__('velocity_filter')

        self.subscription = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.filter_velocity,
            10
        )

    def filter_velocity(self, msg):
        # Only process if moving forward (positive linear x)
        if msg.linear.x > 0.1:
            self.get_logger().info(
                f'Forward motion: {msg.linear.x:.2f} m/s'
            )

        # Only process if rotating (significant angular z)
        elif abs(msg.angular.z) > 0.1:
            self.get_logger().info(
                f'Rotation: {msg.angular.z:.2f} rad/s'
            )

        # Else: filtered out (no log output)
```

### Pattern 5: Stateful Filtering

Remember state across callbacks:

```python
from std_msgs.msg import Int32

class RangeFilter(Node):
    def __init__(self):
        super().__init__('range_filter')

        self.subscription = self.create_subscription(
            Int32,
            '/sensor_value',
            self.filter_with_state,
            10
        )

        self.last_value = None
        self.consecutive_high = 0
        self.HIGH_THRESHOLD = 100
        self.CONSECUTIVE_REQUIRED = 3

    def filter_with_state(self, msg):
        # Only trigger if value is HIGH for N consecutive messages
        if msg.data > self.HIGH_THRESHOLD:
            self.consecutive_high += 1

            if self.consecutive_high >= self.CONSECUTIVE_REQUIRED:
                self.get_logger().warn(
                    f'HIGH state detected ({self.consecutive_high} consecutive)'
                )
                # Reset counter
                self.consecutive_high = 0
        else:
            # Reset on low value
            self.consecutive_high = 0

        self.last_value = msg.data
```

### Pattern 6: Filtering by Timestamp

Only process recent messages:

```python
from builtin_interfaces.msg import Time
from rclpy.time import Time as ROS2Time
import time

class RecentMessageFilter(Node):
    def __init__(self):
        super().__init__('recent_filter')

        self.subscription = self.create_subscription(
            Float32,
            '/timestamped_data',
            self.filter_by_time,
            10
        )

        self.max_age_sec = 1.0  # Ignore messages older than 1 second

    def filter_by_time(self, msg):
        # Get current time
        now = self.get_clock().now()

        # Message timestamp (in nanoseconds)
        msg_time_ns = msg.header.stamp.sec * 1_000_000_000 + msg.header.stamp.nanosec
        now_ns = now.nanoseconds

        # Age in seconds
        age_sec = (now_ns - msg_time_ns) / 1_000_000_000.0

        if age_sec < self.max_age_sec:
            self.get_logger().info(f'Fresh: {msg.data} (age: {age_sec:.3f}s)')
        else:
            self.get_logger().debug(f'Stale: {msg.data} (age: {age_sec:.3f}s)')
```

---

## Filtering Common Message Types

### Filter Image Metadata

```python
from sensor_msgs.msg import Image

class ImageMetadataFilter(Node):
    def __init__(self):
        super().__init__('image_filter')

        self.subscription = self.create_subscription(
            Image,
            '/camera/image',
            self.filter_images,
            10
        )

        # Only process specific resolutions
        self.valid_widths = [640, 1280]
        self.valid_heights = [480, 720]

    def filter_images(self, msg):
        # Filter by resolution
        if msg.width in self.valid_widths and msg.height in self.valid_heights:
            self.get_logger().info(
                f'Valid image: {msg.width}x{msg.height} ({msg.encoding})'
            )
        else:
            self.get_logger().debug(
                f'Invalid resolution: {msg.width}x{msg.height}'
            )

        # Filter by encoding (quality check)
        if msg.encoding in ['rgb8', 'bgr8', 'mono8']:
            self.get_logger().debug('Supported encoding')
        else:
            self.get_logger().warn(f'Unsupported encoding: {msg.encoding}')
```

### Filter IMU Data

```python
from sensor_msgs.msg import Imu
import math

class IMUFilter(Node):
    def __init__(self):
        super().__init__('imu_filter')

        self.subscription = self.create_subscription(
            Imu,
            '/imu/data',
            self.filter_imu,
            10
        )

    def filter_imu(self, msg):
        # Get acceleration magnitude
        accel_x = msg.linear_acceleration.x
        accel_y = msg.linear_acceleration.y
        accel_z = msg.linear_acceleration.z

        accel_magnitude = math.sqrt(accel_x**2 + accel_y**2 + accel_z**2)
        gravity = 9.81

        # Only process if acceleration deviates from gravity
        deviation = abs(accel_magnitude - gravity)

        if deviation > 2.0:  # Significant motion detected
            self.get_logger().info(f'Motion detected: {accel_magnitude:.2f} m/s²')

        # Filter high angular velocity (fast rotation)
        angular_z = msg.angular_velocity.z
        if abs(angular_z) > 1.0:  # rad/s
            self.get_logger().warn(f'Fast rotation: {angular_z:.2f} rad/s')
```

---

## Performance Considerations

### Overhead Comparison

```
Approach 1: Check in callback (100 callbacks/sec)
├─ Network: 100 packets/sec received
├─ Processing: 100 callbacks invoked
├─ Filtering: ~95 discarded, ~5 processed
└─ CPU: High (wasted on filtered messages)

Approach 2: Filter at subscription level
├─ Network: 100 packets/sec received
├─ Processing: Only matched callbacks invoked (~5/sec)
├─ Filtering: Network/DDS layer handles
└─ CPU: Lower (unused messages dropped earlier)
```

### When to Use Each Approach

| Approach | Best For | Overhead |
|----------|----------|----------|
| **In-callback** | Simple conditions, rare filtering | Low |
| **Predicate filter** | Reusable logic, multiple subscribers | Medium |
| **Message filters** | Complex sync patterns | Medium-High |
| **Topic bridge** | Selectively relay topics | Low (external) |

---

## Best Practices

### ✅ DO

- **Filter early** - Reduce message processing ASAP
- **Use predicates** for reusable conditions
- **Log filtered counts** - Monitor what's being discarded
- **Test filters thoroughly** - Verify no data loss

```python
class FilteredSubscriber(Node):
    def __init__(self):
        super().__init__('filtered_sub')
        self.total_received = 0
        self.total_processed = 0

        self.create_subscription(Float32, '/sensor', self.callback, 10)

    def callback(self, msg):
        self.total_received += 1

        if self.should_process(msg):
            self.total_processed += 1

        # Periodically log statistics
        if self.total_received % 1000 == 0:
            ratio = self.total_processed / self.total_received * 100
            self.get_logger().info(
                f'Processed {ratio:.1f}% of messages '
                f'({self.total_processed}/{self.total_received})'
            )

    def should_process(self, msg):
        return msg.data > 25.0
```

### ❌ DON'T

- **Don't filter on missing data** - Can cause silent failures
- **Don't assume message order** - Filters may reorder
- **Don't filter network-critical data** - May mask problems
- **Don't create complex nested filters** - Becomes unmaintainable

---

## Key Takeaways

✅ **In-callback filtering**: Simple, immediate
✅ **Predicate patterns**: Reusable, composable
✅ **Stateful filtering**: Detect patterns over time
✅ **Field-based filtering**: Flexible composite message handling
✅ **Performance**: Filter early, measure impact

---

## Next Section

→ [QoS Matching Deep Dive](./qos-matching.md)

Understand why your publisher and subscriber don't always connect despite the same QoS settings.

## References

- [ROS 2 Message Filters](http://wiki.ros.org/message_filters)
- [ROS 2 Builtin Interfaces](https://github.com/ros2/rcl_interfaces/tree/master/builtin_interfaces)
- [Sensor Messages Documentation](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Interfaces.html)
