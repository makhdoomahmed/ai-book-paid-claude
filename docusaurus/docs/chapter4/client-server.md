---
id: chapter4-client-server
title: "Client-Server Implementation"
sidebar_position: 2
description: "Build ROS 2 service servers and clients with error handling"
keywords: ["service server", "service client", "request-response", "callbacks", "async calls", "error handling"]
---

# Client-Server Implementation

Now that you understand `.srv` definitions, let's build servers that handle requests and clients that send them.

## Service Server Basics

### Creating a Service Server

A service server waits for requests, processes them, and returns responses:

```python
from rclpy.node import Node
from example_interfaces.srv import AddTwoInts

class MathServer(Node):
    def __init__(self):
        super().__init__('math_server')

        # Create service
        self.srv = self.create_service(
            AddTwoInts,
            '/add',
            self.add_callback
        )

    def add_callback(self, request, response):
        # Process request
        response.sum = request.a + request.b

        self.get_logger().info(
            f'Received: {request.a} + {request.b} = {response.sum}'
        )

        return response

def main():
    import rclpy
    rclpy.init()
    node = MathServer()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
```

**Key points:**
- `create_service()` takes: service type, service name, callback
- Callback receives: request object, response object
- **Must return** the response object
- Server runs continuously until shutdown

### Handling Complex Requests

Services often need to validate and transform data:

```python
from example_interfaces.srv import Trigger
from geometry_msgs.msg import PoseStamped
import math

class RobotService(Node):
    def __init__(self):
        super().__init__('robot_service')
        self.initialized = False

        self.create_service(Trigger, '/initialize', self.initialize_cb)
        self.create_service(Trigger, '/calibrate', self.calibrate_cb)

    def initialize_cb(self, request, response):
        try:
            self.perform_initialization()
            response.success = True
            response.message = 'Robot initialized successfully'
            self.initialized = True
        except Exception as e:
            response.success = False
            response.message = f'Initialization failed: {str(e)}'

        return response

    def calibrate_cb(self, request, response):
        # Check precondition
        if not self.initialized:
            response.success = False
            response.message = 'Robot must be initialized first'
            return response

        try:
            self.perform_calibration()
            response.success = True
            response.message = 'Calibration complete'
        except Exception as e:
            response.success = False
            response.message = str(e)

        return response

    def perform_initialization(self):
        # Initialization logic
        pass

    def perform_calibration(self):
        # Calibration logic
        pass
```

---

## Service Client Patterns

### Synchronous Service Calls

A **synchronous** call blocks until response arrives:

```python
from example_interfaces.srv import AddTwoInts

class MathClient(Node):
    def __init__(self):
        super().__init__('math_client')

        # Create client
        self.client = self.create_client(AddTwoInts, '/add')

        # Wait for service to be available
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting...')

    def call_service(self, a, b):
        # Create request
        request = AddTwoInts.Request()
        request.a = a
        request.b = b

        # Call synchronously (blocks)
        response = self.client.call(request)

        self.get_logger().info(f'Result: {response.sum}')
        return response.sum
```

**When to use:**
- Simple one-time queries
- Need response before continuing
- Acceptable to wait a few milliseconds

### Asynchronous Service Calls

Non-blocking calls using futures:

```python
from rclpy.task import Future

class AsyncMathClient(Node):
    def __init__(self):
        super().__init__('async_math_client')

        self.client = self.create_client(AddTwoInts, '/add')
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for service...')

    def call_async(self, a, b):
        request = AddTwoInts.Request()
        request.a = a
        request.b = b

        # Call asynchronously (returns immediately)
        future = self.client.call_async(request)

        # Add callback for when response arrives
        future.add_done_callback(self.response_callback)

    def response_callback(self, future):
        try:
            response = future.result()
            self.get_logger().info(f'Result: {response.sum}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')
```

**When to use:**
- Multiple concurrent requests
- Don't want to block execution
- Event-driven architecture

---

## Error Handling and Timeouts

### Handling Service Failures

```python
from rclpy.node import Node
from example_interfaces.srv import AddTwoInts

class RobustClient(Node):
    def __init__(self):
        super().__init__('robust_client')
        self.client = self.create_client(AddTwoInts, '/add')

        # Timeout: 2 seconds
        self.timeout_sec = 2.0

    def safe_call(self, a, b):
        # Check service availability
        if not self.client.service_is_ready():
            self.get_logger().error('Service /add not available')
            return None

        request = AddTwoInts.Request()
        request.a = a
        request.b = b

        try:
            # Call with timeout
            response = self.client.call(request)

            # Validate response
            if response is None:
                self.get_logger().error('Received null response')
                return None

            return response.sum

        except Exception as e:
            self.get_logger().error(f'Service call failed: {type(e).__name__}: {e}')
            return None
```

### Retry Logic

