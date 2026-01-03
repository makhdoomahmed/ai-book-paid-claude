---
id: chapter1-verification
title: "Installation Verification"
sidebar_position: 4
description: "Verify that ROS 2 Humble is correctly installed and functioning"
keywords: ["verification", "testing", "diagnostics", "troubleshooting", "setup"]
---

# Installation Verification

Before proceeding to actual development, verify that your ROS 2 Humble installation is complete and functioning correctly. This section provides comprehensive checks and diagnostics.

## Quick Verification Checklist

| Check | Command | Expected Output |
|-------|---------|-----------------|
| Ubuntu Version | `lsb_release -a` | `Release: 22.04` |
| ROS 2 Version | `ros2 --version` | `ROS 2 humble (...)` |
| Python Version | `python3 --version` | `Python 3.10+` |
| colcon Version | `colcon --version` | `colcon x.x.x` |
| Workspace Source | `echo $ROS_DISTRO` | `humble` |
| Packages Listed | `ros2 pkg list \| wc -l` | `> 100` |
| Demo Nodes | `ros2 run demo_nodes_cpp talker` | Publishing messages |

## System Environment Verification

### Check OS Information

```bash
# Display OS information
uname -a

# Expected output format:
# Linux [hostname] 5.15.0-#-generic #-Ubuntu SMP [date] [time] x86_64 x86_64 x86_64 GNU/Linux

# Verify Ubuntu 22.04
lsb_release -a

# Expected:
# Distributor ID:	Ubuntu
# Release:	22.04
# Codename:	jammy
```

### Check Python Installation

```bash
# Python version
python3 --version
# Expected: Python 3.10.x or 3.11.x

# Python binary location
which python3
# Expected: /usr/bin/python3

# Check pip
python3 -m pip --version
# Expected: pip x.x.x from /usr/lib/python3.x/...

# List Python packages
pip list | grep -i ros
# Expected output like: rosdep2, rosinstall, etc.
```

## ROS 2 Installation Verification

### Verify ROS 2 Distro

```bash
# Check ROS 2 distribution name
echo $ROS_DISTRO
# Expected: humble

# Check ROS 2 installation directory
echo $ROS_PREFIX
# Expected: /opt/ros/humble

# Verify files exist
ls -la /opt/ros/humble/
# Expected: Directory with bin/, lib/, share/, etc.
```

### Verify ROS 2 Version

```bash
# Display ROS 2 version
ros2 --version
# Expected: ROS 2 humble (released May 2023)

# Detailed version
ros2 --version --repositories
# Shows detailed version and repository information
```

### Verify Setup Scripts

```bash
# Check setup scripts exist
ls -la /opt/ros/humble/setup.*
# Expected: setup.bash, setup.zsh, setup.sh

# Source and check environment
source /opt/ros/humble/setup.bash
env | grep -i ros
# Expected: ROS_DISTRO=humble, ROS_VERSION, etc.
```

## Package and Command Verification

### List Available Packages

```bash
# Count ROS 2 packages
ros2 pkg list | wc -l
# Expected: 400+ packages

# Display first 20 packages
ros2 pkg list | head -20

# Example output:
# actionlib_msgs
# builtin_interfaces
# geometry_msgs
# rcl
# rclcpp
# rclpy
# std_msgs
# ...
```

### Verify Core Packages

```bash
# Check for essential packages
ros2 pkg list | grep -E "(rclcpp|rclpy|std_msgs|geometry_msgs)"
# Should list all these packages

# Detailed info on a package
ros2 pkg info std_msgs
# Shows path, version, maintainer, etc.
```

### List ROS 2 Commands

