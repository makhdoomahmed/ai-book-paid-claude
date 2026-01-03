---
id: chapter4-actions-vs-services
title: "When to Use Actions vs Services"
sidebar_position: 3
description: "Decision framework for choosing between services and actions"
keywords: ["actions", "services", "decision making", "long-running", "feedback", "cancellation"]
---

# When to Use Actions vs Services

Both services and actions provide request-response patterns, but they solve different problems. This section helps you choose the right tool.

## Quick Decision Matrix

| Requirement | Services | Actions |
|---|---|---|
| **Simple query** | ✅ Yes | ❌ No |
| **One-time computation** | ✅ Yes | ❌ Overkill |
| **Operation >500ms** | ⚠️ Risky | ✅ Yes |
| **Need intermediate feedback** | ❌ No | ✅ Yes |
| **Want to cancel operation** | ❌ No | ✅ Yes |
| **Fire-and-forget** | ❌ No | ❌ Topics better |
| **Synchronous required** | ✅ Yes | ⚠️ Partial |
| **Multiple concurrent calls** | ✅ Yes | ✅ Yes |

---

## The Problem with Services for Long Operations

Services work great for fast operations, but struggle with slow ones:

```python
# ❌ BAD: Service for long operation
class PickObjectServer:
    def pick_callback(self, request, response):
        # Move arm to object: 2 seconds
        # Grip object: 1 second
        # Total: 3+ seconds (BLOCKS CLIENT!)

        self.move_arm(request.target)      # Takes 2 seconds
        self.grip_object()                 # Takes 1 second

        response.success = True
        return response

# Client experience:
client.call(request)  # Blocks for 3+ seconds
print("Done")         # Prints after 3 seconds minimum
```

**Problems:**
- Client is blocked waiting for entire operation
- No way to know progress (0%, 50%, 100%)
- Can't cancel once started
- Timeout risk if operation takes longer than expected

### Service Timeout Scenario

```
Client calls service at T=0
├─ Server starts processing
├─ T=1s: 33% done
├─ T=2s: 66% done
├─ T=2.5s: CLIENT TIMEOUT! (default 5s exceeded)
│   └─ Connection drops
│   └─ Server keeps running (orphaned!)
└─ T=3s: Server finishes, but client already gave up
```

---

## How Actions Fix This

Actions provide **intermediate feedback** during execution:

```python
# ✅ GOOD: Action for long operation
class PickObjectAction:
    def execute_callback(self, goal_handle):
        # Create feedback object
        feedback = PickObject.Feedback()

        # Start operation
        self.get_logger().info('Starting pick operation')

        # Step 1: Move arm
        self.move_arm(goal_handle.request.target)  # 2 seconds
        feedback.status = 'Arm moving'
        feedback.progress = 33
        goal_handle.publish_feedback(feedback)  # Send update!

        # Step 2: Grip
        self.grip_object()  # 1 second
        feedback.status = 'Gripping object'
        feedback.progress = 66
        goal_handle.publish_feedback(feedback)  # Send update!

        # Complete
        result = PickObject.Result()
        result.success = True
        result.grip_force = 45.0
        goal_handle.succeed()
        return result

# Client experience:
goal_handle = client.send_goal_async(goal)

# Listen for feedback as it arrives
def feedback_callback(feedback_msg):
    print(f"Progress: {feedback_msg.feedback.progress}%")
    print(f"Status: {feedback_msg.feedback.status}")

goal_handle.add_done_callback(on_goal_done)
client.send_goal_async(goal, feedback_callback=feedback_callback)
```

**Benefits:**
- Client receives **real-time updates** during operation
- Can display progress bar
- Know exactly when it finishes
- Can **cancel anytime** if needed

---

## Cancellation: A Key Difference

### Services Can't Be Cancelled

```python
# ❌ BAD: No way to stop a service
result = client.call(request)
# Once called, MUST wait. No cancel button!
```

### Actions Can Be Preempted

```python
# ✅ GOOD: Cancel action anytime
goal_handle = client.send_goal_async(goal)

# User presses "STOP" button?
client.cancel_goal_async(goal_handle)

# Server receives cancellation request
def execute_callback(self, goal_handle):
    for i in range(100):
        if goal_handle.is_cancel_requested:  # Check for cancellation
            self.get_logger().info('Operation cancelled')
            goal_handle.canceled()
            return PickObject.Result()

        # Do work
        time.sleep(0.1)
```

Real-world scenario:
```
Robot picking from conveyor belt:
├─ Start pick at T=0
├─ T=1s: "Wait, obstacle detected!"
├─ Action: Cancel goal immediately
├─ T=1.2s: Operation stops, arm returns to safe position
└─ Result: Safe, responsive system
```

---

