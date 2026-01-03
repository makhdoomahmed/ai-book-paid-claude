---
id: chapter1-ros2-install
title: "ROS 2 Humble Installation"
sidebar_position: 2
description: "Install ROS 2 Humble from official repositories on Ubuntu 22.04"
keywords: ["ROS 2", "Humble", "installation", "apt", "packages"]
---

# ROS 2 Humble Installation

ROS 2 Humble is a long-term support (LTS) release designed for Ubuntu 22.04. This section covers the official installation procedure using precompiled binaries from the ROS 2 package repositories.

## About ROS 2 Humble

- **Release Date**: May 2023
- **Support Duration**: Through May 2028 (5 years LTS)
- **Target Platform**: Ubuntu 22.04 LTS
- **Build System**: colcon (successor to catkin)
- **Middleware**: DDS (Data Distribution Service)
- **Python Version**: 3.10+ (3.11 in Ubuntu 22.04)

## Prerequisites

- ✅ Ubuntu 22.04 LTS installed and configured
- ✅ Internet connection
- ✅ Sudo access
- ✅ ~2 GB disk space for installation

## Installation Method 1: Binary Packages (Recommended)

### Step 1: Set Up Repositories

First, configure the ROS 2 package repositories:

```bash
# Install curl if not already present
sudo apt install curl -y

# Add the ROS key
sudo curl -sSL https://repo.ros2.org/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg

# Add ROS 2 repository
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://repo.ros2.org/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
```

### Step 2: Update Package Cache

```bash
# Update package lists
sudo apt update

# Upgrade existing packages
sudo apt upgrade -y
```

### Step 3: Install ROS 2 Humble

Choose one of the following installation options:

**Full Desktop Installation** (Recommended for learning):
```bash
sudo apt install ros-humble-desktop -y
```

**ROS Base Installation** (Minimal):
```bash
sudo apt install ros-humble-ros-base -y
```

**Development Tools Bundle** (For advanced users):
```bash
sudo apt install ros-humble-desktop-full -y
```

### Step 4: Install Development Tools

```bash
# colcon build tool
sudo apt install python3-colcon-common-extensions -y

# Additional useful tools
sudo apt install python3-rosdep python3-rosinstall python3-rosinstall-generator -y

# ROS 2 build dependencies
rosdep update
```

## Installation Method 2: Build from Source

For advanced users or custom configurations:

### Step 1: Install Build Dependencies

```bash
sudo apt install -y \
  build-essential \
  cmake \
  git \
  python3-colcon-common-extensions \
  python3-flake8 \
  python3-pip \
  python3-pytest-cov \
  python3-rosdep \
  python3-setuptools \
  python3-vcstool \
  wget
```

### Step 2: Create ROS 2 Workspace

```bash
# Create workspace directory
mkdir -p ~/ros2_humble/src
cd ~/ros2_humble

# Download ROS 2 sources
wget https://github.com/ros2/ros2/releases/download/release-humble-20230526/humble-20230526-linux-jammy-amd64-tar.bz2

# Extract
tar -xjf humble-20230526-linux-jammy-amd64-tar.bz2

# Install dependencies
rosdep install --from-paths . --ignore-src -y --rosdistro humble
```

### Step 3: Build ROS 2

```bash
# Build with colcon
colcon build --symlink-install

# This may take 20-60 minutes depending on system resources
```

## Environment Setup

### Configure Shell Environment

Add ROS 2 to your shell profile. Choose one:

**For Bash**:
```bash
# Edit ~/.bashrc
nano ~/.bashrc

# Add at end:
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=0

# Save: Ctrl+O, Enter, Ctrl+X
```

**For Zsh**:
```bash
# Edit ~/.zshrc
nano ~/.zshrc

# Add at end:
source /opt/ros/humble/setup.zsh
export ROS_DOMAIN_ID=0
```

**Apply changes**:
```bash
source ~/.bashrc  # or ~/.zshrc for Zsh
```

### Understand ROS_DOMAIN_ID

```
ROS_DOMAIN_ID: Isolates ROS 2 nodes on the network
- Value: 0-232 (default is 0)
- Usage: export ROS_DOMAIN_ID=123
- Purpose: Allows multiple ROS 2 systems on same network
```

