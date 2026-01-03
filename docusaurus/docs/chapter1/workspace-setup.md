---
id: chapter1-workspace-setup
title: "Workspace Setup"
sidebar_position: 3
description: "Create and configure your first ROS 2 development workspace"
keywords: ["workspace", "colcon", "build", "development", "project structure"]
---

# Workspace Setup

A ROS 2 workspace is a directory where you develop, build, and organize your ROS 2 packages. This section covers creating your first workspace and understanding its structure.

## What is a ROS 2 Workspace?

A workspace is a folder containing:

```
ros2_ws/                     # Workspace root
├── src/                     # Source packages (your code)
│   ├── package1/
│   ├── package2/
│   └── ...
├── build/                   # Build files (auto-generated)
│   ├── package1/
│   └── ...
├── install/                 # Installation directory (auto-generated)
│   ├── package1/
│   └── ...
└── log/                     # Build logs (auto-generated)
    └── ...
```

**Key Concepts**:
- **src/**: Your source code (you maintain this)
- **build/**: Intermediate build artifacts (colcon generates)
- **install/**: Ready-to-use packages (colcon generates)
- **log/**: Build output and error logs (colcon generates)

## Create Your First Workspace

### Step 1: Create Workspace Directory

```bash
# Create workspace directory
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws

# Verify directory structure
tree -L 2 ~/ros2_ws/
# Output:
# ros2_ws/
# └── src/
```

### Step 2: Add Source Code

For now, we'll use existing ROS 2 packages. You can add your own packages later.

```bash
# Create a simple test package structure
cd ~/ros2_ws/src

# Create a Python package
ros2 pkg create --build-type ament_python my_py_package

# Create a C++ package (optional)
ros2 pkg create --build-type ament_cmake my_cpp_package
```

Check the created structure:

```bash
# List packages
ls -la ~/ros2_ws/src/

# View package structure
tree ~/ros2_ws/src/my_py_package/
# Output:
# my_py_package/
# ├── package.xml          # Package metadata
# ├── setup.py            # Python setup script
# ├── setup.cfg           # Setup configuration
# ├── resource/           # Resource files
# └── my_py_package/       # Python module
#     └── __init__.py
```

### Step 3: Build the Workspace

Navigate to workspace root and build:

```bash
# Go to workspace root
cd ~/ros2_ws

# Build workspace (compiles all packages)
colcon build

# Output will show:
# Starting >>> [package names]
# Finished <<< [package name] [0.00s]
# Summary: X packages finished [X.XXs]
```

**Build Options**:

```bash
# Build specific package
colcon build --packages-select my_py_package

# Build with verbose output
colcon build --event-handlers console_direct+

# Build symlink-install (faster, for development)
colcon build --symlink-install

# Parallel build jobs
colcon build --parallel-workers 4
```

## Workspace Structure Details

### Python Package Structure

```
my_py_package/
├── package.xml              # Package description
├── setup.py                 # Python setup file
├── setup.cfg               # Setup configuration
├── resource/               # Resource directory
│   └── my_py_package
├── test/                   # Test files
│   ├── test_copyright.py
│   ├── test_flake8.py
│   └── test_pep257.py
└── my_py_package/          # Python package (importable)
    └── __init__.py

# Example package.xml
<?xml version="1.0"?>
<?xml-model href="http://download.ros.org/schema/package_format3.xsd" schematypens="http://www.w3.org/2001/XMLSchema"?>
<package format="3">
  <name>my_py_package</name>
  <version>0.0.0</version>
  <description>My first ROS 2 package</description>
  <maintainer email="user@example.com">User Name</maintainer>
  <license>TODO: License declaration</license>

  <test_depend>ament_copyright</test_depend>
  <test_depend>ament_flake8</test_depend>
  <test_depend>ament_pep257</test_depend>

  <export>
    <build_type>ament_python</build_type>
  </export>
</package>
```

### C++ Package Structure

```
my_cpp_package/
├── package.xml             # Package description
├── CMakeLists.txt          # CMake build configuration
├── include/                # Header files
│   └── my_cpp_package/
├── src/                    # Source files
│   └── main.cpp
└── test/                   # Test files

# Example CMakeLists.txt
cmake_minimum_required(VERSION 3.8)
project(my_cpp_package)

# Find dependencies
find_package(ament_cmake REQUIRED)

# Add executable
add_executable(my_node src/main.cpp)

# Install targets
install(TARGETS my_node
  DESTINATION lib/${PROJECT_NAME})

# Find and run tests
if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependency()
endif()

ament_package()
```

## Source Setup Scripts

### Automatic Setup

After building, source the setup script to use your workspace:

```bash
# Source setup script
source ~/ros2_ws/install/setup.bash

# For Zsh
source ~/ros2_ws/install/setup.zsh
```

### Make It Permanent

Add workspace to shell profile:

```bash
# Edit bashrc
nano ~/.bashrc

# Add at end:
source ~/ros2_ws/install/setup.bash

# Save and apply
source ~/.bashrc
```

### Verify Workspace is Sourced

```bash
# Check environment
echo $AMENT_PREFIX_PATH

# Output should include /home/user/ros2_ws/install

# List packages in workspace
ros2 pkg list | grep my_

# Output should show: my_py_package, my_cpp_package
```

## Overlay Workspaces

Stack multiple workspaces on top of each other:

```bash
# Workspace hierarchy
/opt/ros/humble/install/        # Underlay (ROS 2 installation)
       ↓
~/ros2_ws/install/              # Overlay 1 (your main workspace)
       ↓
~/dev_ws/install/               # Overlay 2 (development workspace)
```

**Example**: Create development workspace over main workspace

```bash
# Create development workspace
mkdir -p ~/dev_ws/src
cd ~/dev_ws

# Create a new package
ros2 pkg create --build-type ament_python dev_package

# Build dev workspace
colcon build

# Source in correct order (Underlays first!)
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
source ~/dev_ws/install/setup.bash

# Check overlay
echo $AMENT_PREFIX_PATH
# Output: /home/user/dev_ws/install:/home/user/ros2_ws/install:/opt/ros/humble/install
```

## Common Tasks

### List All Packages

```bash
# List packages in current workspace
ros2 pkg list

# List with namespace
ros2 pkg list | grep my_

# Get package metadata
ros2 pkg info my_py_package
```

### Search Package Location

```bash
# Find package directory
ros2 pkg prefix my_py_package
# Output: /home/user/ros2_ws/install/my_py_package

# Find specific file in package
find $(ros2 pkg prefix my_py_package) -name "*.py"
```

### Clean Build Artifacts

```bash
# Remove build/install/log directories
cd ~/ros2_ws
rm -rf build install log

# Or use colcon clean
colcon clean all

# Rebuild
colcon build
```

## Troubleshooting

### Build Fails - Dependencies Not Found

```bash
# Install missing dependencies
rosdep install --from-paths src --ignore-src -r -y

# Update rosdep database
rosdep update
```

### Package Not Found After Build

```bash
# Problem: ros2 pkg list doesn't show your package

# Solution: Source the install setup
source ~/ros2_ws/install/setup.bash

# Verify
ros2 pkg list | grep my_package
```

### Build Caching Issues

```bash
# Problem: Changes not reflected in build

# Solution: Clean and rebuild
cd ~/ros2_ws
colcon clean all
colcon build
```

### Python Module Import Error

```bash
# Problem: "ModuleNotFoundError: No module named..."

# Solution: Check PYTHONPATH
echo $PYTHONPATH

# Re-source setup
source ~/ros2_ws/install/setup.bash
```

## Build Performance Optimization

### Parallel Building

```bash
# Detect CPU count and use all cores
colcon build --parallel-workers 0

# Or specify exact number
colcon build --parallel-workers 8
```

### Incremental Builds

```bash
# Only rebuild changed packages
colcon build --packages-skip-by-dep my_package_name

# Build single package
colcon build --packages-select my_py_package
```

### Disk Space Usage

```bash
# Check disk usage
du -sh ~/ros2_ws/*

# Output example:
# 150M    build/
# 200M    install/
# 10M     log/
# 5M      src/
```

## Advanced Workspace Configuration

### Custom Workspace Locations

```bash
# Use workspace anywhere
mkdir -p /opt/custom_ros_ws/src
cd /opt/custom_ros_ws
colcon build

# Source custom workspace
source /opt/custom_ros_ws/install/setup.bash
```

### Multiple Installations

```bash
# Development branch
cd ~/ros2_humble_dev/src
colcon build

# Stable branch
cd ~/ros2_humble_stable/src
colcon build

# Switch between versions
source ~/ros2_humble_dev/install/setup.bash      # or
source ~/ros2_humble_stable/install/setup.bash
```

## Next Steps

Once your workspace is set up:

1. ✅ **Complete**: Workspace created and built
2. **Next**: Proceed to [Installation Verification](./verification.md)
3. **Then**: [Lab 1: Verification Exercises](../labs/lab1/overview.md)

## References

- [ROS 2 Workspace Documentation](https://docs.ros.org/en/humble/Tutorials/Beginner-Client-Libraries/Creating-Your-First-ROS2-Package.html)
- [colcon Documentation](https://colcon.readthedocs.io/)
- [ROS 2 Package Structure Guide](https://docs.ros.org/en/humble/Concepts/Basic/About-Packages.html)
- [ament Build System](https://docs.ros.org/en/humble/Guides/Ament-CMake-Documentation.html)
