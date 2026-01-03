---
id: chapter4-action-pattern
title: "Implementing Actions"
sidebar_position: 4
description: "Implement ROS 2 actions with goals, feedback, and results"
keywords: ["action server", "action client", ".action files", "goal", "feedback", "result", "preemption"]
---

# Implementing Actions

Actions are more complex than services but provide powerful capabilities for long-running operations. Let's build a complete implementation.

## Action Definition Files (.action)

Action files describe three parts: **goal**, **feedback**, and **result**:

```
# my_package/action/NavigateToGoal.action
geometry_msgs/PoseStamped target_pose
float32 max_velocity
---
Path planned_path
bool success
---
geometry_msgs/PoseStamped final_pose
float32 total_distance
string status
```

**Structure:**
- **Section 1 (Goal)**: What the client sends (before first `---`)
- **Section 2 (Feedback)**: Updates during execution (between `---` markers)
- **Section 3 (Result)**: Final result (after second `---`)

### Building Action Types

In `CMakeLists.txt`:

```cmake
find_package(rosidl_default_generators REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "action/NavigateToGoal.action"
  "action/PickObject.action"
  DEPENDENCIES geometry_msgs trajectory_msgs std_msgs
)
```

In `package.xml`:

```xml
<depend>rosidl_default_generators</depend>
<depend>geometry_msgs</depend>
```

---

## Action Server Implementation

### Basic Action Server

```python
from rclpy.node import Node
from rclpy.action import ActionServer, CancelResponse
from rclpy.executors import MultiThreadedExecutor
from geometry_msgs.msg import PoseStamped
from my_package.action import NavigateToGoal
import math
import time

class NavigationActionServer(Node):
    def __init__(self):
        super().__init__('navigation_server')

        # Create action server
        self.action_server = ActionServer(
            self,
            NavigateToGoal,
            '/navigate',
            self.execute_callback,
            cancel_callback=self.cancel_callback
        )

    def execute_callback(self, goal_handle):
        """Execute the navigation goal"""
        self.get_logger().info(f'Navigating to {goal_handle.request.target_pose}')

        feedback = NavigateToGoal.Feedback()
        result = NavigateToGoal.Result()

        try:
            # Step 1: Plan path
            feedback.status = 'Planning path...'
            self.publish_feedback(goal_handle, feedback)
            path = self.plan_path(goal_handle.request.target_pose)
            time.sleep(1)  # Simulate planning time

            # Step 2: Execute path
            for i, waypoint in enumerate(path):
                # Check for cancellation
                if goal_handle.is_cancel_requested:
                    self.get_logger().info('Goal cancelled')
                    goal_handle.canceled()
                    return NavigateToGoal.Result()

                # Move to waypoint
                feedback.status = f'Moving to waypoint {i+1}/{len(path)}'
                feedback.progress = int((i / len(path)) * 100)
                self.publish_feedback(goal_handle, feedback)

                self.move_to_waypoint(waypoint)
                time.sleep(0.5)

            # Success
            result.success = True
            result.final_pose = goal_handle.request.target_pose
            result.total_distance = self.calculate_distance(path)
            result.status = 'Navigation complete'

            goal_handle.succeed()
            return result

        except Exception as e:
            self.get_logger().error(f'Navigation failed: {e}')
            result.success = False
            result.status = f'Error: {str(e)}'
            goal_handle.abort()
            return result

    def cancel_callback(self, goal_handle):
        """Handle cancellation requests"""
        self.get_logger().info('Received cancel request')
        return CancelResponse.ACCEPT

    def publish_feedback(self, goal_handle, feedback):
        goal_handle.publish_feedback(feedback)

    def plan_path(self, target):
        # Simulate path planning
        return [target]

    def move_to_waypoint(self, waypoint):
        # Simulate movement
        pass

    def calculate_distance(self, path):
        return 10.0  # Dummy value

def main():
    import rclpy
    rclpy.init()
    node = NavigationActionServer()
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    executor.spin()
    node.destroy_node()
    rclpy.shutdown()
```

### Advanced: Handle Preemption Gracefully

```python
class SafeActionServer(Node):
    def __init__(self):
        super().__init__('safe_server')
        self.action_server = ActionServer(
            self,
            MyAction,
            '/my_action',
            self.execute_callback
        )
        self.running = False

    def execute_callback(self, goal_handle):
        feedback = MyAction.Feedback()
        result = MyAction.Result()

        self.running = True

        try:
            for step in range(10):
                # Check for cancellation FREQUENTLY
                if goal_handle.is_cancel_requested:
                    self.get_logger().info('Preemption requested')
                    self.cleanup()  # Clean up any resources
                    goal_handle.canceled()
                    return result

                feedback.progress = step * 10
                goal_handle.publish_feedback(feedback)

                # Do work
                self.do_work_step(step)

            result.success = True
            goal_handle.succeed()

        finally:
            self.running = False

        return result

    def cleanup(self):
        """Clean up resources when cancelled"""
        self.get_logger().info('Cleaning up resources')
        # Stop motors, release grippers, etc.
```

---

## Action Client Implementation

### Basic Action Client

