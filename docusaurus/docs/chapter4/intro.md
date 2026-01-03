---
id: chapter4-intro
title: "Chapter 4: Services & Actions (Request-Response)"
sidebar_position: 1
description: "Master ROS 2 request-response patterns: synchronous services and long-running actions"
keywords: ["services", "actions", "request-response", "RPC", "goal", "feedback", "result"]
---

# Chapter 4: Services & Actions (Request-Response)

Welcome to Chapter 4! While Chapters 2-3 focused on **asynchronous publish-subscribe**, this chapter explores **synchronous request-response patterns** that power critical commands, computations, and long-running operations in robotics.

## What You'll Learn

By completing Chapter 4, you will understand:

- ✅ **Service Basics**: Synchronous request-response communication
- ✅ **Service Definition**: Creating custom service types (.srv files)
- ✅ **Client-Server Implementation**: Building service clients and servers
- ✅ **Service Debugging**: Inspecting and testing services
- ✅ **Actions Deep Dive**: Long-running operations with feedback
- ✅ **Actions vs Services**: When to use each pattern
- ✅ **Control Messages**: Standard command message types

## Building on Chapter 2

```
Chapter 2: Basic Services
├─ "What is a service?"
├─ "Server responds to client request"
└─ "Client waits for response"

Chapter 4: Advanced Request-Response
├─ "How do I define custom services?"
├─ "Why does my service call timeout?"
├─ "What's the difference between services and actions?"
└─ "How do I handle long-running operations?"
```

---

## Real-World Scenarios

### Scenario 1: Autonomous Navigation Stack

```
Navigation Request-Response Flow:
┌──────────────────────────────────┐
│ Navigation Command Client        │
│ (e.g., web interface)            │
└────────────┬─────────────────────┘
             │
             │ Service Request:
             │ "Plan path to (x, y)"
             ▼
┌──────────────────────────────────┐
│ Path Planner Service             │
│ Computes trajectory              │
│ Returns: path, duration, success │
└────────────┬─────────────────────┘
             │
             │ Service Response:
             │ Path with waypoints
             ▼
┌──────────────────────────────────┐
│ Navigation Client receives path  │
│ Executes via pub/sub (/cmd_vel)  │
└──────────────────────────────────┘
```

### Scenario 2: Robotic Arm Control

```
Arm Service Pattern:
┌──────────────────────────────────┐
│ Motion Command Client            │
│ (e.g., pick-place request)       │
└────────────┬─────────────────────┘
             │
             │ Action Goal:
             │ "Pick object at pose"
             ▼
┌──────────────────────────────────┐
│ Arm Motion Controller (Action)   │
├──────────────────────────────────┤
│ Feedback (intermediate updates): │
│ • Joint position (10% done)      │
│ • Approaching object (50% done)  │
│ • Grasping object (90% done)     │
├──────────────────────────────────┤
│ Result (final):                  │
│ • Success: true/false            │
│ • Final gripper force            │
└────────────┬─────────────────────┘
             │
             ▼ Client receives updates + result
```

---

## Services vs Actions vs Topics

### Decision Matrix

| Need | Topics | Services | Actions |
|------|--------|----------|---------|
| **One-time computation** | ❌ | ✅ | ❌ |
| **Continuous data stream** | ✅ | ❌ | ❌ |
| **Long operation (>500ms)** | ❌ | ❌ | ✅ |
| **Need intermediate feedback** | ❌ | ❌ | ✅ |
| **Cancel ongoing operation** | ❌ | ❌ | ✅ |
| **Fire-and-forget** | ✅ | ❌ | ❌ |
| **Synchronous (blocking)** | ❌ | ✅ | ⚠️ |

### When to Use Each

**Topics** (Pub-Sub):
- Sensor data (camera, LiDAR, IMU)
- Status broadcasts
- High-frequency updates
- Loose coupling

**Services** (Request-Response):
- One-time queries
- Configuration changes
- Immediate response required
- Tight coupling acceptable

**Actions** (Goal-Oriented):
- Multi-second operations
- Need to monitor progress
- Cancellation possible
- Feedback during execution

---

## Chapter Structure

### 1. [Service Definition](./service-definition.md) (45 min)

Learn to define custom service types:

- Service file (.srv) syntax
- Request and response structures
- Built-in service types
- Custom message composition

```python
# my_package/srv/ComputePath.srv
geometry_msgs/PoseStamped start_pose
geometry_msgs/PoseStamped goal_pose
---
Path path
bool success
string message
```

### 2. [Client-Server Implementation](./client-server.md) (1 hour)

Build service servers and clients:

- Service server creation
- Handling requests
- Returning responses
- Error handling
- Timeouts and retries

