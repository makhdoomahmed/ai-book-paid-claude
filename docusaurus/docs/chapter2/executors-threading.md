---
id: chapter2-executors-threading
title: "Executors & Threading"
sidebar_position: 5
description: "Master ROS 2 executors and threading models for concurrent callback processing"
keywords: ["executors", "threading", "callbacks", "single-threaded", "multi-threaded", "concurrency"]
---

# Executors & Threading

**Executors** manage how ROS 2 executes callbacks. They control whether callbacks run sequentially (single-threaded) or in parallel (multi-threaded). Choosing the right executor is critical for performance and safety.

## What is an Executor?

An executor is a **callback processing engine** that:
- Waits for events (subscriptions, timers, services)
- Executes corresponding callbacks
- Manages thread resources
- Controls concurrency and timing

```
Event Loop (Executor)
    │
    ├─→ Event: Message received on /topic_1
    │   └─→ Execute: subscription_callback_1()
    │
    ├─→ Event: Timer fired
    │   └─→ Execute: timer_callback()
    │
    └─→ Event: Service request received
        └─→ Execute: service_callback()
```

---

## Single-Threaded Executor

**Default**: Processes callbacks **sequentially** in a single thread.

### Behavior

```
Main Thread (Single Executor)
    │
    └─→ While True:
        ├─→ Wait for next event
        ├─→ Execute callback_1() [complete before moving on]
        ├─→ Execute callback_2() [complete before moving on]
        ├─→ Execute callback_3() [complete before moving on]
        └─→ Loop back to wait
```

### Example

```python
from rclpy.executors import SingleThreadedExecutor
import rclpy

def create_node_with_callbacks():
    rclpy.init()
    node = rclpy.create_node('my_node')

    # Create subscriptions
    node.create_subscription(String, '/topic_1', callback_1, 10)
    node.create_subscription(Float32, '/topic_2', callback_2, 10)

    # Create executor
    executor = SingleThreadedExecutor()
    executor.add_node(node)

    # Run (blocks forever)
    executor.spin()

    node.destroy_node()
    rclpy.shutdown()

def callback_1(msg):
    print(f"Callback 1: {msg.data}")
    time.sleep(0.1)  # Simulate work

def callback_2(msg):
    print(f"Callback 2: {msg.data}")
    time.sleep(0.1)  # Simulate work
```

### Characteristics

| Aspect | Single-Threaded |
|--------|---|
| **Concurrency** | Sequential (one at a time) |
| **Thread count** | 1 |
| **Thread safety** | No synchronization needed |
| **Latency** | Higher if callbacks are slow |
| **Memory** | Lower |
| **Use case** | Simple nodes, sequential logic |

### Problem: Blocking Callbacks

If one callback is slow, **all others are blocked**:

```
Timeline:
T=0  Event A triggers callback_A() [slow, takes 500ms]
     T=0-500ms: Callback_A runs

T=100 Event B arrives (but A is still running)
     → Event B is queued, must wait for A to finish

T=500 Callback_A finishes
     → Now callback_B executes (50ms too late!)

Result: callback_B delayed by 500ms
```

---

## Multi-Threaded Executor

Processes callbacks **concurrently** using a thread pool.

### Behavior

```
Thread Pool (Multi-Threaded Executor)
    │
    ├─→ Thread 1: Executes callback_A()
    ├─→ Thread 2: Executes callback_B()
    ├─→ Thread 3: Executes callback_C()
    └─→ Thread 4: Waiting for next event

All callbacks run in parallel!
```

### Example

```python
from rclpy.executors import MultiThreadedExecutor
import rclpy

def create_node_with_multithreading():
    rclpy.init()
    node = rclpy.create_node('my_node')

    # Create subscriptions
    node.create_subscription(String, '/topic_1', callback_1, 10)
    node.create_subscription(Float32, '/topic_2', callback_2, 10)

    # Create multi-threaded executor
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)

    # Run (blocks forever, but callbacks run in parallel)
    executor.spin()

    node.destroy_node()
    rclpy.shutdown()

def callback_1(msg):
    print(f"Callback 1 starts: {msg.data}")
    time.sleep(0.5)  # Slow operation
    print(f"Callback 1 done")

def callback_2(msg):
    print(f"Callback 2 starts: {msg.data}")
    time.sleep(0.1)  # Fast operation
    print(f"Callback 2 done")
```

### Parallel Execution Timeline

```
With MultiThreadedExecutor (4 threads):

T=0-500ms   Thread 1: callback_1() [slow]
T=0-100ms   Thread 2: callback_2() [fast]
T=0-200ms   Thread 3: callback_3() [medium]
T=0ms       Thread 4: Waiting for events

Result: All callbacks run simultaneously!
callback_2 done at 100ms (not blocked by callback_1's 500ms)
```

### Characteristics