```bash
# Display all ros2 commands
ros2 -h
# Expected output with subcommands like:
# action      Introspect and invoke ROS actions
# bag         Utilities for rosbag
# daemon      Interact with the ROS 2 daemon
# interface   List or show ROS interfaces
# launch      Launch ROS 2 nodes
# msg         Display ROS message type information
# multicast   ROS multicast network testing
# node        Introspect ROS nodes
# param       Interact with node parameters
# pkg         Utilities for working with ROS packages
# run         Run a ROS 2 executable
# service     Introspect and call ROS services
# topic       Tools for ROS topics
# ...
```

## Build Tools Verification

### Verify colcon

```bash
# Check colcon version
colcon --version
# Expected: colcon x.x.x

# Verify colcon extensions
colcon plugin list --base-paths /opt/ros/humble/lib/colcon_core/plugin_system
# Lists available plugins

# Test colcon build
cd ~/ros2_ws
colcon build --help | head -20
# Shows build options
```

### Verify Python Build Tools

```bash
# Check ament packages
python3 -m pip list | grep ament
# Expected: ament-cmake, ament-cmake-core, ament-index-python, etc.

# Check rosdep
rosdep --version
# Expected: version X.X.X

# Update rosdep database
rosdep update
# Expected: "default_rosdeps.yaml ... already up-to-date"
```

## Demo Application Testing

### Run Talker-Listener Demo

This is the fundamental ROS 2 pub-sub test. This verifies middleware, messaging, and node communication.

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

**Expected Output on Terminal 1** (Listener):
```
[INFO] [xxxxxxx.xxxxxx] [listener]: I heard: 'Hello World: 0'
[INFO] [xxxxxxx.xxxxxx] [listener]: I heard: 'Hello World: 1'
[INFO] [xxxxxxx.xxxxxx] [listener]: I heard: 'Hello World: 2'
...
```

**Expected Output on Terminal 2** (Talker):
```
[INFO] [xxxxxxx.xxxxxx] [talker]: Publishing: 'Hello World: 0'
[INFO] [xxxxxxx.xxxxxx] [talker]: Publishing: 'Hello World: 1'
[INFO] [xxxxxxx.xxxxxx] [talker]: Publishing: 'Hello World: 2'
...
```

**What This Verifies**:
- ✅ ROS 2 installation correct
- ✅ Middleware (DDS) operational
- ✅ Publisher/Subscriber communication working
- ✅ Message serialization functional
- ✅ Node discovery active

### Python Demo (Alternative)

```bash
# Terminal 1 - Start listener
source /opt/ros/humble/setup.bash
ros2 run demo_nodes_py listener

# Terminal 2 - Start talker
source /opt/ros/humble/setup.bash
ros2 run demo_nodes_py talker

# Should work identically to C++ version
```

## Workspace Verification

### Verify Workspace Setup

```bash
# Check workspace exists
ls -la ~/ros2_ws/
# Expected: src/, build/, install/, log/

# Verify setup scripts
ls -la ~/ros2_ws/install/setup.*
# Expected: setup.bash, setup.zsh, setup.sh

# Check environment after sourcing
source ~/ros2_ws/install/setup.bash
echo $AMENT_PREFIX_PATH
# Expected: Includes ~/ros2_ws/install before /opt/ros/humble/install
```

### Verify Custom Packages

```bash
# List packages in workspace
source ~/ros2_ws/install/setup.bash
ros2 pkg list | grep my_

# If created my_py_package and my_cpp_package:
# Expected: my_py_package, my_cpp_package
```

## Network and Communication Verification

### Test Multicast Communication

```bash
# Terminal 1
ros2 multicast receive

# Terminal 2
ros2 multicast send "Hello ROS 2"

# Terminal 1 should receive:
# Received from xxx.xxx.xxx.xxx: Hello ROS 2
```

### Check Network Interfaces

```bash
# List network interfaces
ip addr show

# Check which interface ROS 2 uses
netstat -tulnp | grep -i udp
# ROS 2 uses UDP for DDS communication

# Test connectivity
ping -c 3 127.0.0.1  # Loopback
ping -c 3 8.8.8.8     # External (if internet available)
```

