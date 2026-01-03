---
id: chapter2-qos-policies
title: "QoS Policies"
sidebar_position: 4
description: "Master Quality of Service settings that control reliability, latency, and network behavior in ROS 2"
keywords: ["QoS", "quality of service", "reliability", "durability", "history", "deadline", "lifespan"]
---

# QoS Policies

**Quality of Service (QoS)** policies configure how ROS 2 delivers messages. They control trade-offs between reliability, latency, bandwidth, and resource usage. Understanding QoS is essential for building robust distributed systems.

## What is QoS?

QoS policies define the **communication contract** between publishers and subscribers:
- How hard should the middleware try to deliver messages?
- How long should messages be kept?
- What's acceptable latency?
- How much history should be maintained?

```
Publisher                 DDS Middleware              Subscriber
   │                            │                           │
   ├─→ "Publish message"         │                           │
   │   with QoS settings        │                           │
   │                    [QoS Policy evaluation]             │
   │                      ├─ Reliability?                   │
   │                      ├─ Keep history?                  │
   │                      ├─ Durability?                    │
   │                      └─ Deadline met?                  │
   │                            │                           │
   │                            ├─→ Compatible? ────────────┤
   │                            │   Yes: Deliver            │
   │                            │   No: Mismatch error       │
```

## Why QoS Matters

Different ROS 2 applications have different needs:

| Scenario | Reliability Need | Latency | History | Example |
|----------|---|---|---|---|
| **Sensor streaming** | Best-effort | Low | Keep-last(1) | LiDAR at 100 Hz |
| **Critical commands** | Reliable | Medium | Keep-last(10) | Robot emergency stop |
| **Parameter updates** | Reliable | High | Keep-all | Configuration changes |
| **Log messages** | Best-effort | High | Keep-last(1) | Diagnostic logs |

## The Six QoS Policies

ROS 2 supports six configurable QoS policies:

```
┌──────────────────────────────────────┐
│       QoS Policy                     │
├──────────────────────────────────────┤
│ 1. Reliability                       │
│    - Best-effort or Reliable        │
│                                      │
│ 2. Durability                        │
│    - Volatile or Transient Local    │
│                                      │
│ 3. History                           │
│    - Keep-last(N) or Keep-all       │
│                                      │
│ 4. Lifespan                          │
│    - Message validity duration       │
│                                      │
│ 5. Deadline                          │
│    - Required publish frequency      │
│                                      │
│ 6. Liveliness                        │
│    - Participant liveness assertion  │
└──────────────────────────────────────┘
```

---

## 1. Reliability Policy

Controls whether DDS tries to guarantee message delivery.

### Best-Effort (Default)

- **Behavior**: Send message once, don't retry if lost
- **Use case**: High-frequency sensor data
- **Latency**: Lowest
- **Network overhead**: Minimal
- **Guarantee**: No guarantee of delivery

```python
from rclpy.qos import QoSProfile, ReliabilityPolicy

# Best-effort QoS (default)
qos_profile = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    depth=10  # Keep last 10 messages
)

publisher = node.create_publisher(
    Float32,
    '/sensor_data',
    qos_profile=qos_profile
)
```

**Example**: Camera feed at 30 Hz
- If one frame is lost, next frame arrives quickly
- Loss of 1 frame out of 30 is acceptable

### Reliable

- **Behavior**: Retry delivery until successful or timeout
- **Use case**: Critical commands, configuration
- **Latency**: Higher (due to acknowledgments)
- **Network overhead**: Higher (acks, retries)
- **Guarantee**: Messages will be delivered

```python
from rclpy.qos import ReliabilityPolicy

# Reliable QoS
qos_profile = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE,
    depth=10
)

service_client = node.create_client(
    MoveRobot,
    '/move_robot',
    qos_profile=qos_profile
)
```

**Example**: Emergency stop command
- MUST reach the robot
- Acceptable to wait 100ms for confirmation
- Retry on network packet loss

### Comparison

| Aspect | Best-Effort | Reliable |
|--------|---|---|
| **Delivery** | No guarantee | Guaranteed (unless timeout) |
| **Latency** | Low | Higher |
| **Bandwidth** | Lower | Higher |
| **Use case** | Sensors | Commands, critical data |
| **Default** | ✅ | ❌ |

---

## 2. Durability Policy

Controls whether messages are available to **late subscribers** (nodes that join after publication).

### Volatile (Default)

- **Behavior**: Message only available to current subscribers
- **Use case**: Continuous streams
- **Memory**: No memory overhead
- **Late subscribers**: Don't receive past messages