| Aspect | Multi-Threaded |
|--------|---|
| **Concurrency** | Parallel (true concurrency) |
| **Thread count** | Configurable (usually 4-8) |
| **Thread safety** | Requires synchronization |
| **Latency** | Lower (callbacks don't block) |
| **Memory** | Higher (thread overhead) |
| **Use case** | Real-time systems, multiple slow callbacks |

### Race Condition Risk

With parallel execution, **shared data requires protection**:

```python
# ❌ UNSAFE: Race condition
class MyNode(Node):
    def __init__(self):
        super().__init__('my_node')
        self.count = 0  # Shared variable

        self.create_subscription(Int32, '/increment', self.increment, 10)
        self.create_subscription(Int32, '/read', self.read_value, 10)

        # MultiThreadedExecutor: Both can run simultaneously

    def increment(self, msg):
        # Thread 1: Read count (say, 5)
        # Thread 2: Read count (also 5!)
        # Thread 1: Write 6, Thread 2: Write 6
        # Race condition: count goes to 6, not 7!
        self.count += 1

    def read_value(self, msg):
        # Thread 2 might read count while Thread 1 is updating it
        print(f"Count: {self.count}")

# ✅ SAFE: Protected with lock
import threading

class MyNodeSafe(Node):
    def __init__(self):
        super().__init__('my_node')
        self.count = 0
        self.lock = threading.Lock()  # Synchronization primitive

        self.create_subscription(Int32, '/increment', self.increment, 10)
        self.create_subscription(Int32, '/read', self.read_value, 10)

    def increment(self, msg):
        with self.lock:  # Only one thread at a time
            self.count += 1

    def read_value(self, msg):
        with self.lock:  # Wait for increment to finish
            print(f"Count: {self.count}")
```

---

## Callback Groups

**Callback groups** control which callbacks can run concurrently.

### ReentrantCallbackGroup (Default)

All callbacks in the group can run in parallel:

```python
from rclpy.callback_groups import ReentrantCallbackGroup

node = Node('my_node')
executor = MultiThreadedExecutor(num_threads=4)

# All callbacks can run simultaneously
group = ReentrantCallbackGroup()

sub1 = node.create_subscription(String, '/topic_1', callback_1, 10,
    callback_group=group)
sub2 = node.create_subscription(String, '/topic_2', callback_2, 10,
    callback_group=group)

# callback_1 and callback_2 may run in parallel
executor.add_node(node)
executor.spin()
```

### MutuallyExclusiveCallbackGroup

Only one callback in the group can run at a time:

```python
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup

node = Node('my_node')
executor = MultiThreadedExecutor(num_threads=4)

# Only ONE callback at a time in this group
group = MutuallyExclusiveCallbackGroup()

sub1 = node.create_subscription(String, '/topic_1', callback_1, 10,
    callback_group=group)
sub2 = node.create_subscription(String, '/topic_2', callback_2, 10,
    callback_group=group)

# callback_1 and callback_2 NEVER run simultaneously
executor.add_node(node)
executor.spin()
```

### Real-World Example

```python
class RobotNode(Node):
    def __init__(self):
        super().__init__('robot')
        executor = MultiThreadedExecutor(num_threads=4)

        # Critical operations: must not run simultaneously
        critical_group = MutuallyExclusiveCallbackGroup()
        self.create_subscription(
            EmergencyStop, '/emergency_stop', self.stop_callback,
            callback_group=critical_group
        )
        self.create_subscription(
            MoveCommand, '/move', self.move_callback,
            callback_group=critical_group
        )

        # Safe to parallelize: independent sensor processing
        sensor_group = ReentrantCallbackGroup()
        self.create_subscription(
            Image, '/camera', self.process_image,
            callback_group=sensor_group
        )
        self.create_subscription(
            LaserScan, '/scan', self.process_lidar,
            callback_group=sensor_group
        )
        # Image and LiDAR processing can happen in parallel

        executor.add_node(self)
        executor.spin()

    def stop_callback(self, msg):
        # Critical: blocks other critical operations
        self.emergency_stop()

    def move_callback(self, msg):
        # Critical: blocks stop and other moves
        self.move()

    def process_image(self, msg):
        # Safe to run in parallel with LiDAR processing
        pass

    def process_lidar(self, msg):
        # Safe to run in parallel with image processing
        pass
```

---

## Executor Selection Guide

### Use Single-Threaded When:

- ✅ Node has simple, independent callbacks
- ✅ No slow blocking operations
- ✅ Don't need callbacks to run simultaneously
- ✅ Simplest thread safety model (no synchronization needed)

```python
executor = SingleThreadedExecutor()
```

### Use Multi-Threaded When:

- ✅ Multiple independent callbacks might run
- ✅ Some callbacks are slow/blocking
- ✅ Real-time responsiveness needed
- ✅ Can properly handle thread safety

```python
executor = MultiThreadedExecutor(num_threads=4)
```

---

## Thread Safety Best Practices

### ✅ DO

- **Use locks for shared state**
  ```python
  with self.lock:
      self.shared_var = value
  ```

- **Keep callbacks short** (spawn threads if needed for long operations)
- **Use callback groups** to serialize critical operations
- **Test with MultiThreadedExecutor** even if you use SingleThreaded

### ❌ DON'T

- **Don't share mutable state** without synchronization
- **Don't assume callback order** with multiple threads
- **Don't access node attributes** without proper locking
- **Don't create new threads** inside callbacks

---

## Key Takeaways

✅ **Single-threaded**: Sequential, simple, slower if callbacks block
✅ **Multi-threaded**: Parallel, responsive, requires thread safety
✅ **Callback groups**: Control parallel execution and mutual exclusion
✅ **Lock mechanisms**: Essential for shared state in multi-threaded systems
✅ **Choose based on needs**: Not all systems need multi-threading

---

## Next Section

→ [Lab 2: Architecture Exercises](../labs/lab2/overview.md)

Apply these concepts with hands-on exercises.

## References

- [ROS 2 Executors Documentation](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Executors.html)
- [ROS 2 Threading Model](https://docs.ros.org/en/humble/Concepts/Intermediate/Threading-Model.html)
- [ROS 2 Callback Groups](https://docs.ros.org/en/humble/How-To-Guides/Using-callback-groups.html)
- [Python Threading Documentation](https://docs.python.org/3/library/threading.html)
