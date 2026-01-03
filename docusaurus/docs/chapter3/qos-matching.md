---
id: chapter3-qos-matching
title: "QoS Matching Deep Dive"
sidebar_position: 3
description: "Master QoS policy matching, debugging mismatches, and edge cases in ROS 2 communication"
keywords: ["QoS", "matching", "debugging", "compatibility", "communication failures", "middleware"]
---

# QoS Matching Deep Dive

While Chapter 2 introduced QoS matching basics, this section explores the **complexities**, **edge cases**, and **debugging techniques** that will help you diagnose communication failures.

## The Matching Problem

You've created publisher and subscriber with what appears to be matching QoS:

```python
# Publisher
pub_qos = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE,
    depth=10,
    durability=DurabilityPolicy.VOLATILE
)
publisher = node.create_publisher(Float32, '/temperature', qos_profile=pub_qos)

# Subscriber
sub_qos = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE,
    depth=10,
    durability=DurabilityPolicy.VOLATILE
)
subscriber = node.create_subscription(Float32, '/temperature', callback, qos_profile=sub_qos)
```

Yet no messages flow. Why?

---

## The Complete Matching Rules

QoS matching is **stricter** than you might think. Here are the actual rules:

### Rule 1: Reliability Negotiation

```
Publisher           Subscriber          Result
RELIABLE      +     RELIABLE       → ✅ MATCH
RELIABLE      +     BEST_EFFORT    → ❌ MISMATCH
BEST_EFFORT   +     BEST_EFFORT    → ✅ MATCH
BEST_EFFORT   +     RELIABLE       → ❌ MISMATCH
```

**Key insight**: Subscriber can't "upgrade" publisher to reliable.

### Rule 2: Durability Negotiation

```
Publisher           Subscriber          Result
TRANSIENT     +     TRANSIENT      → ✅ MATCH
TRANSIENT     +     VOLATILE       → ✅ MATCH (subscriber gets all)
VOLATILE      +     VOLATILE       → ✅ MATCH
VOLATILE      +     TRANSIENT      → ❌ MISMATCH (publisher can't supply history)
```

**Key insight**: TRANSIENT can satisfy VOLATILE, but not vice versa.

### Rule 3: History Negotiation

```
Both KEEP_LAST(10):
├─ Publisher keeps 10
├─ Subscriber expects 10
└─ ✅ MATCH

Publisher KEEP_LAST(5), Subscriber KEEP_LAST(10):
├─ Publisher only has 5
├─ Subscriber gets 5 (fewer than expected, but OK)
└─ ✅ MATCH

Publisher KEEP_LAST(10), Subscriber KEEP_LAST(5):
├─ Publisher has more than needed
├─ Subscriber only takes 5
└─ ✅ MATCH
```

