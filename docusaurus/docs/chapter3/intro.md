---
id: chapter3-intro
title: "Chapter 3: Publisher-Subscriber Pattern Deep Dive"
sidebar_position: 1
description: "Master advanced publisher-subscriber patterns, message filtering, multi-topic synchronization, and latency optimization in ROS 2"
keywords: ["pub-sub", "publisher", "subscriber", "patterns", "filtering", "synchronization", "latency", "sensor messages"]
---

# Chapter 3: Publisher-Subscriber Pattern Deep Dive

Welcome to Chapter 3! While Chapter 2 introduced the **basics** of pub/sub communication, this chapter explores **advanced patterns** that power real-world robotics applications.

## What You'll Learn

By completing Chapter 3, you will understand:

- ✅ **Advanced Pub-Sub Patterns**: Message filtering, conditional subscriptions, topic namespacing
- ✅ **Message Filtering**: Content-based filtering, conditional logic, predicate functions
- ✅ **QoS Matching Complexities**: Edge cases, mismatches, debugging communication failures
- ✅ **Latency Optimization**: Profiling, optimization techniques, zero-copy strategies
- ✅ **Multi-Topic Synchronization**: Message filters, time synchronization, handling out-of-order messages
- ✅ **Sensor Message Types**: Image, PointCloud, IMU, LaserScan, and composition patterns

## Building on Chapter 2

```
Chapter 2: Basics
├─ "How do nodes communicate?"
├─ "Publisher sends message to topic"
└─ "Subscriber receives and calls callback"

Chapter 3: Advanced Patterns
├─ "How do I filter unwanted messages?"
├─ "How do I synchronize multiple sensors?"
├─ "Why is my system slow?"
└─ "How do I handle complex sensor data?"
```

---

## Real-World Scenarios

### Scenario 1: Autonomous Robot Navigation

```
┌──────────────────────────────────────┐
│      Autonomous Robot System         │
├──────────────────────────────────────┤
│                                      │
│  Multiple Sensors (100+ Hz)          │
│  ├─ LiDAR: /scan (25 Hz)            │
│  ├─ Camera: /image_raw (30 Hz)      │
│  ├─ IMU: /imu/data (200 Hz)         │
│  └─ GPS: /fix (1 Hz, unreliable)    │
│                                      │
│  Navigation Stack                    │
│  ├─ Fuse: Sync 3 sensors            │
│  ├─ Filter: Only valid GPS points   │
│  ├─ Process: LiDAR + camera fusion  │
│  └─ Output: /cmd_vel (5-20 Hz)      │
│                                      │
│  Challenges:                         │
│  ✓ Different rates → sync needed    │
│  ✓ Varying latency → buffering      │
│  ✓ Bad data → filtering required    │
│  ✓ High throughput → optimization   │
└──────────────────────────────────────┘
```

### Scenario 2: Industrial Robot Arm

```
Robot Arm Controller
├─ Joint State Publisher (100 Hz)
│  └─ 6 joint positions, velocities, efforts
│
├─ Vision System (30 Hz)
│  └─ Process, detect, align objects
│
├─ Force/Torque Sensor (1000 Hz)
│  └─ Real-time compliance feedback
│
└─ Challenges:
   ✓ Extreme latency sensitivity
   ✓ Synchronize fast and slow signals
   ✓ Filter noise from F/T sensor
   ✓ Zero-copy for image processing
```

---

## Chapter Structure

### 1. [Message Filtering](./message-filtering.md) (45 min)

Learn to selectively process messages:

- Filter by field value (e.g., "only temperature > 30°C")
- Conditional callbacks (e.g., "only when battery low")
- Custom filter predicates
- Message filtering library (rclpy_message_filters)

```python
from rclpy_message_filters import Predicate

# Only process if temperature exceeds threshold
filter = Predicate(
    lambda msg: msg.data > 30.0,
    Float32,
    '/temperature'
)
```

### 2. [QoS Matching Deep Dive](./qos-matching.md) (45 min)

Advanced QoS concepts and troubleshooting:

- QoS policy negotiation and conflicts
- Debugging QoS mismatches
- Edge cases and surprising behaviors
- Middleware-specific quirks

### 3. [Multi-Topic Subscriptions](./multi-topic-subscriptions.md) (1 hour)

Synchronize and process multiple sensors:

- Message filters and subscribers
- Approximate time synchronization
- Exact time synchronization
- Handling out-of-order delivery

```python
from message_filters import TimeSynchronizer

# Sync camera and LiDAR (±100ms tolerance)
ts = TimeSynchronizer([image_sub, scan_sub], queue_size=10)
ts.registerCallback(fused_callback)
```

