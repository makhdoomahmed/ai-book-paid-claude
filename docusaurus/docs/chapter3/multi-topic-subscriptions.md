---
id: chapter3-multi-topic-subscriptions
title: "Multi-Topic Subscriptions"
sidebar_position: 4
description: "Master sensor synchronization and multi-topic message handling in ROS 2"
keywords: ["multi-topic", "synchronization", "sensor fusion", "message filters", "time synchronization", "message queues"]
---

# Multi-Topic Subscriptions

**Real robots don't use single sensors.** A typical system might have cameras, LiDAR, IMU, and GPS all publishing at different rates. This section teaches you how to safely combine data from multiple topics.

## The Multi-Sensor Problem

```
Autonomous Robot Sensors:
├─ LiDAR scan: 25 Hz (40ms per message)
├─ Camera frame: 30 Hz (33ms per message)
├─ IMU sample: 200 Hz (5ms per message)
└─ GPS fix: 1 Hz (1000ms per message)

Fuse at time T=1500ms?
├─ LiDAR: Most recent is T=1500ms ✓
├─ Camera: Most recent is T=1483ms (17ms old)
├─ IMU: Most recent is T=1500ms ✓
└─ GPS: Last received T=1000ms (500ms old!) ✗

Problem: Data is from different times!
```

---

## Naive Approach: Separate Subscriptions

### The Wrong Way

```python
from rclpy.node import Node
from sensor_msgs.msg import Image, Imu

class NaiveFusion(Node):
    def __init__(self):
        super().__init__('naive_fusion')

        self.latest_image = None
        self.latest_imu = None

        self.create_subscription(Image, '/camera/image', self.image_cb, 10)
        self.create_subscription(Imu, '/imu/data', self.imu_cb, 10)

    def image_cb(self, msg):
        self.latest_image = msg

    def imu_cb(self, msg):
        self.latest_imu = msg

        # ❌ WRONG: IMU arrived, process with "latest" image
        if self.latest_image is not None:
            self.process_fusion(self.latest_image, self.latest_imu)

    def process_fusion(self, image, imu):
        # Images are old and potentially out-of-sync
        # Result: Inaccurate fusion!
        pass
```

**Problems**:
- Image and IMU timestamps don't match
- May process same image multiple times
- No guarantee of temporal correspondence
- Race conditions possible

---

## Synchronized Approach: Message Filters

### Exact Synchronization

Use message_filters to ensure exact time alignment:

```python
import message_filters
from rclpy.node import Node
from sensor_msgs.msg import Image, Imu

class ExactSyncFusion(Node):
    def __init__(self):
        super().__init__('exact_sync_fusion')

        # Subscribe to topics but don't invoke callback yet
        image_sub = message_filters.Subscriber(self, Image, '/camera/image')
        imu_sub = message_filters.Subscriber(self, Imu, '/imu/data')

        # Synchronize: Only call callback when BOTH have messages with same timestamp
        sync = message_filters.TimeSynchronizer(
            [image_sub, imu_sub],
            queue_size=10  # Keep last 10 messages
        )

        sync.registerCallback(self.fusion_callback)

    def fusion_callback(self, image, imu):
        # Guaranteed: image and imu have same timestamp!
        self.get_logger().info(
            f'Fused: Image {image.header.stamp} with IMU {imu.header.stamp}'
        )
        self.process(image, imu)

    def process(self, image, imu):
        # Safe fusion with synchronized data
        pass

def main():
    import rclpy
    rclpy.init()
    node = ExactSyncFusion()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
```

**Requirements**:
- Messages must have identical timestamps
- Messages must be stamped (have header.stamp)
- Both topics must have messages available

### Approximate Time Synchronization

When exact matching is impossible, use approximate sync:

```python
import message_filters

class ApproximateSyncFusion(Node):
    def __init__(self):
        super().__init__('approx_sync_fusion')

        image_sub = message_filters.Subscriber(self, Image, '/camera/image')
        imu_sub = message_filters.Subscriber(self, Imu, '/imu/data')

        # Approximate: Messages within 100ms are considered synchronized
        sync = message_filters.ApproximateTimeSynchronizer(
            [image_sub, imu_sub],
            queue_size=10,
            slop=0.1  # 100ms tolerance
        )

        sync.registerCallback(self.fusion_callback)

    def fusion_callback(self, image, imu):
        # image.header.stamp and imu.header.stamp differ by ≤ 100ms
        time_diff = abs(
            image.header.stamp.sec - imu.header.stamp.sec
        )

        self.get_logger().info(
            f'Synced (diff: {time_diff*1000:.1f}ms)'
        )
        self.process(image, imu)
```

**Advantages**:
- ✅ Tolerates slight timing differences
- ✅ Better for real networks (jitter, late packets)
- ✅ Works with different update rates