## Real-World Scenarios

### Scenario 1: Get Current Position
**Use: SERVICE**
```python
# Query current position (instantaneous)
request = GetPose.Request()
response = client.call(request)
print(f"Current position: {response.pose}")
```

### Scenario 2: Autonomous Navigation
**Use: ACTION**
```python
# Navigate to goal (multi-second operation)
goal = NavigateToGoal.Goal()
goal.target = target_pose

goal_handle = client.send_goal_async(goal)

# Receive feedback
def feedback_cb(msg):
    feedback = msg.feedback
    print(f"Distance to goal: {feedback.distance_remaining}")

goal_handle.add_done_callback(lambda f:
    print(f"Navigation complete: {f.result().success}")
)
```

### Scenario 3: Gripper Control
**Use: SERVICE**
```python
# Close gripper (quick, deterministic)
request = SetGripperState.Request()
request.force = 50
response = client.call(request)
print(f"Gripper closed: {response.success}")
```

### Scenario 4: Grasp and Lift
**Use: ACTION**
```python
# Complex operation: detect object → grip → lift
goal = GraspObject.Goal()
goal.target_object = "cup"

goal_handle = client.send_goal_async(goal)

def feedback_cb(msg):
    status = msg.feedback.status
    if status == "Detecting":
        print("Scanning for object...")
    elif status == "Grasping":
        print("Grasping object...")
    elif status == "Lifting":
        print("Lifting...")

goal_handle.add_done_callback(on_done)
```

---

## Decision Flow Chart

```
Does your operation need feedback?
├─ YES → Use ACTION
│       ├─ Client needs progress updates?
│       ├─ Operation takes >500ms?
│       └─ May need cancellation?
│
└─ NO → Is it <100ms typically?
        ├─ YES → Use SERVICE
        │       └─ One-time query, simple response
        │
        └─ NO → Still use SERVICE
                (but keep callbacks quick,
                 or consider splitting into
                 fire-and-forget + status topic)
```

---

## Anti-Patterns to Avoid

### ❌ Anti-Pattern 1: Action for Instant Query
```python
# WRONG: Overkill complexity
goal = GetValue.Goal()
goal_handle = client.send_goal_async(goal)
# ... handle futures, feedback, results ...

# RIGHT: Just use service
response = service_client.call(request)
```

### ❌ Anti-Pattern 2: Service for Multi-Step Operation
```python
# WRONG: Service blocks entire time
response = client.call(long_request)  # Blocks 5 seconds
# Client frozen, no feedback

# RIGHT: Use action
goal_handle = action_client.send_goal_async(goal)
# Receive feedback incrementally
```

### ❌ Anti-Pattern 3: Polling Status with Service
```python
# WRONG: Wasteful
while True:
    response = status_service.call(request)
    if response.done:
        break
    time.sleep(0.1)  # Polling!

# RIGHT: Use action
goal_handle = action_client.send_goal_async(goal)
# Callback receives updates when ready
```

---

## Performance Implications

| Operation Type | Service | Action | Winner |
|---|---|---|---|
| Get system time | 0.5ms | 2.5ms | Service ✅ |
| Compute 1+1 | 1ms | 2.5ms | Service ✅ |
| Move arm (2s) | OK but blocks | 2s responsive | Action ✅ |
| Cancel arm | ❌ Can't | ✅ Yes | Action ✅ |

**Conclusion:** Services are faster but less functional. Actions are slightly slower but more powerful for complex operations.

---

## Hybrid Approaches

Sometimes you need both patterns:

```python
class Robot:
    def __init__(self):
        # Fast queries: services
        self.get_pose_service = self.create_client(GetPose, '/get_pose')
        self.set_speed_service = self.create_client(SetSpeed, '/set_speed')

        # Long operations: actions
        self.navigate_action = ActionClient(NavigateToGoal, '/navigate')
        self.pick_action = ActionClient(PickObject, '/pick')

    def go_to_location(self, location):
        # Use action for navigation
        goal = NavigateToGoal.Goal()
        goal.target = location
        self.navigate_action.send_goal_async(goal)

    def get_current_pose(self):
        # Use service for instant query
        return self.get_pose_service.call(GetPose.Request())
```

---

## Key Takeaways

✅ **Services**: Simple, fast queries (queries, configuration, simple computations)
✅ **Actions**: Complex, long operations (navigation, manipulation, multi-step tasks)
✅ **Feedback**: Only actions provide intermediate updates
✅ **Cancellation**: Only actions can be cancelled mid-operation
✅ **Choose based on operation time**: >500ms generally means use actions
✅ **No perfect rule**: Consider your specific use case

---

## Next Section

→ [Action Pattern](./action-pattern.md)

Learn to implement actions with goals, feedback, and results.