```python
class RetryClient(Node):
    def __init__(self):
        super().__init__('retry_client')
        self.client = self.create_client(AddTwoInts, '/add')
        self.max_retries = 3

    def call_with_retry(self, a, b):
        for attempt in range(self.max_retries):
            try:
                if not self.client.service_is_ready():
                    self.get_logger().info(
                        f'Attempt {attempt+1}/{self.max_retries}: Service not ready'
                    )
                    time.sleep(0.5)  # Wait before retry
                    continue

                request = AddTwoInts.Request()
                request.a = a
                request.b = b

                response = self.client.call(request)
                return response.sum

            except Exception as e:
                self.get_logger().warn(
                    f'Attempt {attempt+1}/{self.max_retries} failed: {e}'
                )
                if attempt < self.max_retries - 1:
                    time.sleep(0.5)

        self.get_logger().error(f'Failed after {self.max_retries} attempts')
        return None
```

---

## Server-Side Best Practices

### Validation and Error Responses

```python
class ValidatingServer(Node):
    def __init__(self):
        super().__init__('validating_server')
        self.create_service(AddTwoInts, '/add', self.add_callback)

    def add_callback(self, request, response):
        # Validate input ranges
        if request.a < -1000000 or request.a > 1000000:
            self.get_logger().warn(f'Request.a out of range: {request.a}')
            # Set invalid response
            response.sum = 0
            return response

        if request.b < -1000000 or request.b > 1000000:
            self.get_logger().warn(f'Request.b out of range: {request.b}')
            response.sum = 0
            return response

        # Process
        response.sum = request.a + request.b
        return response
```

### Non-Blocking Server Processing

```python
from threading import Thread
import time

class AsyncProcessingServer(Node):
    def __init__(self):
        super().__init__('async_processing_server')
        self.create_service(Trigger, '/process', self.process_cb)

    def process_cb(self, request, response):
        # Start long operation in background
        # Return immediately to unblock service
        thread = Thread(
            target=self.long_operation,
            args=(response,)
        )
        thread.start()

        # Return placeholder response immediately
        response.success = True
        response.message = 'Processing started'
        return response

    def long_operation(self, response):
        # This runs in background without blocking
        time.sleep(5)
        self.get_logger().info('Long operation complete')
```

---

## Client-Server Communication Flow

```
Timeline of a Service Call:

┌─────────────┐                           ┌─────────────┐
│   Client    │                           │   Server    │
└──────┬──────┘                           └──────┬──────┘
       │                                         │
       │  1. wait_for_service() ────────────→   │
       │  (checks if server available)           │
       │                                         │
       │  2. call_async(request) ────────────→  │
       │                                   [process]
       │  (returns Future immediately)           │
       │                                         │
       │  (application continues)           4. return response
       │                                  ←──────────────
       │  3. future.done() checks status        │
       │                                         │
       │  5. response received,                 │
       │     future done=True                   │
       │                                         │
       └─────────────────────────────────────────┘
```

---

## Complete Example: Path Planning Server

```python
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from custom_interfaces.srv import PlanPath
import math

class PathPlanner(Node):
    def __init__(self):
        super().__init__('path_planner')
        self.create_service(PlanPath, '/plan_path', self.plan_callback)
        self.get_logger().info('Path planner ready')

    def plan_callback(self, request, response):
        try:
            # Validate input
            start = request.start
            goal = request.goal

            if start.header.frame_id != goal.header.frame_id:
                response.success = False
                response.message = 'Start and goal in different frames'
                return response

            # Plan path
            path = self.simple_plan(start.pose, goal.pose)

            response.path = path
            response.success = True
            response.message = f'Planned {len(path)} waypoints'

        except Exception as e:
            response.success = False
            response.message = f'Planning failed: {str(e)}'

        return response

    def simple_plan(self, start, goal):
        # Simple linear interpolation (replace with real algorithm)
        waypoints = []
        steps = 10

        for i in range(steps + 1):
            t = i / steps
            point = PoseStamped()
            point.pose.position.x = start.position.x + t * (goal.position.x - start.position.x)
            point.pose.position.y = start.position.y + t * (goal.position.y - start.position.y)
            point.pose.orientation = goal.orientation
            waypoints.append(point)

        return waypoints

def main():
    import rclpy
    rclpy.init()
    node = PathPlanner()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
```

---

## Key Takeaways

✅ **Service servers** handle requests synchronously
✅ **Callbacks must return response** objects
✅ **Clients can call synchronously** (blocking) or asynchronously (futures)
✅ **Always validate** input before processing
✅ **Check service availability** before calling
✅ **Use try-except** for robust error handling
✅ **Keep callbacks quick** - use threads for long operations

---

## Next Section

→ [Actions vs Services](./actions-vs-services.md)

Learn when services are insufficient and actions provide better semantics.
