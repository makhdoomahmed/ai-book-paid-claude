---
id: chapter2-intro
title: "Chapter 2: ROS 2 Architecture"
sidebar_position: 1
description: "Understand ROS 2 architecture: nodes, topics, services, middleware, and communication patterns"
keywords: ["architecture", "nodes", "topics", "services", "DDS", "middleware", "QoS"]
---

# Chapter 2: ROS 2 Architecture

Welcome to Chapter 2! Now that you have ROS 2 installed and verified, it's time to understand **how ROS 2 works internally**. This chapter explores the architectural foundations that make ROS 2 a powerful robotics framework.

## What You'll Learn

By completing Chapter 2, you will understand:

- ✅ **ROS 2 Core Concepts**: Nodes, topics, services, and actions
- ✅ **Communication Patterns**: Publisher-subscriber and client-server models
- ✅ **Middleware Layer**: DDS (Data Distribution Service) and message passing
- ✅ **Quality of Service (QoS)**: How to configure reliability and latency
- ✅ **Threading Model**: Executors and concurrent processing
- ✅ **System Architecture**: How all components work together

## Building Blocks of ROS 2

ROS 2 is built on several key concepts that work together:

```
Application Layer
    │
    ├── Nodes (executables that perform tasks)
    ├── Topics (async pub/sub messaging)
    ├── Services (sync request/response)
    └── Actions (long-running async tasks)
    │
Middleware Layer (DDS)
    │
    ├── Publishers/Subscribers
    ├── Quality of Service (QoS)
    ├── Message Serialization
    └── Network Discovery
    │
Transport Layer
    │
    └── UDP/TCP over Ethernet, Serial, etc.
```

## Chapter Structure

This chapter is organized into 5 core sections:

### 1. [Nodes, Topics & Services](./nodes-topics-services.md) (1 hour)
Explore the fundamental communication patterns in ROS 2:
- What are nodes and how to create them
- Publisher-subscriber pattern via topics
- Synchronous request-response with services
- Practical examples in Python

### 2. [Middleware & DDS](./middleware-dds.md) (1 hour)
Understand the middleware layer that powers ROS 2:
- What is DDS (Data Distribution Service)
- How ROS 2 uses DDS for communication
- Message serialization and deserialization
- Network topology and discovery

### 3. [QoS Policies](./qos-policies.md) (1.5 hours)
Master Quality of Service settings:
- Reliability (best-effort vs reliable)
- Durability (transient vs persistent)
- History (keep-last vs keep-all)
- Deadline and lifespan settings
- QoS matching rules

### 4. [Executors & Threading](./executors-threading.md) (1 hour)
Learn about concurrent processing in ROS 2:
- Single-threaded executor
- Multi-threaded executor
- Callback groups
- Thread-safe programming patterns

### 5. Lab 2: Architecture Concepts (1 hour)
Apply what you've learned with hands-on exercises

**Total Chapter Time**: ~5-6 hours including lab

## Key Differences from ROS 1

If you're familiar with ROS 1, here are the major architectural changes in ROS 2:

| Aspect | ROS 1 | ROS 2 |
|--------|-------|-------|
| **Middleware** | Custom pub/sub | DDS (standard) |
| **Messages** | rosmsg format | ROS message definition language |
| **Discovery** | Master node | Distributed discovery |
| **Quality of Service** | Limited | Rich QoS profiles |
| **Threading** | Limited control | Flexible executors |
| **Type Safety** | Runtime checking | Strong typing |
| **Lifecycle** | Simple state | Managed lifecycle nodes |

## Architecture Diagram

Here's how ROS 2 components interact:

```
┌─────────────────────────────────────────────────────┐
│                 Application Layer                    │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ │
│  │   Node A    │  │   Node B    │  │   Node C    │ │
│  │ (Publisher) │  │ (Subscriber)│  │  (Service)  │ │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘ │
└─────────┼──────────────────┼──────────────────┼─────┘
          │                  │                  │
┌─────────┴──────────────────┴──────────────────┴─────┐
│              Middleware (DDS)                        │
│  ┌────────────────────────────────────────────────┐ │
│  │  Topic: /sensor_data                           │ │
│  │  Message Type: std_msgs/msg/Float32            │ │
│  │  QoS: Reliable, Keep-Last(10)                  │ │
│  └────────────────────────────────────────────────┘ │
└──────────────────────┬───────────────────────────────┘
                       │
┌──────────────────────┴────────────────────────────────┐
│           Transport Layer                             │
│  ┌─────────────┬──────────────────┬────────────────┐  │
│  │   Ethernet  │   WiFi           │   Serial Port  │  │
│  └─────────────┴──────────────────┴────────────────┘  │
└──────────────────────────────────────────────────────┘
```

## Prerequisites

Before starting Chapter 2, ensure:

- ✅ Chapter 1 completed (Ubuntu, ROS 2, workspace setup)
- ✅ Lab 1 passed (installation verification)
- ✅ Comfortable with Linux terminal
- ✅ Basic Python knowledge helpful (but not required)

## Learning Approach

**Recommended Path**:
1. **Read** each section overview
2. **Study** the concepts and diagrams
3. **Review** code examples
4. **Try** the hands-on exercises
5. **Experiment** with variations

**Time Commitment**:
- Reading: 2-3 hours
- Code examples: 1-2 hours
- Exercises: 1-2 hours
- Total: 5-6 hours

## Key Takeaways

After Chapter 2, you should be able to answer:

- ❓ What is a node and how does it differ from a process?
- ❓ How do topics enable loose coupling between nodes?
- ❓ What problems do services solve that topics can't?
- ❓ Why does ROS 2 use DDS as middleware?
- ❓ How do QoS policies affect system behavior?
- ❓ What's the difference between single and multi-threaded executors?

## Visualization: Message Flow

Here's how data flows through ROS 2:

```
Sensor (e.g., camera) → Node A (Publisher)
                            │
                    [Topic /image_raw]
                            ↓
                    Middleware (DDS)
                            ↓
           ┌────────────────┼────────────────┐
           ↓                ↓                ↓
        Node B          Node C           Node D
      (Subscriber)    (Subscriber)     (Subscriber)
           │                │                │
        Process A       Process B       Process C
           │                │                │
        Output A        Output B        Output C
```

All subscribers receive the same message **independently** and **asynchronously**.

## Next Steps

Ready to dive in? Start with:

**→ [Section 1: Nodes, Topics & Services](./nodes-topics-services.md)**

This section introduces the fundamental communication patterns you'll use in every ROS 2 application.

## References

- [ROS 2 Design and Architecture](https://design.ros2.org/)
- [ROS 2 Concepts](https://docs.ros.org/en/humble/Concepts.html)
- [ROS 2 Best Practices](https://docs.ros.org/en/humble/The-ROS2-Project/Contributing/Code-Style-Guide.html)
- [DDS Standard Documentation](https://www.omg.org/spec/DDS/)
