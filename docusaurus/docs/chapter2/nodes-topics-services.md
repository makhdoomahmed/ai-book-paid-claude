---
id: chapter2-nodes-topics-services
title: "Nodes, Topics & Services"
sidebar_position: 2
description: "Learn about ROS 2 nodes, topics (publish-subscribe), and services (request-response)"
keywords: ["nodes", "topics", "services", "publishers", "subscribers", "communication"]
---

# Nodes, Topics & Services

This section covers the three fundamental building blocks of ROS 2: **nodes**, **topics**, and **services**. Together, they enable distributed, loosely-coupled robotics applications.

## What is a Node?

A **node** is an executable ROS 2 program that performs a specific task. Think of it as:
- A process that runs in your system
- An independent entity that can run on different machines
- A building block that communicates with other nodes

### Node Characteristics

```
┌─────────────────────────┐
│      ROS 2 Node         │
├─────────────────────────┤
│ • Name: /my_node        │
│ • Namespace: /robot     │
│ • Parameters            │
│ • Publishers            │
│ • Subscribers           │
│ • Services              │
│ • Actions               │
└─────────────────────────┘
```

### Simple Node Lifecycle

```bash
# Create a node
my_node = rclpy.create_node('my_node')

# Do work
while True:
    rclpy.spin_once(my_node)

# Clean up
my_node.destroy_node()
```

---

## Topics: Asynchronous Publishing

**Topics** are named buses for **one-way, asynchronous communication**. One node publishes data; many nodes subscribe.

### Topic Concept

```
Publisher Node            Topic              Subscriber Nodes
   (Sensor)           [/sensor_data]        (Processing)
      ▼                    ▼                      ▼
   Publishes ──────→  DDS Topic  ←────── Subscribes
    Message                                   Message
```

### Topic Characteristics

- **Asynchronous**: Publisher doesn't wait for subscribers
- **One-to-many**: One publisher, many subscribers
- **Fire-and-forget**: No acknowledgment required
- **Loose coupling**: Nodes don't know about each other
- **High throughput**: Efficient for sensor data

### Example: Temperature Sensor Topic

```python
# Publisher: Reads temperature, publishes every 1 second
from rclpy.node import Node
from std_msgs.msg import Float32

class TemperaturePublisher(Node):
    def __init__(self):
        super().__init__('temp_publisher')
        # Create publisher
        self.publisher = self.create_publisher(
            Float32,
            '/temperature',
            qos_profile_=10  # Keep last 10 messages
        )
        # Publish every 1 second
        self.timer = self.create_timer(1.0, self.timer_callback)

    def timer_callback(self):
        msg = Float32()
        msg.data = read_sensor_temperature()
        self.publisher.publish(msg)
```

### Example: Subscriber

```python
# Subscriber: Receives temperature updates
class TemperatureSubscriber(Node):
    def __init__(self):
        super().__init__('temp_subscriber')
        # Create subscriber
        self.subscription = self.create_subscription(
            Float32,
            '/temperature',
            self.callback,
            qos_profile_=10
        )

    def callback(self, msg):
        self.get_logger().info(f'Temperature: {msg.data}°C')
```

---

## Services: Synchronous Request-Response

**Services** enable **synchronous, request-response communication**. A client sends a request; a server responds.

### Service Concept

```
Client Node              Service              Server Node
  (Planner)          [/compute_path]         (Planner)
      ▼                   ▼                       ▼
   Sends Request ──────→ Service ←────── Waits for Request
      ↑                                          │
      └──────── Receives Response ──────────────┘
      (blocks until response)
```

### Service Characteristics

- **Synchronous**: Client waits for response
- **One-to-one**: One client, one server per call
- **Request-response**: Always paired
- **Tightly coupled**: Client knows server exists
- **Low latency**: Good for control commands

### Example: Path Planning Service

