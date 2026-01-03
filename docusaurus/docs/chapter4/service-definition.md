---
id: chapter4-service-definition
title: "Service Definition"
sidebar_position: 2
description: "Learn to define custom ROS 2 service types using .srv files"
keywords: ["service definition", ".srv files", "request", "response", "message types"]
---

# Service Definition

Services are defined in `.srv` files that describe the **request** and **response** message structure.

## .srv File Format

A `.srv` file contains two sections separated by `---`:

```
# my_package/srv/ComputePath.srv
geometry_msgs/PoseStamped start_pose
geometry_msgs/PoseStamped goal_pose
float32 max_distance
---
Path path
bool success
string message
```

**Structure**:
- **Before `---`**: Request fields (what client sends)
- **After `---`**: Response fields (what server returns)

## Message Types

You can use any ROS 2 message type:

```
# Primitive types
bool flag
int32 count
float64 value
string name

# Composite types
geometry_msgs/Pose position
sensor_msgs/Image camera_data

# Arrays
geometry_msgs/Point[] points
int32[] values
```

## Common Service Patterns

### Simple Query
```
# GetValue.srv
---
float32 value
```

### Configuration
```
# SetParameter.srv
string parameter_name
float32 value
---
bool success
```

### Computation
```
# AddTwoInts.srv
int64 a
int64 b
---
int64 sum
```

### Complex Pattern
```
# PlanMotion.srv
geometry_msgs/PoseStamped start
geometry_msgs/PoseStamped goal
---
trajectory_msgs/JointTrajectory trajectory
bool success
string error_message
```

## Building Service Types

In `CMakeLists.txt`:

```cmake
rosidl_generate_interfaces(${PROJECT_NAME}
  "srv/MyService.srv"
  DEPENDENCIES geometry_msgs
)
```

In `package.xml`:

```xml
<depend>rosidl_default_generators</depend>
<depend>geometry_msgs</depend>
```

## Accessing in Python

```python
from my_package.srv import MyService

request = MyService.Request()
request.field1 = value1

response = MyService.Response()
response.result = value2
```

---

## Next Section

→ [Client-Server Implementation](./client-server.md)
