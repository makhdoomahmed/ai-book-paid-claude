---
id: chapter3-latency-optimization
title: "Latency Optimization"
sidebar_position: 5
description: "Measure, profile, and optimize ROS 2 system latency for real-time performance"
keywords: ["latency", "performance", "optimization", "profiling", "zero-copy", "real-time", "throughput"]
---

# Latency Optimization

**Latency** is the delay from when data is published to when it's processed. In robotics, milliseconds matter. This section teaches you to measure, profile, and optimize latency throughout your ROS 2 system.

## Latency Sources

Every ROS 2 message incurs delays at multiple stages:

```
Total System Latency
│
├─ Sensor acquisition latency (camera exposure, IMU sample)
│  └─ Typical: 1-10ms
│
├─ Application processing latency
│  ├─ Network serialization: 1-5ms
│  ├─ DDS transmission: 0.5-2ms
│  ├─ Receiver deserialization: 1-5ms
│  └─ Subscription callback queuing: 0.1-1ms
│
├─ Callback execution latency
│  └─ Depends on your code: 1-100ms
│
└─ Total: 5-120ms depending on optimization
```

### Real-World Latency Budget

```
Autonomous vehicle (100ms total budget):
├─ Camera exposure: 10ms
├─ Serialization: 2ms
├─ Network: 3ms
├─ Deserialization: 2ms
├─ Algorithm processing: 70ms
├─ Motor command serialization: 1ms
└─ ────────────────
   Total: 88ms ✓ (within budget)

If algorithm takes 100ms instead:
└─ ────────────────
   Total: 116ms ✗ (exceeds budget!)
```

---

## Measuring Latency

### Method 1: Timestamp-Based Measurement

```python
from rclpy.node import Node
from std_msgs.msg import Float32
import time

class LatencyMeasurer(Node):
    def __init__(self):
        super().__init__('latency_measurer')

        self.measurements = []

        self.create_subscription(
            Float32,
            '/sensor_data',
            self.measure_latency,
            10
        )

    def measure_latency(self, msg):
        # Get current time in nanoseconds
        now_ns = self.get_clock().now().nanoseconds

        # Message timestamp (if stamped)
        if hasattr(msg, 'header'):
            msg_ns = (
                msg.header.stamp.sec * 1_000_000_000 +
                msg.header.stamp.nanosec
            )
        else:
            return  # Can't measure unstamped messages

        # Calculate latency
        latency_ms = (now_ns - msg_ns) / 1_000_000.0

        self.measurements.append(latency_ms)

        # Log statistics every 100 messages
        if len(self.measurements) % 100 == 0:
            avg = sum(self.measurements) / len(self.measurements)
            min_lat = min(self.measurements)
            max_lat = max(self.measurements)

            self.get_logger().info(
                f'Latency - Avg: {avg:.2f}ms, Min: {min_lat:.2f}ms, Max: {max_lat:.2f}ms'
            )
```

### Method 2: Intra-Process Latency (Zero-Copy)

```python
class ZeroCopyLatencyTest(Node):
    def __init__(self):
        super().__init__('zero_copy_test')

        # Intra-process communication is ~1000x faster
        # No serialization, direct memory sharing
        from rclpy.context import Context

        self.create_publisher(
            Image,
            '/camera/image',
            qos_profile=10
        )

        self.create_subscription(
            Image,
            '/camera/image',
            self.callback,
            10
        )

    def callback(self, msg):
        # Direct memory access, no deserialization overhead
        # Latency: < 0.1ms
        pass
```

### Method 3: ROS 2 Profiling Tools

```bash
# Use ROS 2 built-in profiling
export ROS_DEBUG_LEVEL=DEBUG

# Run with tracing enabled
ros2 run my_package node --ros-args --log-level debug

# Use ros2_tracing for detailed timing
sudo apt install ros-humble-ros2-tracing
ros2 trace /your_workspace /path/to/session

# Analyze trace file
python3 plot_trace.py /path/to/session
```

---

## Optimization Techniques

### Optimization 1: Intra-Process Communication

Zero-copy communication for nodes in same process:

```python
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from std_msgs.msg import Image

class OptimizedSystem:
    def __init__(self):
        # Create nodes
        self.camera_node = CameraPublisher()
        self.processor_node = ImageProcessor()

        # Key: Use intra-process communicator
        self.executor = SingleThreadedExecutor()
        self.executor.add_node(self.camera_node)
        self.executor.add_node(self.processor_node)

        # Latency: <1ms (direct memory)
```

**Performance impact**:
```
Inter-process (serialization): 5-10ms
Intra-process (zero-copy):     0.1-0.5ms
Improvement: 50-100x faster!
```

### Optimization 2: Subscription Queue Depth

```python
class QueueDepthOptimization(Node):
    def __init__(self):
        super().__init__('queue_opt')

        # Small queue: Fresh data, low latency
        self.create_subscription(
            Image,
            '/camera',
            self.process_latest,
            qos_profile=10  # Default depth=10
        )

        # Drop old messages if subscriber lags
        # New message arrives while old one still queued
        # → Old message dropped, fresh one processed immediately
```

**Queue depth impact**:
```
Queue depth=1:   Always get freshest data
                 Latency: minimal (~1ms overhead)

Queue depth=100: Buffer many messages
                 Latency: worse (processes stale data)
                 But less data loss on spike
```

