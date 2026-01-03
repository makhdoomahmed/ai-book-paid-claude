---
id: chapter4-control-messages
title: "Standard Control Messages"
sidebar_position: 5
description: "Use standard ROS 2 command message types for robot control"
keywords: ["control messages", "Twist", "JointTrajectory", "velocity commands", "trajectory control"]
---

# Standard Control Messages

ROS 2 defines standard message types for common control tasks. Using these standard types ensures compatibility across the ecosystem.

## Twist: Velocity Commands

The most common control message for mobile robots:

```python
from geometry_msgs.msg import Twist

# Create velocity command
cmd = Twist()

# Linear motion (m/s)
cmd.linear.x = 0.5    # Forward/backward
cmd.linear.y = 0.0    # Lateral (holonomic robots)
cmd.linear.z = 0.0    # Vertical (flying robots)

# Angular motion (rad/s)
cmd.angular.x = 0.0   # Roll
cmd.angular.y = 0.0   # Pitch
cmd.angular.z = 0.2   # Yaw (rotation)

# Publish to /cmd_vel
velocity_publisher.publish(cmd)
```

### Common Usage Patterns

```python
class MobileRobot(Node):
    def __init__(self):
        super().__init__('mobile_robot')
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)

    def move_forward(self, speed: float):
        cmd = Twist()
        cmd.linear.x = speed
        self.cmd_pub.publish(cmd)

    def rotate(self, angular_speed: float):
        cmd = Twist()
        cmd.angular.z = angular_speed
        self.cmd_pub.publish(cmd)

    def move_in_circle(self, speed: float, radius: float):
        """Move in arc (forward + rotate)"""
        cmd = Twist()
        cmd.linear.x = speed
        # Angular velocity = linear / radius
        cmd.angular.z = speed / radius
        self.cmd_pub.publish(cmd)

    def stop(self):
        """Send zero velocity"""
        self.cmd_pub.publish(Twist())  # All zeros
```

### Typical Limits

Different robots have different velocity limits:

```
Differential drive robot (Turtlebot):
├─ Max linear velocity: 0.22 m/s
├─ Max angular velocity: 2.84 rad/s
└─ Never send values exceeding these!

Holonomic robot (Omnidirectional):
├─ Max linear.x: 1.0 m/s
├─ Max linear.y: 1.0 m/s (lateral)
├─ Max angular.z: π rad/s
└─ Can move in any direction

Humanoid robot:
├─ Slower movements
├─ Typically: 0.3 m/s linear
├─ 0.5 rad/s angular
└─ Smooth acceleration important
```

---

## JointTrajectory: Arm Control

For multi-joint systems (robot arms, legs):

```python
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration
import math
import time

class ArmController(Node):
    def __init__(self):
        super().__init__('arm_controller')
        self.traj_pub = self.create_publisher(
            JointTrajectory, '/arm_controller/command', 10
        )

    def move_to_pose(self, joint_targets: dict):
        """Move arm to target joint configuration

        joint_targets: {'shoulder': 0.5, 'elbow': 1.0, 'wrist': -0.3}
        """
        # Create trajectory message
        traj = JointTrajectory()

        # Header
        traj.header.stamp = self.get_clock().now().to_msg()
        traj.header.frame_id = 'world'

        # Joint names (must match controller)
        traj.joint_names = ['shoulder_joint', 'elbow_joint', 'wrist_joint']

        # Single point (immediate move)
        point = JointTrajectoryPoint()
        point.positions = [
            joint_targets.get('shoulder', 0),
            joint_targets.get('elbow', 0),
            joint_targets.get('wrist', 0)
        ]

        # Time to reach this point (seconds)
        point.time_from_start = Duration(sec=2, nsec=0)

        traj.points = [point]
        self.traj_pub.publish(traj)

    def smooth_trajectory(self, waypoints: list, duration_per_point: float):
        """Execute smooth trajectory through multiple waypoints

        waypoints: [
            {'shoulder': 0.0, 'elbow': 0.0, 'wrist': 0.0},
            {'shoulder': 0.5, 'elbow': 0.5, 'wrist': 0.0},
            {'shoulder': 1.0, 'elbow': 1.0, 'wrist': 0.5}
        ]
        """
        traj = JointTrajectory()
        traj.header.stamp = self.get_clock().now().to_msg()
        traj.joint_names = ['shoulder_joint', 'elbow_joint', 'wrist_joint']

        # Create point for each waypoint
        for i, wp in enumerate(waypoints):
            point = JointTrajectoryPoint()
            point.positions = [
                wp.get('shoulder', 0),
                wp.get('elbow', 0),
                wp.get('wrist', 0)
            ]

            # Velocities (smooth acceleration)
            point.velocities = [0.0, 0.0, 0.0]

            # Time from start
            time_sec = int((i + 1) * duration_per_point)
            time_nsec = int(((i + 1) * duration_per_point % 1) * 1e9)
            point.time_from_start = Duration(sec=time_sec, nsec=time_nsec)

            traj.points.append(point)

        self.traj_pub.publish(traj)
```