**Disadvantages**:
- ❌ May miss correlations (messages slightly out of sync)
- ❌ Delayed callback (waits for both messages)

---

## Advanced Patterns

### Pattern 1: Multi-Sensor Fusion (3+ sensors)

```python
class MultiSensorFusion(Node):
    def __init__(self):
        super().__init__('multi_sensor')

        # Three independent sensors
        camera_sub = message_filters.Subscriber(self, Image, '/camera')
        lidar_sub = message_filters.Subscriber(self, LaserScan, '/scan')
        imu_sub = message_filters.Subscriber(self, Imu, '/imu')

        # Synchronize all three
        sync = message_filters.ApproximateTimeSynchronizer(
            [camera_sub, lidar_sub, imu_sub],
            queue_size=5,
            slop=0.2  # 200ms tolerance for all
        )

        sync.registerCallback(self.fusion_callback)

    def fusion_callback(self, camera, lidar, imu):
        # All three synchronized!
        self.process_three_sensor_fusion(camera, lidar, imu)
```

### Pattern 2: Selective Multi-Topic Subscription

Subscribe to multiple topics but only process matching ones:

```python
class SelectiveSubscription(Node):
    def __init__(self):
        super().__init__('selective_sub')

        # Subscribe to multiple camera streams
        self.cameras = {}

        for cam_id in [0, 1, 2]:  # 3 cameras
            topic = f'/camera_{cam_id}/image'
            sub = self.create_subscription(
                Image, topic, self.camera_callback, 10
            )
            self.cameras[cam_id] = {'sub': sub, 'latest': None}

    def camera_callback(self, msg):
        # Extract camera ID from message metadata
        # (Requires custom header, or match by topic)
        pass
```

### Pattern 3: Conditional Message Filtering with Multiple Topics

```python
class ConditionalMultiFilter(Node):
    def __init__(self):
        super().__init__('conditional_filter')

        # Only fuse if both conditions met
        self.gps_valid = False
        self.lidar_initialized = False

        self.create_subscription(NavSatFix, '/gps', self.gps_cb, 10)
        self.create_subscription(LaserScan, '/scan', self.lidar_cb, 10)

    def gps_cb(self, msg):
        # Only consider if GPS has good signal
        if msg.status.status > 0:  # >= 0 means valid
            self.gps_valid = True
        else:
            self.gps_valid = False

    def lidar_cb(self, msg):
        if not self.lidar_initialized:
            self.get_logger().info('LiDAR initialized')
            self.lidar_initialized = True

        # Only fuse if both sources valid
        if self.gps_valid and self.lidar_initialized:
            self.fuse_localization(msg)
```

---

## Synchronization Patterns

### Queue Depth Management

```python
class QueueManagement(Node):
    def __init__(self):
        super().__init__('queue_mgmt')

        # Small queue: Fresh but may drop synchronized data
        sync_fast = message_filters.ApproximateTimeSynchronizer(
            [sub1, sub2],
            queue_size=2,  # Small = responsive but lossy
            slop=0.05
        )

        # Large queue: Keep data longer but may delay
        sync_slow = message_filters.ApproximateTimeSynchronizer(
            [sub3, sub4],
            queue_size=50,  # Large = keep more but delayed
            slop=0.2
        )
```

**Queue depth tradeoff**:
```
Small queue (2-5):
├─ Latency: Low
├─ Data loss: High
└─ Use: Real-time control

Large queue (20-100):
├─ Latency: Higher
├─ Data loss: Low
└─ Use: Data logging, non-real-time
```

### Time Synchronization: Wall Clock vs Message Time

```python
class TimingModes(Node):
    def __init__(self):
        super().__init__('timing_modes')

        # Option 1: Use message timestamps (preferred)
        # Works if all nodes have synchronized clocks
        self.use_header_timestamps()

        # Option 2: Use ROS 2 clock (wall clock)
        # May differ if clocks not synchronized
        self.use_ros_clock()

    def use_header_timestamps(self):
        """Synchronize by message header.stamp (sensor timestamps)"""
        # All messages must have header.stamp set correctly
        # Requires synchronized hardware clocks on sensors

        sync = message_filters.TimeSynchronizer(
            [sub1, sub2],
            queue_size=10
        )

    def use_ros_clock(self):
        """Synchronize by ROS 2 system clock"""
        # Works even if sensors have unsynchronized clocks
        # Less accurate but more robust

        now = self.get_clock().now()
        # Compare received message timestamps to now
```

---

## Handling Message Ordering

### Problem: Out-of-Order Delivery