## Diagnostics Commands

### Inspect Running Nodes

If talker/listener are running, in a third terminal:

```bash
# List active nodes
ros2 node list
# Expected: /talker, /listener

# Get node info
ros2 node info /talker
# Shows subscriptions, publications, services, actions

# List topics
ros2 topic list
# Expected: /parameter_events, /rosout, /chatter

# Echo topic messages
ros2 topic echo /chatter
# Shows live messages:
# data: Hello World: X
# ---
```

### Service and Action Discovery

```bash
# List services
ros2 service list

# List actions
ros2 action list

# Check a service (if any running)
ros2 service type /service_name

# Test service call
ros2 service call /service_name service_type '{args}'
```

## System Health Diagnostics

### Check System Resources

```bash
# CPU and memory usage
top -bn1 | head -20

# Disk space
df -h

# System uptime
uptime

# Kernel logs (for errors)
dmesg | tail -20
```

### ROS 2 Specific Diagnostics

```bash
# Check ROS 2 daemon status
ps aux | grep ros2_daemon

# List active publishers and subscribers
ros2 topic list -v
# Shows topics with types and counts

# Display QoS settings
ros2 topic info /chatter
# Shows QoS profile information
```

## Common Verification Issues

### Issue: "ros2 command not found"

```bash
# Check if environment sourced
echo $ROS_DISTRO

# If empty, source setup
source /opt/ros/humble/setup.bash

# Verify
echo $ROS_DISTRO  # Should output: humble
```

### Issue: Talker Doesn't Connect to Listener

```bash
# Check ROS_DOMAIN_ID
echo $ROS_DOMAIN_ID

# If different on talker vs listener, set same:
export ROS_DOMAIN_ID=0

# Check localhost connectivity
ping 127.0.0.1

# Check DDS middleware
ros2 doctor
```

### Issue: "demo_nodes_cpp not found"

```bash
# Install demo packages
sudo apt install ros-humble-demo-nodes-cpp -y

# Or use Python version
sudo apt install ros-humble-demo-nodes-py -y

# List installed demo packages
apt list --installed | grep demo
```

### Issue: Multiple ROS 2 Versions Installed

```bash
# Check installed versions
apt list --installed | grep "ros-\w\+-"

# Verify which version is sourced
echo $ROS_PREFIX

# If multiple, explicitly source correct one
source /opt/ros/humble/setup.bash
```

## Verification Report Template

Save this output for documentation:

```bash
#!/bin/bash
# ROS 2 Humble Verification Report

echo "=== System Information ==="
uname -a
lsb_release -a

echo "=== Python Version ==="
python3 --version

echo "=== ROS 2 Version ==="
ros2 --version

echo "=== Environment ==="
echo "ROS_DISTRO: $ROS_DISTRO"
echo "ROS_PREFIX: $ROS_PREFIX"
echo "AMENT_PREFIX_PATH: $AMENT_PREFIX_PATH"

echo "=== Package Count ==="
ros2 pkg list | wc -l

echo "=== colcon Version ==="
colcon --version

echo "=== Workspace Status ==="
ls -la ~/ros2_ws/install/

echo "=== Verification Complete ==="
```

Run and save:
```bash
bash verify.sh > verification_report.txt
```

## Next Steps

Once verification is complete:

1. ✅ **Complete**: Installation verified
2. **Next**: Proceed to [Lab 1: Hands-On Exercises](../labs/lab1/overview.md)

## References

- [ROS 2 Humble Troubleshooting](https://docs.ros.org/en/humble/Troubleshooting.html)
- [ROS Doctor Tool](https://docs.ros.org/en/humble/Guides/ros-doctor.html)
- [DDS Troubleshooting](https://docs.ros.org/en/humble/Guides/DDS-Troubleshooting.html)
- [ROS 2 Testing Guide](https://docs.ros.org/en/humble/Guides/Testing.html)