### Optimization 3: Message Filters with Buffering

```python
class OptimizedFusion(Node):
    def __init__(self):
        super().__init__('opt_fusion')

        # Small queue + tight sync = fast
        sync = message_filters.ApproximateTimeSynchronizer(
            [sub1, sub2],
            queue_size=2,   # Very small
            slop=0.01       # Tight 10ms tolerance
        )

        sync.registerCallback(self.fast_fusion)

    def fast_fusion(self, msg1, msg2):
        # Callback fires immediately when both available
        # Latency: ~10-20ms
        pass
```

### Optimization 4: Executor Selection

```python
# Single-threaded executor
# Best for sequential processing, minimal context switching
executor = SingleThreadedExecutor()
# Latency: Low but throughput limited

# Multi-threaded executor
# Best for parallel processing, handles blocking
executor = MultiThreadedExecutor(num_threads=4)
# Latency: Variable (depends on threading overhead)

# Best practice: Choose based on workload
```

---

## Performance Profiling

### Complete Latency Audit

```python
class LatencyAudit(Node):
    def __init__(self):
        super().__init__('latency_audit')

        self.create_subscription(
            Image,
            '/sensor/image',
            self.audit_full_pipeline,
            10
        )

        self.start_time = self.get_clock().now()

    def audit_full_pipeline(self, msg):
        now_ns = self.get_clock().now().nanoseconds

        # 1. Message age (sensor to app)
        msg_ns = msg.header.stamp.sec * 1_000_000_000 + msg.header.stamp.nanosec
        age_ms = (now_ns - msg_ns) / 1_000_000.0

        # 2. Processing time
        start = time.time()
        self.process(msg)
        process_ms = (time.time() - start) * 1000

        # 3. Total system latency
        total_ms = age_ms + process_ms

        # Report
        if total_ms > 100:  # Alert if exceeds budget
            self.get_logger().warn(
                f'HIGH LATENCY: Age={age_ms:.1f}ms, '
                f'Process={process_ms:.1f}ms, Total={total_ms:.1f}ms'
            )

    def process(self, msg):
        # Your application logic
        pass
```

---

## Real-Time Best Practices

### ✅ DO

- **Profile before optimizing** - Measure to find real bottleneck
- **Use intra-process** for components in same process
- **Keep buffers small** if latency is critical
- **Profile repeatedly** - Latency changes with workload

### ❌ DON'T

- **Don't over-optimize** - 99% of code doesn't need it
- **Don't sacrifice clarity** for microseconds
- **Don't assume serialization is fast** (it's not!)
- **Don't ignore real-time constraints** in design phase

---

## Common Latency Bottlenecks

### Bottleneck 1: Serialization

```
Raw data in memory: 50 bytes
Serialize to CDR: 5ms
Network transmission: 3ms
Deserialize: 5ms
Total: 13ms

Solution: Intra-process or pre-serialize if repeated
```

### Bottleneck 2: Callback Processing

```
Callback does:
├─ Image processing: 50ms ✓ (expected)
├─ Disk I/O: 200ms ✗ (killer!)
├─ Network call: 100ms ✗ (killer!)
└─ Database query: 50ms ✗ (unnecessary)

Solution: Move I/O to separate thread/node
```

### Bottleneck 3: Message Filtering

```
Without filtering:
├─ 1000 Hz sensor data
├─ 100 callbacks/sec filtered
└─ Process 100x unnecessary data

With filtering:
├─ 1000 Hz sensor data
├─ 10 callbacks/sec (filter at subscription)
└─ 90% less CPU usage
```

---

## Latency Optimization Checklist

| Optimization | Impact | Difficulty |
|---|---|---|
| **Intra-process communication** | 10-50x | Low |
| **Small queue depth** | 2-5x | Low |
| **Remove I/O from callbacks** | 10-100x | Medium |
| **Approximate sync instead exact** | 2-3x | Medium |
| **Use message filters properly** | 3-10x | Medium |
| **Real-time threads (advanced)** | 2-10x | High |

**Recommended path**:
1. Measure current latency
2. Profile to find bottleneck
3. Apply intra-process communication
4. Optimize queue depths
5. Move blocking I/O out of callbacks
6. Use approximate sync
7. Consider real-time scheduling (if needed)

---

## Key Takeaways

✅ **Measure first** - Profile to find real bottlenecks
✅ **Intra-process is fast** - 100x improvement possible
✅ **Queue depth matters** - Small queues = fresh data
✅ **Serialization costs** - Avoid if possible
✅ **Non-blocking is essential** - Move I/O to separate context
✅ **Test with real data** - Profiling with dummy data misleads

---

## Next Section

→ [Sensor Messages](./sensor-messages.md)

Learn to work with standard ROS 2 sensor message types.

## References

- [ROS 2 Real-Time Performance](https://docs.ros.org/en/humble/Guides/Real-time-programming.html)
- [ROS 2 Composition (Intra-Process)](https://docs.ros.org/en/humble/Concepts/Intermediate/About-ROS2-Composition.html)
- [DDS Performance Tuning](https://fast-dds.docs.eprosima.com/en/latest/fastddsgen/performance/)