```python
from rclpy.qos import DurabilityPolicy

qos_profile = QoSProfile(
    durability=DurabilityPolicy.VOLATILE,
    depth=10
)

# Subscriber starting AFTER publisher sent messages
# will NOT see those past messages
```

### Transient Local

- **Behavior**: Keep messages in memory for late subscribers
- **Use case**: Configuration, slow-changing state
- **Memory**: Stores messages in buffer
- **Late subscribers**: Receive buffered messages

```python
from rclpy.qos import DurabilityPolicy

qos_profile = QoSProfile(
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
    depth=20  # Keep last 20 messages for late subscribers
)

# Robot configuration publisher
config_publisher = node.create_publisher(
    RobotConfig,
    '/robot/config',
    qos_profile=qos_profile
)

# Late subscriber (starts after initial publish)
# will receive the buffered configuration messages
```

### Example Scenario

```
Timeline:
T=0   Publisher publishes: msg_1
      ├─ Volatile: Subscriber must be ready BEFORE T=0
      └─ Transient Local: Late subscriber can join at T=10s and see msg_1

T=5   Subscriber 1 connects (has seen msg_1)

T=10  Subscriber 2 connects (late joiner)
      ├─ Volatile: misses msg_1 (no messages available)
      └─ Transient Local: receives msg_1 from buffer
```

---

## 3. History Policy

Controls how many past messages are retained.

### Keep-Last (Default)

```python
from rclpy.qos import HistoryPolicy

qos_profile = QoSProfile(
    history=HistoryPolicy.KEEP_LAST,
    depth=10  # Keep only last 10 messages
)

# Memory-efficient for continuous data
sensor_publisher = node.create_publisher(
    LaserScan,
    '/scan',
    qos_profile=qos_profile
)
```

**Memory usage**: Bounded (max `depth` messages)
**Best for**: Real-time streaming (sensor data)

### Keep-All

```python
qos_profile = QoSProfile(
    history=HistoryPolicy.KEEP_ALL,
    depth=0  # Depth ignored; keep ALL messages
)

# For critical records that must not be lost
event_publisher = node.create_publisher(
    Event,
    '/system_events',
    qos_profile=qos_profile
)
```

**Memory usage**: Unbounded (WARNING: can exhaust memory)
**Best for**: Critical logging, auditing (not typical ROS 2)

### Comparison

| Aspect | Keep-Last | Keep-All |
|--------|---|---|
| **Memory** | Bounded | Unbounded ⚠️ |
| **Recent data** | ✅ | ✅ |
| **Historical data** | Limited | Full history |
| **Typical use** | Sensors, images | Logging (rare) |

---

## 4. Deadline Policy

Specifies how frequently a message **must** be published.

```python
from rclpy.qos import QoSProfile
from datetime import timedelta

qos_profile = QoSProfile(
    deadline=timedelta(milliseconds=100)
    # Message must be published at least every 100ms
)

# High-frequency control loop
qos_profile = QoSProfile(
    deadline=timedelta(milliseconds=10)  # 100 Hz
)

control_publisher = node.create_publisher(
    MotorCommand,
    '/motor_cmd',
    qos_profile=qos_profile
)
```

**Use case**: Real-time control systems
- Motor commands must arrive every 10ms (100 Hz control rate)
- If no message arrives for 10ms, controller detects stale data

---

## 5. Lifespan Policy

Specifies how long a message is **valid** before it's considered stale.

```python
from datetime import timedelta

qos_profile = QoSProfile(
    lifespan=timedelta(seconds=5)
    # Message is only valid for 5 seconds after publication
)

# GPS location (valid for 5 seconds)
gps_publisher = node.create_publisher(
    GPSPosition,
    '/gps',
    qos_profile=qos_profile
)

# Subscriber receives old message:
# - If received within 5s: message is used
# - If received after 5s: message is discarded (too stale)
```

**Use case**: Position/state data that becomes invalid
- GPS position outdated after 5 seconds
- Battery voltage measured 1 minute ago is unreliable

---

## QoS Matching and Compatibility

**Critical rule**: Publisher and subscriber QoS policies must **match** for communication.

### Matching Rules

```
Publisher                    Subscriber
Reliability=RELIABLE    +    Reliability=BEST_EFFORT  → ❌ NO MATCH
Reliability=RELIABLE    +    Reliability=RELIABLE     → ✅ MATCH
Reliability=BEST_EFFORT +    Reliability=BEST_EFFORT  → ✅ MATCH
Reliability=BEST_EFFORT +    Reliability=RELIABLE     → ❌ NO MATCH

Durability=TRANSIENT +       Durability=VOLATILE      → ✅ OK (subscriber less strict)
Durability=VOLATILE  +       Durability=TRANSIENT     → ❌ NO MATCH
```

