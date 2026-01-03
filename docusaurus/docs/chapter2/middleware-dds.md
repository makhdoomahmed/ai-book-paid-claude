---
id: chapter2-middleware-dds
title: "Middleware & DDS"
sidebar_position: 3
description: "Understand DDS (Data Distribution Service) middleware that powers ROS 2 communication"
keywords: ["DDS", "middleware", "communication", "serialization", "discovery", "network"]
---

# Middleware & DDS

This section explains the **middleware layer** that enables ROS 2's distributed communication. Understanding DDS is key to understanding why ROS 2 works the way it does.

## What is DDS?

**DDS (Data Distribution Service)** is an **industry standard middleware** for real-time data distribution. It's:
- Published by the Object Management Group (OMG)
- Used in aerospace, defense, automotive, robotics
- Language and platform agnostic
- Designed for distributed systems over networks

### Why ROS 2 Uses DDS

ROS 1 used a custom middleware built around a central master node. ROS 2 switched to DDS because:

| Reason | Benefit |
|--------|---------|
| **Standard** | Not proprietary; multiple implementations available |
| **Distributed** | No single point of failure (no master node required) |
| **QoS Support** | Rich configuration options for reliability/performance |
| **Network Aware** | Built-in discovery, serialization, network optimization |
| **Mature** | Battle-tested in aerospace and defense |

### ROS 2 Architecture with DDS

```
┌──────────────────────────────────────────┐
│        ROS 2 Application Layer            │
│  (Nodes, Topics, Services, Actions)      │
└──────────────┬───────────────────────────┘
               │
┌──────────────▼───────────────────────────┐
│        ROS 2 Client Library (rclcpp)      │
│  (Abstract API for node creation)         │
└──────────────┬───────────────────────────┘
               │
┌──────────────▼───────────────────────────┐
│  DDS Middleware Layer                     │
│  • Publishers/Subscribers                 │
│  • Quality of Service                     │
│  • Message Serialization                  │
│  • Network Discovery                      │
└──────────────┬───────────────────────────┘
               │
┌──────────────▼───────────────────────────┐
│  DDS Implementation (FastDDS by default)  │
│  • Network Transport (UDP, TCP, shared mem)|
│  • Discovery Protocol                     │
│  • Message Encoding (CDR)                 │
└──────────────────────────────────────────┘
```

## DDS Communication Flow

Here's how a message flows through DDS:

```
Application Layer
      │
      └─→ Message Object (Python dict, C++ struct)
                │
                ▼
DDS Serialization
      │
      └─→ Binary Format (CDR encoding)
                │
                ▼
DDS Network Transport
      │
      └─→ UDP/TCP packets over Ethernet
                │
                ▼
Remote System
      │
      └─→ UDP/TCP packets received
                │
                ▼
DDS Deserialization
      │
      └─→ Binary Format decoded
                │
                ▼
DDS Subscriber
      │
      └─→ Message Object recreated
                │
                ▼
Application Callback
      │
      └─→ User code processes message
```

## Key DDS Concepts

### 1. Topic

In DDS, a **topic** is:
- A named channel for data exchange
- Identified by unique name (e.g., `/sensor/temperature`)
- Associated with a message type
- Has Quality of Service settings

### 2. Publisher

A **publisher** writes data to a topic:
```python
publisher = node.create_publisher(
    Float32,          # Message type
    '/temperature',   # Topic name
    qos_profile_=10   # QoS settings
)

# Publish message
msg = Float32()
msg.data = 25.5
publisher.publish(msg)
```

### 3. Subscriber

A **subscriber** reads data from a topic:
```python
def callback(msg):
    print(f"Received: {msg.data}")

subscriber = node.create_subscription(
    Float32,              # Message type
    '/temperature',       # Topic name
    callback,             # Callback function
    qos_profile_=10       # QoS settings
)
```

### 4. Discovery

DDS uses **automatic discovery**:
- No central master node needed
- Publishers and subscribers find each other automatically
- Uses multicast or peer-to-peer discovery protocols

```
Publisher (Node A)
    │
    ├─→ Announces: "I publish /temperature"
    │
    ▼
DDS Discovery Protocol (Multicast)
    │
    ┌─────────────────────┐
    │                     │
    ▼                     ▼
Subscriber (Node B)   Subscriber (Node C)
    │                     │
    └─→ "I found it!"      └─→ "I found it!"

Result: All nodes connected automatically
```