```python
# Server: Provides path planning service
from example_interfaces.srv import AddTwoInts

class PathPlanner(Node):
    def __init__(self):
        super().__init__('path_planner')
        # Create service
        self.srv = self.create_service(
            ComputePath,
            '/plan_path',
            self.plan_callback
        )

    def plan_callback(self, request, response):
        # request: start_pos, goal_pos
        # Compute path
        path = self.compute_path(
            request.start_position,
            request.goal_position
        )
        # Fill response
        response.path = path
        response.success = True
        return response
```

### Example: Service Client

```python
# Client: Requests a path plan
class Navigation(Node):
    def __init__(self):
        super().__init__('navigation')
        # Create client
        self.client = self.create_client(
            ComputePath,
            '/plan_path'
        )
        # Wait for service to be ready
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available...')

    def request_path(self, start, goal):
        request = ComputePath.Request()
        request.start_position = start
        request.goal_position = goal

        # Send request (blocks until response)
        future = self.client.call_async(request)
        # Handle response
        rclpy.spin_until_future_complete(self, future)
        return future.result()
```

---

## Topics vs Services: When to Use?

| Scenario | Use Topic | Use Service |
|----------|-----------|-------------|
| Continuous sensor data | ✅ | ❌ |
| Robot movement updates | ✅ | ❌ |
| One-time computation request | ❌ | ✅ |
| Remote procedure call | ❌ | ✅ |
| High-frequency data | ✅ | ❌ |
| Query information | ❌ | ✅ |
| Action feedback (intermediate results) | ✅ | ❌ |

---

## Multi-Node System Example

Here's how nodes, topics, and services work together:

```
┌──────────────────────────────────────────────────┐
│         Robot Navigation System                   │
├──────────────────────────────────────────────────┤
│                                                   │
│  ┌─────────────┐      Topic:/camera_data        │
│  │   Camera    ├──────────────────────────┐      │
│  │   Node      │                          ▼      │
│  └─────────────┘                    ┌──────────┐ │
│                                     │ Vision   │ │
│  ┌─────────────┐      Topic:/      │ Proc     │ │
│  │   IMU       ├──────objects       │ Node     │ │
│  │   Node      │                    └─────┬────┘ │
│  └─────────────┘                          │      │
│                              Topic:/path  │      │
│                                          ▼      │
│  ┌──────────────────┐             ┌──────────┐ │
│  │  Navigation Node │────Service──│ Planner  │ │
│  │  (reads topics)  │ /plan_path  │ Node     │ │
│  └──────────────────┘             └──────────┘ │
│         │                                       │
│         └──Topic:/motor_commands─┐             │
│                                  ▼             │
│                           ┌──────────────┐     │
│                           │ Motor Driver │     │
│                           │ Node         │     │
│                           └──────────────┘     │
└──────────────────────────────────────────────────┘
```

---

## Best Practices

### Topic Design

- ✅ Use descriptive topic names: `/robot_1/camera/rgb_image`
- ✅ Organize with namespaces: `/robot_1/*`, `/robot_2/*`
- ✅ Document message types in code comments
- ❌ Don't use generic names: `/data`, `/info`

### Service Design

- ✅ Use services for critical operations (planning, control)
- ✅ Name services as verbs: `/compute_path`, `/set_color`
- ✅ Define clear request and response structures
- ❌ Don't use services for high-frequency operations

### Node Design

- ✅ One responsibility per node (single responsibility principle)
- ✅ Use parameters for configuration
- ✅ Implement graceful shutdown
- ❌ Don't make monolithic nodes doing everything

---

## Key Concepts Summary

| Concept | Purpose | Pattern | Speed |
|---------|---------|---------|-------|
| **Node** | Executable task | Process | N/A |
| **Topic** | Async messaging | Pub-Sub | Fast |
| **Service** | Sync request | Client-Server | Slower |

---

## Next Section

→ [Middleware & DDS](./middleware-dds.md)

Learn how ROS 2 uses DDS to enable reliable communication across networks.

## References

- [ROS 2 Nodes Documentation](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Nodes.html)
- [ROS 2 Topics Documentation](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Topic.html)
- [ROS 2 Services Documentation](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Services.html)
- [ROS 2 Client Library Design](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Client-Libraries.html)