## Verify Installation

### Test 1: Check ROS 2 Version

```bash
ros2 --version
# Output: ROS 2 humble (major.minor.patch)

# Detailed version information
ros2 --version --repositories
```

### Test 2: Check Environment Variables

```bash
# Verify ROS 2 installation path
echo $ROS_DISTRO
# Output: humble

# Check ROS installation directory
echo $ROS_PREFIX
# Output: /opt/ros/humble
```

### Test 3: List Available Commands

```bash
# List ROS 2 commands
ros2 -h

# Test package discovery
ros2 pkg list | head -10

# Should show packages like rclpy, rclcpp, std_msgs, etc.
```

### Test 4: Run Talker-Listener Demo

This is a simple pub-sub example:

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

Expected output on Terminal 2:
```
[INFO] [1234567890.123456789] [talker]: Publishing: 'Hello World: <count>'
```

Expected output on Terminal 1:
```
[INFO] [1234567890.123456789] [listener]: I heard: 'Hello World: <count>'
```

## Troubleshooting

### Command "ros2" not found

**Problem**: Terminal doesn't recognize ros2 command

**Solution**:
```bash
# Source setup file immediately
source /opt/ros/humble/setup.bash

# Or add to ~/.bashrc
nano ~/.bashrc
# Add: source /opt/ros/humble/setup.bash
```

### Missing Demo Packages

**Problem**: `demo_nodes_cpp` not found

**Solution**:
```bash
# Install demo packages
sudo apt install ros-humble-demo-nodes-cpp -y

# List installed demo packages
apt list --installed | grep ros-humble-demo
```

### Permission Denied When Installing

**Problem**: sudo password required or permission error

**Solution**:
```bash
# Ensure user is in sudo group
sudo usermod -aG sudo $USER

# Apply immediately
newgrp sudo

# Or log out and log back in
```

### Duplicate Publications Error

**Problem**: Getting "duplicate publications" error when running talker

**Solution**:
```bash
# Check ROS_DOMAIN_ID
echo $ROS_DOMAIN_ID

# Set unique domain ID if multiple systems on network
export ROS_DOMAIN_ID=42

# Or add to ~/.bashrc for permanent change
```

## Advanced Installation Options

### Install Specific Components

```bash
# Language support
ros-humble-rclpy          # Python client library
ros-humble-rclcpp         # C++ client library

# Standard messages
ros-humble-std-msgs       # Basic message types
ros-humble-geometry-msgs  # Geometry message types
ros-humble-sensor-msgs    # Sensor message types

# Tools
ros-humble-rviz2          # 3D visualization
ros-humble-rqt            # Qt-based GUI tools
```

### Update ROS 2 Packages

```bash
# Check for updates
sudo apt update

# Update all ROS 2 packages
sudo apt upgrade ros-humble-* -y

# Update specific package
sudo apt install ros-humble-desktop --only-upgrade
```

### Clean/Reinstall

```bash
# Remove all ROS 2 packages
sudo apt remove "ros-*" -y

# Remove ROS repositories
sudo rm /etc/apt/sources.list.d/ros2.list

# Clean apt cache
sudo apt clean
```

## Installation Statistics

After complete installation, you'll have:

| Component | Count |
|-----------|-------|
| ROS 2 packages | 500+ |
| Python packages | 1000+ |
| C++ libraries | 100+ |
| Disk space used | ~2-5 GB |
| Installation time | 5-15 minutes |

## Next Steps

Once ROS 2 Humble is installed:

1. ✅ **Complete**: ROS 2 Humble installed
2. **Next**: Proceed to [Workspace Setup](./workspace-setup.md)
3. **Then**: [Installation Verification](./verification.md)

## References

- [Official ROS 2 Humble Documentation](https://docs.ros.org/en/humble/)
- [ROS 2 Installation Guide](https://docs.ros.org/en/humble/Installation.html)
- [ROS 2 Package Repository](https://repo.ros2.org/)
- [Troubleshooting ROS 2](https://docs.ros.org/en/humble/Troubleshooting.html)
