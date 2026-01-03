---
id: chapter5-testing-ros2
title: "Testing ROS 2"
sidebar_position: 6
description: "Write reliable tests for ROS 2 nodes"
keywords: ["testing", "pytest", "unittest", "rostest", "mocking"]
---

# Testing ROS 2

Writing tests ensures your code works correctly and prevents regressions.

## Unit Testing with pytest

```python
# tests/test_my_node.py
import pytest
import rclpy
from my_package.my_node import MyNode

@pytest.fixture
def ros_context():
    rclpy.init()
    yield
    rclpy.shutdown()

def test_node_initialization(ros_context):
    node = MyNode()
    assert node.get_name() == 'my_node'
    node.destroy_node()

def test_callback_processing(ros_context):
    node = MyNode()
    # Test callback logic
    assert node.process_data(5, 3) == 8
    node.destroy_node()
```

## Testing Subscribers

```python
def test_subscription(ros_context):
    """Test that node receives and processes messages"""
    from rclpy.executors import SingleThreadedExecutor
    from std_msgs.msg import Float32

    # Create test node and publisher
    test_pub = rclpy.create_node('test_pub')
    pub = test_pub.create_publisher(Float32, '/test_topic', 10)
    node = MyNode()

    # Publish message
    msg = Float32(data=42.0)
    pub.publish(msg)

    # Give time for message delivery
    executor = SingleThreadedExecutor()
    executor.add_node(node)
    executor.add_node(test_pub)
    for _ in range(10):
        executor.spin_once(timeout_sec=0.1)

    # Verify node processed message
    assert node.last_received_value == 42.0
    node.destroy_node()
    test_pub.destroy_node()
```

## Testing Services

```python
def test_service_call(ros_context):
    """Test service server and client"""
    from example_interfaces.srv import AddTwoInts

    # Start service
    server_node = MyServiceServer()

    # Create client
    client_node = rclpy.create_node('test_client')
    client = client_node.create_client(AddTwoInts, '/add')

    # Wait for service
    assert client.wait_for_service(timeout_sec=2.0)

    # Call service
    req = AddTwoInts.Request(a=5, b=3)
    future = client.call_async(req)

    # Give time for response
    rclpy.spin_until_future_complete(server_node, future, timeout_sec=1.0)

    # Verify response
    response = future.result()
    assert response.sum == 8

    server_node.destroy_node()
    client_node.destroy_node()
```

## Integration Testing with Launch

```python
# tests/test_integration.py
import pytest
from launch import LaunchDescription
from launch_ros.actions import Node
from launch_testing.actions import ReadyToTest
import launch_testing

@pytest.mark.launch_test
def generate_test_description():
    return LaunchDescription([
        Node(
            package='my_package',
            executable='my_node',
            name='my_node'
        ),
        ReadyToTest()
    ])

def test_nodes_startup(launch_service, proc_output):
    """Test that nodes start successfully"""
    # launch_service starts the launch description
    # proc_output captures stdout/stderr
    assert 'my_node' in proc_output.getvalue()
```

## Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=my_package tests/

# Run specific test
pytest tests/test_my_node.py::test_node_initialization

# Run with verbose output
pytest -v tests/
```

## Best Practices

✅ Test edge cases and error conditions
✅ Mock external dependencies
✅ Use fixtures for setup/teardown
✅ Aim for >80% code coverage
✅ Keep tests fast (parallel where possible)
✅ Test both success and failure paths

---

## Key Takeaways

✅ **Unit tests** validate individual functions
✅ **Integration tests** validate complete systems
✅ **pytest** is the standard for ROS 2
✅ **Mocking** isolates code for testing
✅ **Coverage** shows how much code is tested

---

## Next Steps

Congratulations! You've completed Chapter 5. You now understand visualization, simulation, coordinate transforms, debugging, and testing — everything needed to build sophisticated robot systems!