## Message Serialization

### CDR (Common Data Representation)

DDS uses **CDR** to encode messages as binary:

**Advantages**:
- Compact (small message size)
- Fast (minimal CPU overhead)
- Language-agnostic
- Deterministic (same data always encodes same way)

**Example: Temperature Message**

Python object:
```python
msg = Float32()
msg.data = 25.5
```

CDR binary encoding (hexadecimal):
```
00 00 00 41 (4 bytes representing 25.5 in IEEE 754)
```

Transmitted over network as 4 bytes instead of a string like "25.5" (which would be much larger).

### Message Type Definition

ROS 2 messages are defined in `.msg` files:

**std_msgs/Float32.msg**:
```
float32 data
```

**Example custom message** (geometry_msgs/Twist.msg):
```
Vector3 linear
Vector3 angular
```

Where Vector3 is:
```
float64 x
float64 y
float64 z
```

## Network Topology

### Local Communication

When all nodes run on same machine, DDS can use **shared memory**:
- Faster than network (no serialization needed)
- Direct memory access
- Automatic optimization

```
Node A ──[shared memory]── Node B
(same machine, same process)
```

### Distributed Communication

When nodes run on different machines:

```
Machine 1                    Ethernet Network          Machine 2
┌──────────────┐                    │                ┌──────────────┐
│ Publisher    │────UDP/TCP packets ┼─────UDP/TCP───│ Subscriber   │
│ (Node A)     │      serialized    │    packets    │ (Node B)     │
└──────────────┘     messages       │   deserialize └──────────────┘
                                     │
                              Multicast
                            (discovery)
```

## DDS Implementations

ROS 2 supports multiple DDS implementations:

| Implementation | By | Features |
|---|---|---|
| **FastDDS** | eProsima | Default, fast, open-source |
| **CycloneDDS** | Eclipse | Compact, efficient |
| **Connext DDS** | RTI | Enterprise, industrial |

**Switch implementations:**
```bash
# Default (FastDDS)
ros2 run ...

# Use CycloneDDS
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
ros2 run ...

# Use Connext
export RMW_IMPLEMENTATION=rmw_connext_cpp
ros2 run ...
```

All implementations provide same ROS 2 API - just different backends.

## Network Debugging

### Check Discovered Nodes

```bash
# See all nodes in DDS domain
ros2 node list

# Get detailed info
ros2 node info /node_name
```

### Monitor Network Traffic

```bash
# Show topics being published
ros2 topic list -v

# Show topic bandwidth
ros2 topic bw /topic_name

# Inspect raw messages
ros2 topic echo /topic_name
```

### Domain Isolation

By default, ROS 2 nodes are in **Domain 0**:
```bash
# Set domain ID for isolation
export ROS_DOMAIN_ID=42

# Nodes with different domain IDs won't communicate
export ROS_DOMAIN_ID=99
ros2 run ...  # Can't see Domain 42 nodes
```

Use cases:
- Multiple robot teams on same network
- Simulation vs. hardware separation
- System isolation for testing

## DDS vs ROS Topics

| Aspect | DDS Concept | ROS 2 Layer |
|--------|---|---|
| **Publisher** | DDS DataWriter | `create_publisher()` |
| **Subscriber** | DDS DataReader | `create_subscription()` |
| **Topic** | DDS Topic | Topic name (string) |
| **Message** | DDS Sample | ROS message (idl definition) |
| **QoS** | DDS QosPolicy | `qos_profile` parameter |

ROS 2 is essentially a **thin wrapper around DDS**, providing easier API while leveraging DDS power.

## Key Takeaways

✅ DDS is the **network foundation** of ROS 2
✅ **Automatic discovery** enables zero-configuration networks
✅ **Multiple implementations** available but same ROS 2 API
✅ **CDR serialization** ensures fast, compact messages
✅ **Domain isolation** enables multi-system networks

---

## Next Section

→ [QoS Policies](./qos-policies.md)

Master the Quality of Service settings that control reliability and performance.

## References

- [DDS Standard (OMG)](https://www.omg.org/spec/DDS/)
- [ROS 2 RMW Documentation](https://docs.ros.org/en/humble/Concepts/Intermediate/Middleware.html)
- [FastDDS Documentation](https://fast-dds.docs.eprosima.com/)
- [ROS 2 Message Types](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Interfaces.html)
