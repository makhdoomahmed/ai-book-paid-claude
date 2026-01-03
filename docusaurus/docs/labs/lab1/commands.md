---
id: lab1-commands
title: "Lab 1: Verification Commands & Exercises"
sidebar_position: 2
description: "Hands-on exercises with ROS 2 commands to verify installation and learn basic usage"
keywords: ["lab", "commands", "exercises", "ros2", "hands-on"]
---

# Lab 1: Verification Commands & Exercises

This section provides step-by-step exercises with ROS 2 commands. Follow along in your terminal and observe the outputs.

## Exercise 1: Basic Version Checks (5 minutes)

### 1.1 Check ROS 2 Version

**Command**:
```bash
ros2 --version
```

**Expected Output**:
```
ROS 2 humble (released May 2023)
```

**If This Fails**: Source setup first: `source /opt/ros/humble/setup.bash`

---

### 1.2 Check Environment

**Command**:
```bash
echo "ROS_DISTRO: $ROS_DISTRO" && echo "ROS_PREFIX: $ROS_PREFIX"
```

**Expected Output**:
```
ROS_DISTRO: humble
ROS_PREFIX: /opt/ros/humble
```

---

## Exercise 2: Package Discovery (10 minutes)

### 2.1 Count Packages

**Command**:
```bash
ros2 pkg list | wc -l
```

**Expected Output**: `400` or higher

---

### 2.2 Find Sensor Packages

**Command**:
```bash
ros2 pkg list | grep sensor
```

**Exercise**: Try with different keywords (e.g., "msg", "std", "geometry")

---

## Exercise 3: Talker-Listener Demo (20 minutes)

**Terminal 1** - Start listener:
```bash
source /opt/ros/humble/setup.bash
ros2 run demo_nodes_cpp listener
```

**Terminal 2** - Start talker:
```bash
source /opt/ros/humble/setup.bash
ros2 run demo_nodes_cpp talker
```

**Expected**: Messages flowing from talker to listener

---

## Exercise 4: System Inspection (15 minutes)

**Terminal 3** - Keep talker/listener running, then try:

### 4.1 List Nodes

```bash
ros2 node list
# Output: /listener, /talker
```

### 4.2 Inspect Node

```bash
ros2 node info /talker
# Shows publishers, subscribers, services
```

### 4.3 List Topics

```bash
ros2 topic list
# Output: /chatter, /parameter_events, /rosout
```

### 4.4 Echo Messages

```bash
ros2 topic echo /chatter
# Press Ctrl+C to stop
```

### 4.5 Topic Frequency

```bash
ros2 topic hz /chatter
# Shows publish rate (should be ~10 Hz)
```

### 4.6 Manual Publish

```bash
ros2 topic pub --once /chatter std_msgs/msg/String "{data: 'Lab test'}"
```

---

## Exercise 5: Message Inspection

### 5.1 Show Message Type

```bash
ros2 msg show std_msgs/msg/String
# Output: string data
```

### 5.2 Complex Message

```bash
ros2 msg show geometry_msgs/msg/Twist
# Shows nested structure
```

---

## Exercise 6: Workspace Verification

### 6.1 Check Workspace

```bash
cd ~/ros2_ws
ls -la
# Should show: build/, install/, log/, src/
```

### 6.2 List Workspace Packages

```bash
source ~/ros2_ws/install/setup.bash
ros2 pkg list | grep my_
```

### 6.3 Build Workspace

```bash
cd ~/ros2_ws
colcon build
# Should show: Summary: X packages finished
```

---

## Success Checklist

- ✅ `ros2 --version` works
- ✅ `ros2 pkg list` shows 400+ packages
- ✅ Talker publishes messages
- ✅ Listener receives messages
- ✅ `ros2 node list` shows /talker and /listener
- ✅ `ros2 topic echo /chatter` works
- ✅ Workspace builds successfully

**All checks passed = Installation verified!**

---

## Next

→ [Lab 1: Troubleshooting](./troubleshooting.md) (if any issues)
→ [Chapter 2: ROS 2 Architecture](../../chapter2/intro.md)
