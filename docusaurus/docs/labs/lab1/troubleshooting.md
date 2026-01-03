---
id: lab1-troubleshooting
title: "Lab 1: Troubleshooting"
sidebar_position: 3
description: "Solutions to common problems encountered during Lab 1 verification exercises"
keywords: ["troubleshooting", "errors", "debugging", "solutions", "help"]
---

# Lab 1: Troubleshooting

Common issues and solutions encountered during Lab 1 exercises.

## Issue 1: "ros2: command not found"

### Problem
```bash
$ ros2 --version
ros2: command not found
```

### Root Cause
ROS 2 environment variables not loaded in shell.

### Solution
```bash
# Source setup file immediately
source /opt/ros/humble/setup.bash

# Then verify
ros2 --version
# Output: ROS 2 humble (...)
```

### Make Permanent
```bash
# Add to ~/.bashrc
nano ~/.bashrc

# Add this line at end:
source /opt/ros/humble/setup.bash

# Save and reload
source ~/.bashrc
```

---

## Issue 2: Empty Environment Variables

### Problem
```bash
$ echo $ROS_DISTRO
(empty - nothing printed)

$ echo $ROS_PREFIX
(empty)
```

### Root Cause
Setup file not sourced in current terminal.

### Solution
```bash
# Source setup in every new terminal
source /opt/ros/humble/setup.bash

# Verify
echo $ROS_DISTRO
# Should output: humble
```

### Tip
- Always source setup file in **every new terminal**
- Add to ~/.bashrc to automate this

---

## Issue 3: Talker-Listener Messages Not Connecting

### Problem
Listener node running, but talker's messages don't appear on listener.

### Common Cause: Different ROS_DOMAIN_ID

**Check**:
```bash
echo $ROS_DOMAIN_ID
```

**Solution** - Set same domain ID in both terminals:
```bash
# Terminal 1 (listener)
export ROS_DOMAIN_ID=0
ros2 run demo_nodes_cpp listener

# Terminal 2 (talker)
export ROS_DOMAIN_ID=0
ros2 run demo_nodes_cpp talker

# Should now communicate
```

### Alternative: Network Issues

```bash
# Verify network connectivity
ping 127.0.0.1
# Should respond with replies

# Check network interfaces
ip addr show
# Should show at least lo (loopback)
```

---

## Issue 4: "demo_nodes_cpp not found"

### Problem
```bash
$ ros2 run demo_nodes_cpp talker
Package 'demo_nodes_cpp' not found
```

### Solution
Install demo packages:

```bash
# Install C++ demo
sudo apt install ros-humble-demo-nodes-cpp -y

# Or Python demo
sudo apt install ros-humble-demo-nodes-py -y

# Verify installation
ros2 pkg list | grep demo
```

### Verify
```bash
# Now this should work
ros2 run demo_nodes_cpp talker
```

---

## Issue 5: Workspace Packages Not Found

### Problem
```bash
$ ros2 pkg list | grep my_
(no output - packages not found)
```

### Root Cause
Workspace not sourced, or build failed.

### Solution
```bash
# 1. Verify workspace was built
cd ~/ros2_ws
ls install/
# Should show: my_py_package and my_cpp_package directories

# 2. Source workspace
source ~/ros2_ws/install/setup.bash

# 3. Try again
ros2 pkg list | grep my_
# Should now show: my_cpp_package, my_py_package
```

### If Still Not Found
```bash
# Rebuild workspace
cd ~/ros2_ws
colcon clean all
colcon build

# Source again
source ~/ros2_ws/install/setup.bash
```

---

## Issue 6: colcon build Fails

### Problem
```bash
$ colcon build
... build errors ...
FAILED
```

### Common Causes

**Missing Dependencies**:
```bash
# Install system dependencies
rosdep install --from-paths src --ignore-src -y

# Then rebuild
colcon build
```