### Typical Arm Configuration

```
6-axis robotic arm:
├─ Joint 1 (shoulder base): -π to π rad
├─ Joint 2 (shoulder lift): 0 to π/2 rad
├─ Joint 3 (elbow): -π to π rad
├─ Joint 4 (wrist 1): -π to π rad
├─ Joint 5 (wrist 2): -π to π rad
└─ Joint 6 (wrist 3): -π to π rad

Must respect joint limits or motion will fail!
```

---

## GoalTolerance and Execution

Control message best practices:

```python
class SafeController(Node):
    def __init__(self):
        super().__init__('safe_controller')
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)

    def safe_move(self, linear_x: float, angular_z: float):
        """Safely command robot with limits"""
        # Clamp to safe values
        max_linear = 0.5
        max_angular = 1.0

        linear_x = max(-max_linear, min(max_linear, linear_x))
        angular_z = max(-max_angular, min(max_angular, angular_z))

        # Create command
        cmd = Twist()
        cmd.linear.x = linear_x
        cmd.angular.z = angular_z

        # Publish
        self.cmd_pub.publish(cmd)

        self.get_logger().debug(
            f'Commanded: linear={linear_x:.2f}, angular={angular_z:.2f}'
        )
```

---

## Emergency Stop

Always implement emergency stop:

```python
class RobotWithEStop(Node):
    def __init__(self):
        super().__init__('robot_with_estop')
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.estop_pressed = False

        # Subscribe to emergency button
        self.create_subscription(
            Bool, '/emergency_stop', self.estop_callback, 10
        )

        # Timer for command watchdog
        self.create_timer(0.1, self.watchdog_timer)
        self.last_command_time = time.time()

    def estop_callback(self, msg):
        if msg.data:
            self.get_logger().warn('EMERGENCY STOP PRESSED')
            self.estop_pressed = True
            self.stop_immediately()

    def stop_immediately(self):
        """Send stop command"""
        self.cmd_pub.publish(Twist())  # Zero velocity

    def watchdog_timer(self):
        """Stop robot if no command for 1 second"""
        now = time.time()
        if now - self.last_command_time > 1.0:
            if not self.estop_pressed:
                self.get_logger().warn('Watchdog timeout - stopping')
                self.stop_immediately()

    def command_robot(self, cmd: Twist):
        if self.estop_pressed:
            self.get_logger().error('Cannot command: E-STOP active')
            return

        self.cmd_pub.publish(cmd)
        self.last_command_time = time.time()
```

---

## Message Comparison

| Message | Use Case | Update Rate |
|---|---|---|
| **Twist** | Mobile robot velocity | 10-50 Hz |
| **JointTrajectory** | Arm trajectory | 1 Hz (set once) |
| **Custom** | Specialized robot | Variable |

---

## Best Practices

### ✅ DO

- **Always clamp velocities** to safe limits
- **Implement watchdog timer** to stop if no commands
- **Use stamped messages** with timestamps
- **Respect joint limits** for arms/manipulators

### ❌ DON'T

- **Send unlimited velocities** - robots can't achieve them
- **Forget emergency stop** - critical for safety
- **Assume message types** - verify with robot documentation
- **Mix different coordinate frames** - normalize to base_link

---

## Key Takeaways

✅ **Twist**: Standard velocity command message
✅ **JointTrajectory**: Standard arm motion message
✅ **Always validate** command values against limits
✅ **Implement safety mechanisms** (watchdog, E-stop)
✅ **Check robot documentation** for exact message types

---

## Next: Lab 4

Ready to put it all together? Lab 4 includes hands-on exercises implementing services, actions, and control systems.

**Coming next**: Lab 4 Exercises