### 4. [Latency Optimization](./latency-optimization.md) (1 hour)

Build high-performance pub/sub systems:

- Latency sources and measurement
- Zero-copy intra-process communication
- Subscription buffer tuning
- Real-time best practices

### 5. [Sensor Message Types](./sensor-messages.md) (1 hour)

Work with ROS 2 sensor message standards:

- Image messages (compressed and raw)
- PointCloud messages (2D/3D point clouds)
- IMU messages (inertial measurement data)
- LaserScan messages
- Odometry and TwistStamped

```python
from sensor_msgs.msg import Image, PointCloud2, Imu

# Process different sensor types
publisher_img = node.create_publisher(Image, '/camera/image', 10)
publisher_cloud = node.create_publisher(PointCloud2, '/lidar/points', 10)
publisher_imu = node.create_publisher(Imu, '/imu/data', 10)
```

### 6. Lab 3 Exercises (1.5 hours)

**Coming next**: Hands-on labs implementing filtering, synchronization, and sensor processing.

---

## Prerequisites

Before Chapter 3, ensure you have:

- ✅ Chapter 1 completed (ROS 2 setup)
- ✅ Chapter 2 completed (basic pub/sub, QoS, executors)
- ✅ Lab 2 completed (hands-on node/topic/service exercises)
- ✅ Comfortable with Python and threading concepts

---

## Why Advanced Patterns Matter

### Performance Matters in Robotics

```
Real-time system requirements:
- Autonomous driving: <100ms sensor-to-action
- Industrial robot: <50ms control loop
- Drone: <20ms attitude control
- Humanoid: <10ms motor command

Each optimization compounds:
- Message filter: +2ms overhead
- Serialization: +5ms overhead
- Network latency: +10ms uncertainty

Total: 17ms (80% of budget!) before physics simulation
```

### Data Volume is Massive

```
Typical robot produces:
- Camera (640×480, 30 fps): 30 MB/s
- LiDAR (100k points, 10 Hz): 40 MB/s
- IMU (1000 Hz, 6D): 0.1 MB/s
- ──────────────────────────────
- Total: 70+ MB/s flowing through system

Without optimization → memory overflow → crashes
```

### Synchronization is Complex

```
Sensors arrive at different times:
  LiDAR scan completed: T=100ms
  Camera frame captured: T=105ms ← already 5ms old!
  IMU sample: T=102ms ← mixed in

Fuse at T=105ms?
├─ LiDAR: current (0ms stale)
├─ Camera: current (0ms stale)
└─ IMU: slightly old (3ms stale) ← Problem!

Must align timestamps and queue intelligently
```

---

## Learning Path

**Recommended approach:**

1. **Read** the introductions for context
2. **Study** code examples (copy and understand)
3. **Try** the hands-on exercises
4. **Experiment** with variations (change parameters, observe results)
5. **Debug** using provided tools and commands

**Time estimate:**
- Reading: 3-4 hours
- Code experiments: 2-3 hours
- Hands-on labs: 1.5-2 hours
- Total: 6-9 hours

---

## Key Takeaways (After Chapter 3)

After completing this chapter, you should be able to:

- ❓ How can I reduce message throughput to only relevant data?
- ❓ Why aren't my publisher and subscriber connecting despite same QoS?
- ❓ How do I synchronize measurements from multiple sensors?
- ❓ What's the latency bottleneck in my ROS 2 system?
- ❓ How do I interpret and work with sensor messages?
- ❓ How can I optimize pub/sub for real-time performance?

---

## Tools and Libraries

This chapter uses:

- **rclpy** (Python ROS 2 client library)
- **message_filters** (multi-sensor synchronization)
- **sensor_msgs** (standard sensor message types)
- **std_msgs** (primitive message types)
- **Profiling tools**: rqt, Wireshark (network analysis)

---

## Next Steps

Ready to dive deeper? Start with:

**→ [Section 1: Message Filtering](./message-filtering.md)**

Learn to selectively process messages based on content and conditions.

## References

- [ROS 2 Publishers and Subscribers](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Topic.html)
- [message_filters Library](http://wiki.ros.org/message_filters)
- [ROS 2 Sensor Messages](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Interfaces.html)
- [Real-Time Performance](https://docs.ros.org/en/humble/Guides/Real-time-programming.html)
- [ROS 2 Intra-Process Communication](https://docs.ros.org/en/humble/Concepts/Intermediate/About-ROS2-Composition.html)