**Key insight**: History mismatch is usually OK (you get what's available).

### Rule 4: Lifespan & Deadline Negotiation

```
Lifespan negotiation:
├─ Shorter lifespan + longer expected → ❌ Data may expire
├─ Longer lifespan + shorter expected → ✅ OK (has headroom)

Deadline negotiation:
├─ Publisher slower than deadline → ❌ Deadline violated
├─ Publisher faster than deadline → ✅ OK (exceeds expectations)
```

---

## Common Mismatch Scenarios

### Scenario 1: Accidentally Mixed Executors

```python
# Publisher node (in separate process)
pub_qos = QoSProfile(reliability=ReliabilityPolicy.BEST_EFFORT)

# Subscriber node (in separate process)
sub_qos = QoSProfile(reliability=ReliabilityPolicy.RELIABLE)

# Result: ❌ MISMATCH
# Subscriber demanding reliability that publisher won't provide
```

**How to debug**:
```bash
ros2 topic info /temperature -v

# Output shows:
# Publisher count: 1
# Subscription count: 0  ← Subscriber not connected!
```

### Scenario 2: DDS Middleware Differences

Different DDS implementations have different matching behaviors:

```bash
# Using FastDDS (default)
export RMW_IMPLEMENTATION=rmw_fastdds_cpp
ros2 run my_package publisher &
ros2 run my_package subscriber

# Works fine ✅

# Switch to CycloneDDS
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
ros2 run my_package subscriber

# Same code, but now it fails! ❌
```

**Why?** Different implementations interpret QoS policies differently:
- FastDDS: More lenient on deadline mismatches
- CycloneDDS: Stricter on history limits
- Connext: More conservative on durability

### Scenario 3: Late Subscriber with Transient Local

```python
# Publisher publishes once, then waits
pub_qos = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
    depth=10
)

# Publisher: Send message at T=0
msg = Float32(data=25.5)
publisher.publish(msg)

# Subscriber connects at T=5 seconds
# Expected: Receives buffered message from T=0
# Actual: Nothing! ❌

# Why? DDS stores messages per DataWriter, but if no other
# subscribers are active, the buffer may not persist
```

---

## Advanced Matching: Interoperability

### When Different Nodes Use Different Implementations

```
┌─────────────────────────────────────────────────┐
│ System with Mixed RMW Implementations           │
├─────────────────────────────────────────────────┤
│                                                 │
│ Node A (FastDDS)      Node B (CycloneDDS)      │
│ ├─ Reliability: REL   ├─ Reliability: REL      │
│ ├─ Durability: VOL    ├─ Durability: VOL       │
│ └─ History: 10        └─ History: 10            │
│                                                 │
│ DDS Discovery:                                  │
│ ├─ FastDDS announces via multicast              │
│ ├─ CycloneDDS receives (different protocol)    │
│ └─ Interop layer handles translation           │
│                                                 │
│ Risk: Policy negotiation may fail silently      │
└─────────────────────────────────────────────────┘
```

### Practical Interoperability Test

```python
# Node 1: Using FastDDS
export RMW_IMPLEMENTATION=rmw_fastdds_cpp
ros2 run my_nodes publisher

# Node 2: Using CycloneDDS
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
ros2 run my_nodes subscriber

# Check if they communicate
ros2 topic list

# If /temperature not listed by subscriber, check:
ros2 node info /publisher_node
ros2 node info /subscriber_node
# Compare QoS columns
```

---

## Debugging QoS Mismatches

### Diagnostic 1: Check Topic Info

```bash
# In one terminal, run publisher
ros2 run demo publisher

# In another terminal, check topic
ros2 topic info /temperature -v

# Output should show:
# Type: std_msgs/msg/Float32
# Publisher count: 1
# Subscription count: N (should be > 0 if subscribers running)
# Node name: /publisher_name
# Endpoint type: PUBLISHER
#
# QoS profile:
#   Reliability: Reliable
#   History (Depth): 10
#   Durability: Volatile
#   Lifespan: Infinite
#   Deadline: Infinite
#   Live liness: Automatic

# If Subscription count is 0, subscribers aren't connecting
```

### Diagnostic 2: Use RQT for Visual Debugging

```bash
# Launch RQT graph to visualize connections
ros2 launch turtlesim multisim.launch.py &
rqt_graph

# You'll see:
# ├─ /turtlesim_1
# ├─ /turtlesim_2
# └─ No connections between them (despite same topic names!)
#
# Reason: ROS_NAMESPACE isolation or QoS mismatch
```

### Diagnostic 3: Custom QoS Diagnostic Node

```python
from rclpy.node import Node
from rclpy.qos import QoSProfile

class QoSDebugger(Node):
    def __init__(self):
        super().__init__('qos_debugger')

    def check_topics(self):
        """List all topics and their QoS profiles"""
        from pprint import pprint

        # Get all topics
        topics = self.get_topic_names_and_types()

        for topic_name, msg_types in topics:
            self.get_logger().info(f'\n=== Topic: {topic_name} ===')

            # For each message type, try subscribing to get QoS info
            for msg_type in msg_types:
                self.get_logger().info(f'  Type: {msg_type}')

                # Create subscription to inspect QoS
                try:
                    sub = self.create_subscription(
                        eval(msg_type),  # Dangerous in production!
                        topic_name,
                        lambda msg: None,
                        10  # Default QoS
                    )
                    self.get_logger().info(f'  Subscription created ✓')
                except Exception as e:
                    self.get_logger().warn(f'  Failed to subscribe: {e}')

def main():
    import rclpy
    rclpy.init()
    node = QoSDebugger()
    node.check_topics()
    rclpy.shutdown()
```

---

## Edge Cases and Gotchas

### Gotcha 1: Service QoS Doesn't Affect Topic QoS

```python
# This WRONG usage:
service = node.create_service(
    AddTwoInts,
    '/add',
    callback,
    qos_profile=QoSProfile(reliability=ReliabilityPolicy.BEST_EFFORT)
    # ❌ Services always use RELIABLE internally!
)

# Services are always RELIABLE regardless of QoS parameter
# The QoS profile is usually ignored for services
```

### Gotcha 2: Transient Local Doesn't Work Alone

```python
# Publisher with Transient Local
pub_qos = QoSProfile(
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
    depth=5
)

publisher = node.create_publisher(Float32, '/config', pub_qos)

# Publish message
msg = Float32(data=42)
publisher.publish(msg)

# Wait for subscriber to join
time.sleep(5)

# Subscriber connects now
sub_qos = QoSProfile(
    durability=DurabilityPolicy.TRANSIENT_LOCAL
)
subscriber = node.create_subscription(Float32, '/config', callback, sub_qos)

# Expected: Receives buffered message
# Actual: May not receive anything!
#
# Why? TRANSIENT_LOCAL is per-publisher.
# Message may not be in buffer if:
# - Publisher is already gone
# - Buffer flushed
# - Message too old (lifespan expired)
```

### Gotcha 3: Domain ID Filtering is Pre-QoS

```python
# Two nodes with different domain IDs
export ROS_DOMAIN_ID=0
ros2 run publisher &

export ROS_DOMAIN_ID=1
ros2 run subscriber &

# Result: Subscriber never sees publisher
# Reason: Domain filtering happens before QoS matching
# If on different domains, QoS is irrelevant
```

---

## Fixing Mismatches

### Fix 1: Audit Existing Code

```python
from rclpy.node import Node
from rclpy.qos import QoSProfile

class ConsistentQoSNode(Node):
    def __init__(self):
        super().__init__('consistent_node')

        # Use consistent QoS everywhere
        self.sensor_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            depth=10,
            durability=DurabilityPolicy.VOLATILE
        )

        # All sensor subscriptions use same QoS
        self.create_subscription(
            Float32, '/temperature', self.temp_callback, self.sensor_qos
        )
        self.create_subscription(
            Float32, '/humidity', self.humidity_callback, self.sensor_qos
        )

        # All sensor publishers use same QoS
        self.create_publisher(Float32, '/processed_temp', self.sensor_qos)
        self.create_publisher(Float32, '/processed_humidity', self.sensor_qos)
```

### Fix 2: Explicit Matching

```python
# Always match subscription to publisher
pub_node = PublisherNode()
pub_qos = pub_node.get_publisher_qos()  # Get from publisher

sub_qos = QoSProfile()
sub_qos.reliability = pub_qos.reliability
sub_qos.durability = pub_qos.durability
sub_qos.depth = pub_qos.depth
sub_qos.lifespan = pub_qos.lifespan

subscriber = node.create_subscription(
    Float32, '/temperature', callback, qos_profile=sub_qos
)
```

### Fix 3: Use Predefined Profiles

```python
from rclpy.qos import qos_profile_sensor_data

# All sensors use standard profile
sensor_pub = node.create_publisher(
    Image, '/camera', qos_profile=qos_profile_sensor_data
)

sensor_sub = node.create_subscription(
    Image, '/camera', callback, qos_profile=qos_profile_sensor_data
)

# Guaranteed to match!
```

---

## Best Practices

### ✅ DO

- **Print QoS on startup** to verify expectations
- **Use predefined profiles** when possible
- **Test with different RMW implementations**
- **Audit all pub/sub pairs** for consistency

```python
class DebugNode(Node):
    def __init__(self):
        super().__init__('debug_node')

        qos = qos_profile_sensor_data
        self.get_logger().info(f'Using QoS: {qos}')

        pub = self.create_publisher(Image, '/img', qos)
        sub = self.create_subscription(Image, '/img', self.cb, qos)

        self.get_logger().info(f'Publisher created')
        self.get_logger().info(f'Subscriber created')
```

### ❌ DON'T

- **Don't mix QoS policies** without explicit reason
- **Don't assume portability** across implementations
- **Don't ignore QoS errors** (they're usually silent)
- **Don't use TRANSIENT_LOCAL** for streaming data

---

## Key Takeaways

✅ **Reliability**: Subscriber can't upgrade publisher
✅ **Durability**: TRANSIENT can satisfy VOLATILE
✅ **History**: Mismatch usually OK (you get what exists)
✅ **Debugging**: Use `ros2 topic info -v` extensively
✅ **Portability**: Test across different RMW implementations

---

## Next Section

→ [Multi-Topic Subscriptions](./multi-topic-subscriptions.md)

Learn to synchronize multiple sensors despite different publish rates and latencies.

## References

- [ROS 2 QoS Matching](https://docs.ros.org/en/humble/Concepts/Intermediate/QoS-Policy-Matching-and-Best-Effort-Publishers-and-Subscribers.html)
- [DDS QoS Standard](https://www.omg.org/spec/DDS/)
- [ROS 2 Compatibility Matrix](https://docs.ros.org/en/humble/Concepts/Intermediate/Middleware.html)
