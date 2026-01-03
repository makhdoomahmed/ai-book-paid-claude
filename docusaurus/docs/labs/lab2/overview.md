---
id: lab2-overview
title: "Lab 2: Architecture Concepts"
sidebar_position: 1
description: "Hands-on exercises applying ROS 2 architecture concepts: nodes, topics, services, and executors"
keywords: ["lab", "exercises", "nodes", "topics", "services", "pub-sub", "architecture"]
---

# Lab 2: Architecture Concepts

Welcome to Lab 2! This lab reinforces the architecture concepts from Chapter 2 with **hands-on coding exercises**.

## Lab Goals

By completing Lab 2, you will:

- ✅ Create and run ROS 2 nodes
- ✅ Implement publisher-subscriber communication
- ✅ Implement service client-server communication
- ✅ Use different executors and callback groups
- ✅ Debug multi-node systems
- ✅ Apply QoS policies correctly

## Time Estimate

| Exercise | Time |
|----------|------|
| Exercise 1: Basic Node | 20 min |
| Exercise 2: Publisher-Subscriber | 30 min |
| Exercise 3: Service Communication | 30 min |
| Exercise 4: Multi-Threaded Execution | 25 min |
| **Total** | **~2 hours** |

## Prerequisites

- ✅ Chapter 1 completed (ROS 2 installation)
- ✅ Chapter 2 read (architecture concepts)
- ✅ Terminal and editor setup
- ✅ ROS 2 workspace created (~/ros2_ws)

---

## Exercise 1: Create Your First Node

### Objective

Create a minimal ROS 2 node that runs a timer callback.

### Task 1.1: Node with Timer

```bash
# Navigate to workspace
cd ~/ros2_ws/src

# Create package
ros2 pkg create my_node_demo --build-type ament_python

# Create Python file
cat > my_node_demo/my_node_demo/simple_node.py << 'EOF'
import rclpy
from rclpy.node import Node

class SimpleNode(Node):
    def __init__(self):
        super().__init__('simple_node')

        # Create a timer that calls callback every 1 second
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.counter = 0

    def timer_callback(self):
        self.counter += 1
        self.get_logger().info(f'Timer callback: count = {self.counter}')

def main():
    rclpy.init()
    node = SimpleNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        print('\nNode interrupted')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
EOF
```

### Task 1.2: Entry Point

Edit `my_node_demo/setup.py`:

```python
entry_points={
    'console_scripts': [
        'simple_node = my_node_demo.simple_node:main',
    ],
},
```

### Task 1.3: Build and Run

```bash
cd ~/ros2_ws
colcon build --packages-select my_node_demo
source install/setup.bash

# Run the node
ros2 run my_node_demo simple_node

# Expected output:
# [INFO] [simple_node]: Timer callback: count = 1
# [INFO] [simple_node]: Timer callback: count = 2
# ... (every second)
```

### Verification

```bash
# In another terminal:
source ~/ros2_ws/install/setup.bash

# List nodes
ros2 node list
# Should show: /simple_node

# Get node info
ros2 node info /simple_node
```

---

## Exercise 2: Publisher-Subscriber Pattern

### Objective

Create a publisher node that sends messages and a subscriber node that receives them.

### Task 2.1: Publisher Node

```python
# my_node_demo/my_node_demo/temperature_publisher.py

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
import random

class TemperaturePublisher(Node):
    def __init__(self):
        super().__init__('temperature_publisher')

        # Create publisher
        self.publisher = self.create_publisher(
            Float32,
            '/temperature',
            qos_profile_=10
        )

        # Publish every 0.5 seconds
        self.timer = self.create_timer(0.5, self.timer_callback)

    def timer_callback(self):
        msg = Float32()
        msg.data = 20.0 + random.uniform(-2.0, 2.0)  # 20°C ± 2°C

        self.publisher.publish(msg)
        self.get_logger().info(f'Publishing temperature: {msg.data:.1f}°C')

def main():
    rclpy.init()
    node = TemperaturePublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Task 2.2: Subscriber Node

```python
# my_node_demo/my_node_demo/temperature_subscriber.py

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

class TemperatureSubscriber(Node):
    def __init__(self):
        super().__init__('temperature_subscriber')

        # Create subscriber
        self.subscription = self.create_subscription(
            Float32,
            '/temperature',
            self.callback,
            qos_profile_=10
        )

        self.message_count = 0

    def callback(self, msg):
        self.message_count += 1
        self.get_logger().info(
            f'[Message {self.message_count}] Temperature: {msg.data:.1f}°C'
        )

def main():
    rclpy.init()
    node = TemperatureSubscriber()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Task 2.3: Update Entry Points

Edit `setup.py`:

```python
entry_points={
    'console_scripts': [
        'temperature_pub = my_node_demo.temperature_publisher:main',
        'temperature_sub = my_node_demo.temperature_subscriber:main',
    ],
},
```

### Task 2.4: Test Communication

```bash
# Build
cd ~/ros2_ws
colcon build --packages-select my_node_demo
source install/setup.bash

# Terminal 1: Run subscriber
ros2 run my_node_demo temperature_sub

# Terminal 2: Run publisher
ros2 run my_node_demo temperature_pub

# Expected: Subscriber receives temperature messages
```

### Task 2.5: Inspect Communication

```bash
# Terminal 3:
ros2 topic list
# Shows: /temperature

ros2 topic echo /temperature
# Shows messages in real-time

ros2 topic hz /temperature
# Shows publish frequency (should be ~2 Hz)
```