**Key rule**: Subscriber can only **accept** or **reject** publisher QoS
- Subscriber cannot **override** publisher settings
- If subscriber requests RELIABLE, publisher MUST be RELIABLE
- If subscriber accepts BEST_EFFORT, publisher can be BEST_EFFORT

### Practical Example

```python
# Publisher: Best-effort sensor stream
pub_qos = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    depth=1
)

# Subscriber 1: Accepts best-effort ✅ WORKS
sub_qos_1 = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    depth=1
)

# Subscriber 2: Requires reliable ❌ FAILS (publisher is best-effort)
sub_qos_2 = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE,
    depth=1
)

# Solution: Publisher must be RELIABLE for both to work
pub_qos_reliable = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE,
    depth=10
)
```

---

## Predefined QoS Profiles

ROS 2 provides standard profiles for common scenarios:

```python
from rclpy.qos import qos_profile_sensor_data
from rclpy.qos import qos_profile_default
from rclpy.qos import qos_profile_services_default
from rclpy.qos import qos_profile_action_status_default

# Sensor data (best-effort, low latency)
publisher = node.create_publisher(
    LaserScan,
    '/scan',
    qos_profile=qos_profile_sensor_data
    # Best-effort, keep-last(5), volatile
)

# Default (reliable, keep-last(10))
subscriber = node.create_subscription(
    String,
    '/topic',
    callback,
    qos_profile=qos_profile_default
)

# Services (always reliable)
service = node.create_service(
    SetBool,
    '/my_service',
    callback,
    qos_profile=qos_profile_services_default
)

# Action status (reliable)
action_server = ActionServer(
    node,
    FibonacciAction,
    'fibonacci',
    execute_callback,
    action_server_get_result_handler,
    qos_profile_action_status_default
)
```

### Profile Comparison

| Profile | Reliability | History | Durability | Use Case |
|---------|---|---|---|---|
| **sensor_data** | Best-effort | Keep-last(5) | Volatile | Sensor streams |
| **default** | Reliable | Keep-last(10) | Volatile | General topics |
| **services_default** | Reliable | Keep-last(1) | Volatile | Service calls |
| **action_status_default** | Reliable | Keep-last(1) | Volatile | Action feedback |

---

## Best Practices

### ✅ DO

- **Match publisher and subscriber QoS** carefully
- **Use predefined profiles** when applicable
- **Start with sensor_data for high-frequency data**
- **Use reliable for commands and state changes**
- **Monitor QoS mismatches** during development:
  ```bash
  ros2 topic echo /topic --no-arr  # Shows QoS info
  ```

### ❌ DON'T

- **Don't use KEEP_ALL** unless you have specific memory bounds
- **Don't mix RELIABLE publishers with BEST_EFFORT subscribers**
- **Don't ignore QoS mismatches** (causes silent failures)
- **Don't assume "default" works** for your use case

---

## Debugging QoS Issues

### Check Topic QoS

```bash
# Show active QoS settings
ros2 topic info /my_topic

# Output includes:
# QoS profile:
#   Reliability: RMW_QOS_POLICY_RELIABILITY_RELIABLE
#   History (Depth): 10
#   Durability: RMW_QOS_POLICY_DURABILITY_VOLATILE
```

### Detect QoS Mismatches

```python
# If publisher and subscriber don't connect, check:
ros2 topic list
# If topic not listed, likely QoS mismatch

# Verify with:
ros2 node info /publisher_node
ros2 node info /subscriber_node
# Compare QoS policy columns
```

---

## Key Takeaways

✅ **Reliability**: Best-effort for sensors, Reliable for commands
✅ **Durability**: Use Transient Local for state, Volatile for streams
✅ **History**: Keep-last for memory efficiency, Keep-all only when bounded
✅ **QoS Matching**: Publisher and subscriber policies must align
✅ **Predefined Profiles**: Use them; they're designed for common patterns
✅ **Monitor**: Check QoS settings during integration

---

## Next Section

→ [Executors & Threading](./executors-threading.md)

Learn about concurrent processing models and how ROS 2 executes callbacks.

## References

- [ROS 2 QoS Policies Documentation](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Quality-of-Service-Settings.html)
- [ROS 2 QoS Policy Matching Rules](https://docs.ros.org/en/humble/Concepts/Intermediate/QoS-Policy-Matching-and-Best-Effort-Publishers-and-Subscribers.html)
- [OMG DDS QoS Standard](https://www.omg.org/spec/DDS/)
- [ROS 2 RMW Implementation](https://docs.ros.org/en/humble/Concepts/Intermediate/Middleware.html)