```
Expected arrival: LiDAR, then Camera, then IMU
Actual arrival:   LiDAR, IMU, Camera (Camera late!)

Without ordering logic:
├─ T=100ms: LiDAR arrives → Queue it
├─ T=102ms: IMU arrives → Try to sync (LiDAR + IMU)
├─ T=150ms: Camera arrives → Try to sync (now have 3!)
└─ Result: May miss LiDAR+Camera pair

With ordering/buffering:
├─ T=100ms: LiDAR arrives → Buffer
├─ T=102ms: IMU arrives → Buffer
├─ T=150ms: Camera arrives → Now sync all three correctly
```

### Solution: Message Buffering

```python
class BufferedFusion(Node):
    def __init__(self):
        super().__init__('buffered_fusion')

        # Use larger queue to handle out-of-order delivery
        self.sync = message_filters.ApproximateTimeSynchronizer(
            [lidar_sub, camera_sub, imu_sub],
            queue_size=50,  # Large buffer for out-of-order
            slop=0.5  # 500ms tolerance
        )

        self.sync.registerCallback(self.fusion_callback)

    def fusion_callback(self, lidar, camera, imu):
        # By time message arrives, all three are synchronized
        # even if they arrived out of order
        pass
```

---

## Common Patterns by Use Case

### Autonomous Vehicle

```python
class AVFusion(Node):
    def __init__(self):
        super().__init__('av_fusion')

        # Time-critical fusion
        # High tolerance for slight timing differences
        sync = message_filters.ApproximateTimeSynchronizer(
            [
                message_filters.Subscriber(self, Image, '/camera/front'),
                message_filters.Subscriber(self, LaserScan, '/lidar/scan'),
                message_filters.Subscriber(self, Imu, '/imu'),
                message_filters.Subscriber(self, NavSatFix, '/gps')
            ],
            queue_size=10,
            slop=0.2  # 200ms tolerance
        )

        sync.registerCallback(self.perception_callback)
```

### Industrial Robot

```python
class RobotArmFusion(Node):
    def __init__(self):
        super().__init__('robot_arm')

        # Exact synchronization required
        # LiDAR (for collision detection) must match exact joint state
        sync = message_filters.TimeSynchronizer(
            [
                message_filters.Subscriber(self, LaserScan, '/sensor/lidar'),
                message_filters.Subscriber(self, JointState, '/joint_states')
            ],
            queue_size=5  # Small queue for responsiveness
        )

        sync.registerCallback(self.control_callback)
```

### Mobile Manipulation

```python
class MobileManip(Node):
    def __init__(self):
        super().__init__('mobile_manip')

        # Approximate sync with reasonable tolerance
        sync = message_filters.ApproximateTimeSynchronizer(
            [
                message_filters.Subscriber(self, Odometry, '/odom'),
                message_filters.Subscriber(self, Image, '/camera/rgb'),
                message_filters.Subscriber(self, LaserScan, '/scan'),
                message_filters.Subscriber(self, JointState, '/joint_states')
            ],
            queue_size=20,
            slop=0.1  # 100ms tolerance
        )

        sync.registerCallback(self.integrated_callback)
```

---

## Best Practices

### ✅ DO

- **Always use synchronization** for related data
- **Choose appropriate slop** based on use case
- **Buffer messages** to handle out-of-order delivery
- **Log synchronization misses** for debugging

```python
class BestPracticesFusion(Node):
    def __init__(self):
        super().__init__('best_practices')

        self.sync_stats = {'synced': 0, 'missed': 0}

        sync = message_filters.ApproximateTimeSynchronizer(
            [sub1, sub2, sub3],
            queue_size=20,
            slop=0.15
        )

        sync.registerCallback(self.fusion_callback)

    def fusion_callback(self, msg1, msg2, msg3):
        self.sync_stats['synced'] += 1

        if self.sync_stats['synced'] % 100 == 0:
            self.get_logger().info(
                f'Sync rate: {self.sync_stats["synced"]}/{self.sync_stats["synced"]+self.sync_stats["missed"]}'
            )
```

### ❌ DON'T

- **Don't mix synchronized and unsynchronized** topics
- **Don't assume message order** from multiple topics
- **Don't use tiny queue depths** (queue_size < 2)
- **Don't ignore synchronization failures** silently

---

## Key Takeaways

✅ **Exact sync**: Timestamps must match exactly
✅ **Approximate sync**: Allows ±slop tolerance
✅ **Queue depth**: Tradeoff between latency and data loss
✅ **Ordering**: Buffer handles out-of-order delivery
✅ **Use case dependent**: Choose based on requirements

---

## Next Section

→ [Latency Optimization](./latency-optimization.md)

Measure and optimize system latency for real-time performance.

## References

- [message_filters Package](http://wiki.ros.org/message_filters)
- [ROS 2 Sensor Synchronization](https://docs.ros.org/en/humble/How-To-Guides/Synchronizing-sensors-using-approximate-time-policy.html)
- [Real-Time Performance](https://docs.ros.org/en/humble/Guides/Real-time-programming.html)
