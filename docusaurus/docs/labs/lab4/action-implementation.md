---
id: lab4-action-implementation
title: "Exercise 2: Action Implementation"
sidebar_position: 3
description: "Implement a robot movement action with feedback and cancellation"
keywords: ["action server", "action client", "feedback", "preemption", "lab exercise"]
---

# Exercise 2: Action Implementation

In this exercise, you'll implement a complete action server-client pair with feedback publishing and cancellation handling.

## Scenario

You're implementing a robot movement action. The action should:
- Accept target position (x, y)
- Report feedback every 0.5 seconds with progress
- Allow cancellation mid-movement
- Return final position and success status

## Part 1: Define the Action

**Create file**: `my_robot_pkg/action/MoveRobot.action`

```
# Goal: Target position
float32 target_x
float32 target_y
---
# Feedback: Current progress
float32 current_x
float32 current_y
int32 progress
string status
---
# Result: Final outcome
float32 final_x
float32 final_y
bool success
string message
```

**Update CMakeLists.txt:**

```cmake
find_package(rosidl_default_generators REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "action/MoveRobot.action"
)
```

**Build:**

```bash
cd ~/ros2_ws
colcon build --packages-select my_robot_pkg
source install/setup.bash
```

## Part 2: Implement Action Server

**Create file**: `my_robot_pkg/my_robot_pkg/action_server.py`

```python
from rclpy.node import Node
from rclpy.action import ActionServer, CancelResponse
from rclpy.executors import MultiThreadedExecutor
from my_robot_pkg.action import MoveRobot
import time
import math

class MoveRobotActionServer(Node):
    def __init__(self):
        super().__init__('move_robot_server')

        self.action_server = ActionServer(
            self,
            MoveRobot,
            '/move_robot',
            self.execute_callback,
            cancel_callback=self.cancel_callback
        )

        # Simulated robot position
        self.current_x = 0.0
        self.current_y = 0.0

        self.get_logger().info('Movement action server ready at /move_robot')

    def execute_callback(self, goal_handle):
        """Execute movement to target"""
        target_x = goal_handle.request.target_x
        target_y = goal_handle.request.target_y

        self.get_logger().info(f'Moving to ({target_x}, {target_y})')

        feedback = MoveRobot.Feedback()
        result = MoveRobot.Result()

        # Calculate distance
        distance = math.sqrt(
            (target_x - self.current_x)**2 +
            (target_y - self.current_y)**2
        )

        # Move in steps (simulate movement)
        steps = 10
        step_size = distance / steps if distance > 0 else 0

        for step in range(steps + 1):
            # Check for cancellation
            if goal_handle.is_cancel_requested:
                self.get_logger().info('Movement cancelled!')
                goal_handle.canceled()
                result.success = False
                result.message = 'Movement cancelled by client'
                return result

            # Calculate current position
            progress_ratio = step / steps
            self.current_x = (
                (1 - progress_ratio) * self.current_x +
                progress_ratio * target_x
            )
            self.current_y = (
                (1 - progress_ratio) * self.current_y +
                progress_ratio * target_y
            )

            # Publish feedback
            feedback.current_x = self.current_x
            feedback.current_y = self.current_y
            feedback.progress = int(progress_ratio * 100)
            feedback.status = f'Moving... {feedback.progress}% complete'

            goal_handle.publish_feedback(feedback)

            self.get_logger().debug(
                f'Step {step}/{steps}: Position ({self.current_x:.2f}, {self.current_y:.2f})'
            )

            # Simulate movement time
            time.sleep(0.5)

        # Success
        result.final_x = self.current_x
        result.final_y = self.current_y
        result.success = True
        result.message = f'Reached ({self.current_x:.2f}, {self.current_y:.2f})'

        goal_handle.succeed()
        self.get_logger().info(f'Movement complete! {result.message}')

        return result

    def cancel_callback(self, goal_handle):
        """Accept cancellation requests"""
        self.get_logger().info('Received cancellation request')
        return CancelResponse.ACCEPT

def main():
    import rclpy
    rclpy.init()

    node = MoveRobotActionServer()

    # Use MultiThreadedExecutor to handle callbacks concurrently
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    executor.spin()

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

**Create entry point in setup.py:**

```python
entry_points={
    'console_scripts': [
        'action_server = my_robot_pkg.action_server:main',
    ],
},
```

**Build and run:**

```bash
colcon build
source install/setup.bash
ros2 run my_robot_pkg action_server
```

## Part 3: Test Action Server Manually

In another terminal:

```bash
# Send goal
ros2 action send_goal /move_robot my_robot_pkg/action/MoveRobot \
    "{target_x: 10.0, target_y: 5.0}"