---

## Exercise 3: Service Communication

### Objective

Create a service server and client for on-demand computation.

### Task 3.1: Create Service Definition

```bash
# Create interfaces package
ros2 pkg create my_interfaces --build-type ament_cmake

# Create service file
mkdir -p my_interfaces/srv

cat > my_interfaces/srv/AddTwoFloats.srv << 'EOF'
float32 first
float32 second
---
float32 sum
EOF
```

### Task 3.2: Service Server

```python
# my_node_demo/my_node_demo/math_service.py

import rclpy
from rclpy.node import Node
from my_interfaces.srv import AddTwoFloats

class MathService(Node):
    def __init__(self):
        super().__init__('math_service')

        self.service = self.create_service(
            AddTwoFloats,
            '/add_numbers',
            self.add_callback
        )

    def add_callback(self, request, response):
        self.get_logger().info(
            f'Computing: {request.first} + {request.second}'
        )
        response.sum = request.first + request.second
        self.get_logger().info(f'Result: {response.sum}')
        return response

def main():
    rclpy.init()
    node = MathService()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Task 3.3: Service Client

```python
# my_node_demo/my_node_demo/math_client.py

import rclpy
from rclpy.node import Node
from my_interfaces.srv import AddTwoFloats

class MathClient(Node):
    def __init__(self):
        super().__init__('math_client')

        self.client = self.create_client(AddTwoFloats, '/add_numbers')

        # Wait for service
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting...')

    def call_service(self, a, b):
        request = AddTwoFloats.Request()
        request.first = float(a)
        request.second = float(b)

        self.get_logger().info(f'Sending request: {a} + {b}')

        future = self.client.call_async(request)
        rclpy.spin_until_future_complete(self, future)

        if future.result() is not None:
            result = future.result().sum
            self.get_logger().info(f'Result: {result}')
        else:
            self.get_logger().error('Service call failed')

def main():
    rclpy.init()
    node = MathClient()

    # Call service with arguments or interactively
    import sys
    if len(sys.argv) == 3:
        node.call_service(sys.argv[1], sys.argv[2])
    else:
        node.call_service(5.0, 3.0)

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Task 3.4: Test Service

```bash
# Terminal 1: Run service server
ros2 run my_node_demo math_service

# Terminal 2: Call service
ros2 run my_node_demo math_client
# Should output: Result: 8.0

# Or use command line
ros2 service call /add_numbers my_interfaces/srv/AddTwoFloats "{first: 10.0, second: 20.0}"
```

---

## Exercise 4: Multi-Threaded Execution

### Objective

Compare single-threaded and multi-threaded executors with callback groups.

### Task 4.1: Slow Callback Node

```python
# my_node_demo/my_node_demo/slow_callbacks.py

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import time

class SlowCallbacks(Node):
    def __init__(self):
        super().__init__('slow_callbacks')

        self.create_subscription(String, '/fast', self.fast_callback, 10)
        self.create_subscription(String, '/slow', self.slow_callback, 10)

    def fast_callback(self, msg):
        start = time.time()
        self.get_logger().info(f'[FAST] Start: {msg.data}')
        time.sleep(0.1)  # 100ms work
        elapsed = time.time() - start
        self.get_logger().info(f'[FAST] Done in {elapsed:.3f}s')

    def slow_callback(self, msg):
        start = time.time()
        self.get_logger().info(f'[SLOW] Start: {msg.data}')
        time.sleep(0.5)  # 500ms work (blocking!)
        elapsed = time.time() - start
        self.get_logger().info(f'[SLOW] Done in {elapsed:.3f}s')

def main():
    rclpy.init()
    node = SlowCallbacks()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Task 4.2: Publish Test Messages

```bash
# Trigger slow callback
ros2 topic pub --once /slow std_msgs/msg/String "{data: 'test'}"

# (While slow is running) trigger fast callback
ros2 topic pub --once /fast std_msgs/msg/String "{data: 'test'}"

# With SingleThreadedExecutor: fast waits for slow (550ms total)
# With MultiThreadedExecutor: both run in parallel (500ms total)
```

---

## Success Checklist

- ✅ Exercise 1: Simple node runs with timer
- ✅ Exercise 2: Publisher and subscriber communicate
- ✅ Exercise 3: Service server and client work
- ✅ Exercise 4: Understand executor differences

---

## Common Issues

### Issue: "Package not found"

```bash
# Make sure to source workspace
source ~/ros2_ws/install/setup.bash
```

### Issue: "Service not available"

```bash
# Make sure server is running in another terminal
ros2 run my_node_demo math_service
```

### Issue: QoS mismatch

```bash
# Check topic info
ros2 topic info /topic_name
# Compare publisher and subscriber QoS
```

---

## Next Steps

→ [Chapter 3: Publisher-Subscriber Deep Dive](../../chapter3/intro.md)

Continue with advanced pub/sub patterns and best practices.

## References

- [ROS 2 Node Creation](https://docs.ros.org/en/humble/Tutorials/Beginner-Client-Libraries/Writing-A-Simple-Py-Publisher-And-Subscriber.html)
- [ROS 2 Services](https://docs.ros.org/en/humble/Tutorials/Beginner-Client-Libraries/Writing-A-Simple-Py-Service-And-Client.html)
- [ROS 2 Custom Interfaces](https://docs.ros.org/en/humble/Tutorials/Beginner-Client-Libraries/Custom-ROS2-Interfaces.html)
