---
id: lab4-service-server
title: "Exercise 1: Service Server Implementation"
sidebar_position: 2
description: "Build a service server with request handling and client with error management"
keywords: ["service server", "service client", "error handling", "lab exercise"]
---

# Exercise 1: Service Server Implementation

In this exercise, you'll implement a complete service server-client pair with error handling and validation.

## Scenario

You're building a calculator service for a robot. The service should:
- Accept two integers
- Return their sum
- Validate inputs (reject values > 1000)
- Log all operations

Then create a robust client that handles errors gracefully.

## Part 1: Define the Service

**Create file**: `my_robot_pkg/srv/Calculate.srv`

```
int32 a
int32 b
---
int32 result
bool success
string message
```

**Update CMakeLists.txt:**

```cmake
rosidl_generate_interfaces(${PROJECT_NAME}
  "srv/Calculate.srv"
)
```

**Update package.xml:**

```xml
<depend>rosidl_default_generators</depend>
```

**Build:**

```bash
cd ~/ros2_ws
colcon build --packages-select my_robot_pkg
source install/setup.bash
```

## Part 2: Implement Service Server

**Create file**: `my_robot_pkg/my_robot_pkg/service_server.py`

```python
from rclpy.node import Node
from my_robot_pkg.srv import Calculate

class CalculatorServer(Node):
    def __init__(self):
        super().__init__('calculator_server')

        self.srv = self.create_service(
            Calculate,
            '/calculate',
            self.calculate_callback
        )

        self.operation_count = 0
        self.get_logger().info('Calculator service ready at /calculate')

    def calculate_callback(self, request, response):
        # Validate inputs
        if abs(request.a) > 1000 or abs(request.b) > 1000:
            response.success = False
            response.message = 'Input values must be <= 1000'
            response.result = 0
            self.get_logger().warn(
                f'Invalid input: a={request.a}, b={request.b}'
            )
            return response

        # Calculate
        response.result = request.a + request.b
        response.success = True
        response.message = f'{request.a} + {request.b} = {response.result}'

        self.operation_count += 1
        self.get_logger().info(
            f'Operation #{self.operation_count}: {response.message}'
        )

        return response

def main():
    import rclpy
    rclpy.init()
    node = CalculatorServer()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

**Create entry point in setup.py:**

```python
entry_points={
    'console_scripts': [
        'service_server = my_robot_pkg.service_server:main',
    ],
},
```

**Build and run:**

```bash
colcon build
source install/setup.bash
ros2 run my_robot_pkg service_server
```

## Part 3: Test Service Manually

In another terminal:

```bash
# Call service with valid input
ros2 service call /calculate my_robot_pkg/srv/Calculate "{a: 5, b: 3}"

# Expected response:
# requester: making request #1
# waiting for response...
# response:
#   result: 8
#   success: true
#   message: 5 + 3 = 8

# Test with invalid input
ros2 service call /calculate my_robot_pkg/srv/Calculate "{a: 2000, b: 3}"

# Expected response:
# result: 0
# success: false
# message: 'Input values must be <= 1000'
```

## Part 4: Implement Service Client

**Create file**: `my_robot_pkg/my_robot_pkg/service_client.py`

```python
from rclpy.node import Node
from my_robot_pkg.srv import Calculate
import time

class CalculatorClient(Node):
    def __init__(self):
        super().__init__('calculator_client')

        self.client = self.create_client(Calculate, '/calculate')

        # Wait for service availability
        while not self.client.wait_for_service(timeout_sec=2.0):
            self.get_logger().warn('Service not available, waiting...')

    def call_calculator(self, a, b):
        """Call calculator service with error handling"""
        # Validate inputs before sending
        if not isinstance(a, int) or not isinstance(b, int):
            self.get_logger().error('Inputs must be integers')
            return None

        request = Calculate.Request()
        request.a = a
        request.b = b

        try:
            # Call synchronously
            response = self.client.call(request)

            if response.success:
                self.get_logger().info(f'Success: {response.message}')
                return response.result
            else:
                self.get_logger().error(f'Server error: {response.message}')
                return None

        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')
            return None

def main():
    import rclpy
    rclpy.init()

    client = CalculatorClient()

    # Test cases
    test_cases = [
        (5, 3),      # Valid
        (100, 200),  # Valid
        (2000, 1),   # Invalid (too large)
        (-50, 50),   # Valid
    ]

    for a, b in test_cases:
        result = client.call_calculator(a, b)
        if result is not None:
            print(f'{a} + {b} = {result}')
        time.sleep(0.5)

    client.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

**Update setup.py:**

```python
entry_points={
    'console_scripts': [
        'service_server = my_robot_pkg.service_server:main',
        'service_client = my_robot_pkg.service_client:main',
    ],
},
```

## Part 5: Test Client-Server Integration

**Terminal 1**: Start server

```bash
ros2 run my_robot_pkg service_server
```

**Terminal 2**: Run client

```bash
ros2 run my_robot_pkg service_client
```

**Expected output in terminal 2:**

```
Success: 5 + 3 = 8
Success: 100 + 200 = 300
Server error: Input values must be <= 1000
Success: -50 + 50 = 0
```

## Acceptance Criteria

- [ ] Service definition compiles without errors
- [ ] Server responds to valid requests
- [ ] Server rejects invalid inputs
- [ ] Client handles successful responses
- [ ] Client handles error responses gracefully
- [ ] Client logs all operations
- [ ] Manual service call works with ros2 service call
- [ ] Client can be started before or after server

## Challenges (Optional)

1. **Add retry logic**: Modify client to retry failed calls up to 3 times
2. **Add timeout handling**: Make client timeout after 5 seconds
3. **Add logging file**: Log all service calls to a file
4. **Add operation limits**: Prevent operations > 1 per second

## Key Learning Points

✅ Service definitions define request/response structure
✅ Servers must validate input before processing
✅ Clients should check service availability
✅ Error handling is essential for robustness
✅ Always log service operations for debugging

## Next Exercise

→ [Exercise 2: Action Implementation](./action-implementation.md)