# Watch feedback appear:
# [INFO] [move_robot_server]: Movement complete! Reached (10.00, 5.00)
# Goal finished with state: SUCCEEDED
```

## Part 4: Implement Action Client

**Create file**: `my_robot_pkg/my_robot_pkg/action_client.py`

```python
from rclpy.node import Node
from rclpy.action import ActionClient
from my_robot_pkg.action import MoveRobot
import time

class MoveRobotActionClient(Node):
    def __init__(self):
        super().__init__('move_robot_client')

        self.action_client = ActionClient(self, MoveRobot, '/move_robot')

        # Wait for server
        if not self.action_client.wait_for_server(timeout_sec=10):
            self.get_logger().error('Action server not available!')
            return

        self.goal_handle = None

    def send_goal(self, target_x, target_y):
        """Send movement goal"""
        goal = MoveRobot.Goal()
        goal.target_x = target_x
        goal.target_y = target_y

        self.get_logger().info(f'Sending goal: ({target_x}, {target_y})')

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
            f'Progress: {feedback.progress}% - Position: '
            f'({feedback.current_x:.2f}, {feedback.current_y:.2f})'
        )

    def goal_response_callback(self, future):
        """Called when goal is accepted/rejected"""
        self.goal_handle = future.result()

        if not self.goal_handle.accepted:
            self.get_logger().error('Goal rejected!')
            return

        self.get_logger().info('Goal accepted!')

        # Wait for result
        self.result_future = self.goal_handle.get_result_async()
        self.result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        """Called when result is available"""
        result = future.result()

        if result.success:
            self.get_logger().info(
                f'Success! {result.message}'
            )
        else:
            self.get_logger().error(
                f'Failed: {result.message}'
            )

    def cancel_goal(self):
        """Cancel the active goal"""
        if self.goal_handle:
            self.get_logger().info('Cancelling goal...')
            self.goal_handle.cancel_goal_async()

def main():
    import rclpy
    rclpy.init()

    client = MoveRobotActionClient()

    # Send goal
    client.send_goal(target_x=10.0, target_y=5.0)

    # Option 1: Wait for completion
    rclpy.spin(client)

    # Option 2 (commented): Cancel after 2 seconds
    # time.sleep(2)
    # client.cancel_goal()
    # time.sleep(1)  # Wait for cancellation to process

    client.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

**Update setup.py:**

```python
entry_points={
    'console_scripts': [
        'action_server = my_robot_pkg.action_server:main',
        'action_client = my_robot_pkg.action_client:main',
    ],
},
```

## Part 5: Test Action Integration

**Terminal 1**: Start server

```bash
ros2 run my_robot_pkg action_server
```

**Terminal 2**: Run client

```bash
ros2 run my_robot_pkg action_client
```

**Expected output in terminal 2:**

```
[INFO] [move_robot_client]: Sending goal: (10.0, 5.0)
[INFO] [move_robot_client]: Goal accepted!
[INFO] [move_robot_client]: Progress: 10% - Position: (1.00, 0.50)
[INFO] [move_robot_client]: Progress: 20% - Position: (2.00, 1.00)
...
[INFO] [move_robot_client]: Progress: 100% - Position: (10.00, 5.00)
[INFO] [move_robot_client]: Success! Reached (10.00, 5.00)
```

## Part 6: Test Cancellation

Modify client to cancel after 2 seconds:

```python
def main():
    # ... initialization ...

    client.send_goal(target_x=10.0, target_y=5.0)

    # Cancel after 2 seconds
    time.sleep(2)
    client.cancel_goal()

    rclpy.spin(client)
    # ...
```

**Expected output:**

```
[INFO] [move_robot_client]: Progress: 10% - Position: (1.00, 0.50)
[INFO] [move_robot_client]: Progress: 20% - Position: (2.00, 1.00)
[INFO] [move_robot_client]: Cancelling goal...
[INFO] [move_robot_server]: Movement cancelled!
[INFO] [move_robot_client]: Failed: Movement cancelled by client
```

## Acceptance Criteria

- [ ] Action definition compiles without errors
- [ ] Server executes movement in steps
- [ ] Server publishes feedback regularly
- [ ] Client receives feedback in callback
- [ ] Client waits for result
- [ ] Cancellation stops movement immediately
- [ ] All operations are logged
- [ ] MultiThreadedExecutor is used for concurrency

## Challenges (Optional)

1. **Obstacle avoidance**: Check for obstacles during movement
2. **Velocity profile**: Smooth acceleration/deceleration
3. **Multiple concurrent goals**: Handle multiple clients simultaneously
4. **Timeout handling**: Abort if movement takes too long

## Key Learning Points

✅ Action files define goal, feedback, result
✅ Servers must check `is_cancel_requested` frequently
✅ Feedback updates client on progress
✅ Results are final outcomes (not feedback)
✅ MultiThreadedExecutor handles concurrent goals
✅ Always clean up resources on cancellation

## Summary

You've now implemented both services (fast queries) and actions (long operations) in ROS 2. These are the fundamental communication patterns for robot control systems!