```python
service = node.create_service(AddTwoInts, '/add', callback)
client = node.create_client(AddTwoInts, '/add')
future = client.call_async(request)
```

### 3. [Actions vs Services](./actions-vs-services.md) (45 min)

Deep dive into decision-making:

- When services are insufficient
- Long-running operation challenges
- Feedback and cancellation needs
- Real-world comparison examples

### 4. [Action Pattern](./action-pattern.md) (1.5 hours)

Master ROS 2 actions:

- Action definition (.action files)
- Goal, feedback, result structure
- Action server implementation
- Action client patterns
- Preemption and cancellation

```python
# my_package/action/NavigateToGoal.action
geometry_msgs/PoseStamped target_pose
---
Path planned_path
---
geometry_msgs/PoseStamped final_pose
bool success
```

### 5. [Control Messages](./control-messages.md) (45 min)

Standard command message types:

- Twist (velocity commands)
- JointTrajectory (motion planning)
- MoveIt planning requests
- Custom control messages

### 6. Lab 4 Exercises (1.5 hours)

**Coming next**: Hands-on labs implementing services, actions, and custom control interfaces.

---

## Key Differences from Chapter 2

Chapter 2 introduced basic services. Chapter 4 goes deeper:

| Aspect | Ch 2 | Ch 4 |
|--------|------|------|
| **Scope** | Basic concept | Advanced patterns |
| **Timeouts** | Simple await | Handling failures |
| **Long operations** | Not covered | Deep dive via actions |
| **Cancellation** | Not possible | Built into actions |
| **Custom types** | Simple example | Full service definition |
| **Error handling** | Not discussed | Comprehensive |

---

## Prerequisites

Before Chapter 4, ensure you have:

- ✅ Chapter 1 completed (ROS 2 setup)
- ✅ Chapter 2 completed (basic services/QoS)
- ✅ Chapter 3 completed (advanced pub/sub)
- ✅ Lab 2 completed (hands-on node exercises)
- ✅ Familiar with message types and struct definitions

---

## Why Services and Actions Matter

### For Performance

```
Robot picking object from shelf:

Option 1: Publish /pick_request, listen for /pick_result
├─ Risk: Miss response (network issues, timing)
├─ Risk: Don't know if pick failed
└─ Result: Dropped objects, failures

Option 2: Call service /pick_object
├─ Synchronous: Guaranteed response
├─ Timeout: Know when operation fails
└─ Result: Reliable control

Option 3: Send action goal (best for long operations)
├─ Feedback: "Arm moving" → "Grasping" → "Success"
├─ Cancel: Can abort if obstacle detected
└─ Result: Full visibility and control
```

### For Reliability

```
Critical operations MUST be synchronous:
├─ Emergency stop command
├─ Safety-critical trajectory
├─ Gripper force measurement
└─ Must know: Did it work? Did it fail?

Services guarantee:
✓ Request delivered
✓ Server processed request
✓ Response returned (or timeout)
✗ No guessing
```

---

## Learning Path

**Recommended approach:**

1. **Read** Service Definition first (understand .srv syntax)
2. **Study** Client-Server Implementation (write basic code)
3. **Decide** Actions vs Services (understand tradeoffs)
4. **Deep Dive** Action Pattern (implement long operations)
5. **Reference** Control Messages (common patterns)
6. **Practice** Lab 4 Exercises (hands-on implementation)

**Time estimate:**
- Reading: 2-3 hours
- Code experiments: 2-3 hours
- Hands-on labs: 1.5-2 hours
- Total: 6-8 hours

---

## Key Takeaways (After Chapter 4)

After completing this chapter, you should be able to:

- ❓ What's the difference between services and actions?
- ❓ How do I define a custom service type?
- ❓ Why would my service call timeout?
- ❓ How do I handle long-running operations with feedback?
- ❓ When should I allow operation cancellation?
- ❓ How do I compose complex request/response structures?

---

## Tools and Libraries

This chapter uses:

- **rclpy** (Python ROS 2 client library)
- **rclpy.action** (action client/server)
- **geometry_msgs** (standard pose/velocity messages)
- **sensor_msgs** (sensor feedback)
- **Custom .srv and .action files** (domain-specific types)

---

## Next Steps

Ready to dive in? Start with:

**→ [Section 1: Service Definition](./service-definition.md)**

Learn to define custom service types and understand the .srv file format.

## References

- [ROS 2 Services Documentation](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Services.html)
- [ROS 2 Actions Documentation](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Actions.html)
- [ROS 2 Client Libraries](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Client-Libraries.html)
- [ROS 2 Interfaces](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Interfaces.html)