```python
from rclpy.node import Node
from rclpy.action import ActionClient
from my_package.action import NavigateToGoal

class NavigationClient(Node):
    def __init__(self):
        super().__init__('navigation_client')

        # Create action client
        self.action_client = ActionClient(
            self,
            NavigateToGoal,
            '/navigate'
        )

    def navigate(self, target_pose):
        # Wait for server
        if not self.action_client.wait_for_server(timeout_sec=10):
            self.get_logger().error('Navigation server not available')
            return

        # Create goal
        goal = NavigateToGoal.Goal()
        goal.target_pose = target_pose
        goal.max_velocity = 0.5

        self.get_logger().info(f'Sending goal: {target_pose}')

        # Send goal asynchronously
        self.send_goal_future = self.action_client.send_goal_async(
            goal,
            feedback_callback=self.feedback_callback
        )

        # Add done callback
        self.send_goal_future.add_done_callback(self.goal_response_callback)

    def feedback_callback(self, feedback_msg):
        """Called when feedback is received"""
        feedback = feedback_msg.feedback
        self.get_logger().info(
            f'Progress: {feedback.progress}% - {feedback.status}'
        )

    def goal_response_callback(self, future):
        """Called when goal is accepted/rejected"""
        goal_handle = future.result()

        if not goal_handle.accepted:
            self.get_logger().error('Goal rejected')
            return

        self.get_logger().info('Goal accepted')

        # Wait for result
        self.result_future = goal_handle.get_result_async()
        self.result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        """Called when result is available"""
        result = future.result()

        if result.success:
            self.get_logger().info(
                f'Navigation successful! Distance: {result.total_distance}'
            )
        else:
            self.get_logger().error(f'Navigation failed: {result.status}')

def main():
    import rclpy
    rclpy.init()

    client = NavigationClient()

    # Create target pose
    target = PoseStamped()
    target.header.frame_id = 'map'
    target.pose.position.x = 10.0
    target.pose.position.y = 5.0

    client.navigate(target)

    rclpy.spin(client)
    client.destroy_node()
    rclpy.shutdown()
```

### Cancel a Goal

```python
class SmartClient(Node):
    def __init__(self):
        super().__init__('smart_client')
        self.action_client = ActionClient(self, NavigateToGoal, '/navigate')
        self.goal_handle = None

    def navigate(self, target):
        goal = NavigateToGoal.Goal()
        goal.target_pose = target

        future = self.action_client.send_goal_async(goal)
        future.add_done_callback(self._goal_accepted)

    def _goal_accepted(self, future):
        self.goal_handle = future.result()
        self.get_logger().info('Goal accepted')

        # Auto-cancel after 5 seconds (demo)
        self.create_timer(5.0, self.cancel_goal)

    def cancel_goal(self):
        if self.goal_handle:
            self.get_logger().info('Cancelling goal')
            cancel_future = self.action_client.cancel_goal_async(self.goal_handle)
            cancel_future.add_done_callback(self._goal_cancelled)

    def _goal_cancelled(self, future):
        cancel_response = future.result()
        if cancel_response.return_code == CancelResponse.SUCCESS:
            self.get_logger().info('Goal successfully cancelled')
```

---

## Action Lifecycle Visualization

```
Client Side                          Server Side
│                                    │
│─── send_goal_async(goal) ─────────→│
│                                    ├─ Accept/Reject goal
│←──── goal_response_callback ───────│
│                                    ├─ Start execution
│                                    │
│                                    ├─ feedback_callback()
│←─── publish_feedback() ────────────│
│                                    ├─ Do work
│                                    │
│                                    ├─ Check is_cancel_requested?
│← ─── [more feedback] ─────────────│
│                                    ├─ Finish execution
│                                    │
│←─ get_result_async() ──────────────│
│                                    ├─ Return result
│ get_result_callback()
│
└────────────────────────────────────┘
```

---

## Complete Example: Pick and Place Action

```python
class PickAndPlaceActionServer(Node):
    def __init__(self):
        super().__init__('pick_place_server')
        self.action_server = ActionServer(
            self, PickObject, '/pick_place', self.execute_pick_and_place
        )

    def execute_pick_and_place(self, goal_handle):
        feedback = PickObject.Feedback()
        result = PickObject.Result()

        steps = ['Moving to object', 'Opening gripper', 'Approaching',
                 'Closing gripper', 'Lifting object', 'Moving to place', 'Releasing']

        for i, step in enumerate(steps):
            if goal_handle.is_cancel_requested:
                # Safe abort
                self.release_gripper()
                goal_handle.canceled()
                return result

            feedback.status = step
            feedback.progress = int((i / len(steps)) * 100)
            goal_handle.publish_feedback(feedback)

            # Simulate step
            time.sleep(0.5)

        result.success = True
        result.gripper_force = 45.0
        result.final_position = goal_handle.request.place_position
        goal_handle.succeed()

        return result

    def release_gripper(self):
        pass
```

---

## Best Practices

### ✅ DO

- **Check `is_cancel_requested` frequently** in long loops
- **Publish feedback** to keep client informed
- **Clean up resources** if cancelled
- **Use try-finally** to guarantee cleanup
- **Return results** even on failure

```python
def execute_callback(self, goal_handle):
    try:
        for i in range(100):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                return result

            # Do work
            time.sleep(0.1)

        goal_handle.succeed()
    finally:
        self.cleanup()  # Always runs
```

### ❌ DON'T

- **Block indefinitely** without checking cancellation
- **Ignore exceptions** - handle gracefully
- **Forget to publish feedback** - clients get stuck
- **Leave resources allocated** when cancelled

---

## Key Takeaways

✅ **Action files** define goal, feedback, result structure
✅ **Action servers** handle goals and publish feedback
✅ **Check cancellation** frequently during execution
✅ **Clients receive feedback** via callback
✅ **Results** are final outcomes (not feedback)
✅ **Cleanup** must happen even if cancelled

---

## Next Section

→ [Control Messages](./control-messages.md)

Learn standard ROS 2 command message types.