**C++ Compilation Errors**:
```bash
# Check error messages in log/
cat log/[latest_package]/stderr

# Common fix: dependencies in CMakeLists.txt
```

**Python Errors**:
```bash
# Usually related to setup.py or setup.cfg
# Check for syntax errors, reread the file

# Rebuild with verbose output
colcon build --event-handlers console_direct+
```

---

## Issue 7: "ros2 node list" Shows No Nodes

### Problem
```bash
$ ros2 node list
(empty - no nodes listed)
```

### Root Cause
Talker/listener not running or ROS_DOMAIN_ID mismatch.

### Solution
```bash
# 1. Check if processes are running
ps aux | grep demo_nodes

# 2. If not running, start them
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=0

# Terminal 1
ros2 run demo_nodes_cpp talker &

# Terminal 2
ros2 run demo_nodes_cpp listener &

# 3. List nodes (in new terminal)
export ROS_DOMAIN_ID=0
ros2 node list
```

---

## Issue 8: "ros2 topic echo /chatter" Shows No Messages

### Problem
```bash
$ ros2 topic echo /chatter
(waits, no output)
```

### Root Cause
Topic not being published or subscribed.

### Solution
```bash
# 1. Verify talker is running
ros2 node list
# Should show: /talker

# 2. Verify topic exists
ros2 topic list
# Should include: /chatter

# 3. If not running, start talker
source /opt/ros/humble/setup.bash
ros2 run demo_nodes_cpp talker

# 4. In another terminal, echo topic
ros2 topic echo /chatter
```

---

## Issue 9: Permission Denied Errors

### Problem
```bash
sudo: command not found
# OR
sudo: no password entry for user 'username'
```

### Solution
```bash
# Check if user is in sudo group
groups $USER

# If 'sudo' not listed, add user
su - root
usermod -aG sudo username

# Or use visudo (safer)
sudo visudo
# Add: username ALL=(ALL) NOPASSWD:ALL

# Log out and back in for changes to take effect
```

---

## Issue 10: Multiple ROS 2 Versions Installed

### Problem
```bash
$ apt list --installed | grep ros-
ros-humble-*  (multiple versions)
```

### Root Cause
Different ROS 2 distributions installed (iron, rolling, etc.).

### Solution
```bash
# Explicitly source correct version
source /opt/ros/humble/setup.bash

# Verify
echo $ROS_DISTRO
# Should output: humble

# If needed, remove other versions
sudo apt remove ros-iron-* -y
```

---

## Diagnostic Commands

If still having issues, run these diagnostic commands:

```bash
# System info
uname -a
lsb_release -a

# ROS 2 environment
echo $ROS_DISTRO
echo $ROS_PREFIX
echo $AMENT_PREFIX_PATH

# Network connectivity
ping -c 3 127.0.0.1

# Process status
ps aux | grep ros2

# Package count
ros2 pkg list | wc -l

# Active nodes
ros2 node list

# Active topics
ros2 topic list

# Kernel logs (check for errors)
dmesg | tail -20
```

**Save output** for reference:
```bash
# Create diagnostic report
(
  echo "=== System ==="
  uname -a
  echo "=== ROS 2 ==="
  ros2 --version
  echo $ROS_DISTRO
  echo "=== Network ==="
  ping -c 1 127.0.0.1
  echo "=== Packages ==="
  ros2 pkg list | wc -l
) > diagnostic_report.txt
```

---

## Still Having Issues?

If your issue isn't listed here:

1. **Check full error message** - Read all the text, not just the last line
2. **Review Chapter 1** - Re-read relevant sections
3. **Search online** - Your error is likely common
4. **Check ROS 2 docs** - [ROS 2 Troubleshooting](https://docs.ros.org/en/humble/Troubleshooting.html)

---

## Next Steps

- ✅ Issue resolved? → Go to [Chapter 2](../../chapter2/intro.md)
- ❌ Still stuck? → Review [Chapter 1 Verification](../verification.md)


