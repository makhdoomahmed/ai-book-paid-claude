---
id: lab4-overview
title: "Lab 4: Services & Actions"
sidebar_position: 1
description: "Hands-on practice with ROS 2 services and actions"
keywords: ["lab 4", "services", "actions", "client-server", "request-response"]
---

# Lab 4: Services & Actions

In this lab, you'll implement synchronous services and long-running actions on a simulated robot system.

## Lab Objectives

By completing Lab 4, you will:

- ✅ Create custom `.srv` files and build them with CMake
- ✅ Implement a service server with request/response handling
- ✅ Build a service client with error handling and timeouts
- ✅ Create custom `.action` files with goals, feedback, and results
- ✅ Implement an action server with cancellation support
- ✅ Build an action client that handles feedback and results
- ✅ Understand when to use services vs actions
- ✅ Test both patterns with realistic scenarios

## Prerequisites

Before starting Lab 4, ensure you have:

- ✅ Completed Lab 1-3 (foundational ROS 2 knowledge)
- ✅ Understanding of topics and pub-sub patterns
- ✅ Basic Python programming knowledge
- ✅ ROS 2 development environment set up (from Chapter 1)
- ✅ Familiarity with message types and services (from Chapter 2)

## Lab Structure

### Exercise 1: Service Server Implementation
**Duration**: 30 minutes
**Difficulty**: Intermediate

Create a math service server that handles integer addition requests. Then build a robust client with error handling.

**Skills practiced**:
- Defining custom `.srv` files
- Creating service servers with callbacks
- Building service clients with validation
- Error handling and timeout management

→ [Exercise 1: Service Server](./service-server.md)

### Exercise 2: Action Implementation
**Duration**: 45 minutes
**Difficulty**: Intermediate-Advanced

Build a "robot movement" action server that simulates moving a robot to a goal position. Implement feedback reporting and cancellation handling.

**Skills practiced**:
- Defining custom `.action` files
- Creating action servers with goal execution
- Publishing feedback during long operations
- Handling cancellation and preemption

→ [Exercise 2: Action Implementation](./action-implementation.md)

### Exercise 3: Decision Making (Self-Study)
**Duration**: 15 minutes
**Difficulty**: Conceptual

Review the services vs actions patterns and decide which is appropriate for different scenarios.

---

## Common Challenges & Tips

### Challenge 1: Service Timeout Errors
```
Error: Service call failed: ...futures.TimeoutError...
```

**Solution:**
- Ensure service server is running before calling
- Increase timeout duration if server is slow
- Check that node names and service names match exactly

### Challenge 2: Action Feedback Not Received
```
Client receives no feedback from action server
```

**Solution:**
- Ensure feedback_callback is registered before sending goal
- Verify action server calls `publish_feedback()`
- Check MultiThreadedExecutor is used (not SingleThreadedExecutor)

### Challenge 3: Cancellation Not Working
```
Sent cancel request but action keeps running
```

**Solution:**
- Action server must check `is_cancel_requested` in loop
- Add cancellation checks **frequently** (not just once)
- Call `goal_handle.canceled()` when preemption detected

---

## Testing Your Implementation

### Verify Service Works

```bash
# In terminal 1: Start service server
ros2 run my_package service_server

# In terminal 2: Call service
ros2 service call /add example_interfaces/srv/AddTwoInts "{a: 5, b: 3}"

# Expected response: sum: 8
```

### Verify Action Works

```bash
# In terminal 1: Start action server
ros2 run my_package action_server

# In terminal 2: Send goal
ros2 action send_goal /move_robot my_package/action/MoveRobot \
    "{target_x: 10.0, target_y: 5.0}"

# Watch feedback appear as action executes
```

---

## Lab Completion Checklist

- [ ] Service server successfully responds to requests
- [ ] Service client handles errors and timeouts gracefully
- [ ] Action server publishes feedback during execution
- [ ] Action client receives feedback in callback
- [ ] Cancellation works (goal stops when preempted)
- [ ] All code compiles without warnings
- [ ] All exercises tested with rosservice/ros2 action commands

---

## Next Steps

After Lab 4, you'll have mastered:
- Synchronous request-response patterns (services)
- Long-running operation patterns (actions)
- When and how to use each approach

**Ready for Chapter 5?** Advanced topics like launch systems, parameter servers, and distributed communication await!
