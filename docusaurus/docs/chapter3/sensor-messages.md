---
id: chapter3-sensor-messages
title: "Sensor Message Types"
sidebar_position: 6
description: "Master standard ROS 2 sensor message types: Image, PointCloud, IMU, LaserScan, and motion messages"
keywords: ["sensor messages", "image", "pointcloud", "IMU", "laser scan", "odometry", "twist", "sensor interfaces"]
---

# Sensor Message Types

ROS 2 defines **standard message types** for common sensors. Understanding these message formats is essential for working with real hardware.

## Message Type Organization

```
sensor_msgs/
├─ Image.msg            # Camera frames (raw and compressed)
├─ PointCloud2.msg      # 3D point clouds (LiDAR, depth cameras)
├─ Imu.msg              # Inertial measurement (accelerometer, gyro)
├─ LaserScan.msg        # 2D laser scanner data
├─ CameraInfo.msg       # Camera calibration parameters
├─ CompressedImage.msg  # JPEG/PNG encoded images
└─ JointState.msg       # Robot joint positions/velocities

geometry_msgs/
├─ Twist.msg            # Velocity commands (linear + angular)
├─ Odometry.msg         # Robot pose and velocity
├─ TwistStamped.msg     # Timestamped velocity
├─ PoseStamped.msg      # Timestamped position/orientation
└─ TransformStamped.msg # Coordinate frame transformations
```

---

## Image Messages

### Raw Image Format

```python
from rclpy.node import Node
from sensor_msgs.msg import Image
import numpy as np

class ImageSubscriber(Node):
    def __init__(self):
        super().__init__('image_subscriber')

        self.create_subscription(Image, '/camera/image_raw', self.image_callback, 10)

    def image_callback(self, msg):
        # Image metadata
        self.get_logger().info(
            f'Image: {msg.width}x{msg.height}, encoding={msg.encoding}, '
            f'step={msg.step} bytes'
        )

        # Image encodings (common)
        encoding_types = {
            'rgb8': 'RGB 8-bit (3 channels)',
            'bgr8': 'BGR 8-bit (3 channels)',
            'mono8': 'Grayscale 8-bit',
            'mono16': 'Grayscale 16-bit',
            'rgba8': 'RGBA 8-bit (4 channels)',
            'bayer_rggb8': 'Bayer pattern (sensor raw)',
        }

        # Convert ROS image to numpy array
        image_array = np.frombuffer(msg.data, dtype=np.uint8)
        image_array = image_array.reshape((msg.height, msg.width, -1))

        # Process
        # (e.g., computer vision, segmentation)
```

**Encoding types**:
```
rgb8      → 3 channels (R, G, B), 8-bit each
bgr8      → Same as rgb8 but OpenCV uses BGR
mono8     → Single channel, 8-bit grayscale
mono16    → Single channel, 16-bit (depth)
bayer_rggb8 → Bayer pattern (sensor raw data)
```

### Compressed Image

```python
from sensor_msgs.msg import CompressedImage

class CompressedImageSubscriber(Node):
    def __init__(self):
        super().__init__('compressed_img_sub')

        # Subscribe to compressed image (smaller bandwidth)
        self.create_subscription(
            CompressedImage,
            '/camera/image/compressed',
            self.compressed_callback,
            10
        )

    def compressed_callback(self, msg):
        import cv2
        from cv_bridge import CvBridge

        # Decompress
        bridge = CvBridge()
        cv_image = bridge.compressed_imgmsg_to_cv2(msg)

        # Now it's a numpy array ready for processing
        self.process_image(cv_image)
```

**Use cases**:
- Network bandwidth limited
- Wireless transmission
- High-frequency cameras (>30 Hz)

---

## PointCloud Messages

### 2D PointCloud (Depth from Camera)

```python
from sensor_msgs.msg import PointCloud2
import sensor_msgs.point_cloud2 as pc2

class PointCloudSubscriber(Node):
    def __init__(self):
        super().__init__('pointcloud_sub')

        self.create_subscription(
            PointCloud2,
            '/camera/depth/points',
            self.pointcloud_callback,
            10
        )

    def pointcloud_callback(self, msg):
        # PointCloud2 metadata
        self.get_logger().info(
            f'PointCloud: {msg.width}x{msg.height}, '
            f'fields: {[f.name for f in msg.fields]}'
        )

        # Extract xyz coordinates
        points = pc2.read_points(msg, field_names=('x', 'y', 'z'))

        # Process points
        for point in points:
            x, y, z = point
            # Use point coordinates
            pass
```

### 3D PointCloud from LiDAR

```python
class LiDARPointCloud(Node):
    def __init__(self):
        super().__init__('lidar_pc')

        self.create_subscription(
            PointCloud2,
            '/lidar/points',
            self.lidar_callback,
            10
        )

    def lidar_callback(self, msg):
        # LiDAR provides x, y, z, intensity, ring (which laser)
        import numpy as np
        points_list = pc2.read_points(
            msg,
            field_names=('x', 'y', 'z', 'intensity'),
            skip_nans=True
        )

        # Convert to numpy for processing
        points = np.array(list(points_list))

        # Filter by height (remove ground)
        filtered = points[points[:, 2] > 0.1]

        # Detect obstacles, etc.
```

---

## IMU Messages

Inertial Measurement Unit data:

```python
from sensor_msgs.msg import Imu
import math

class IMUSubscriber(Node):
    def __init__(self):
        super().__init__('imu_subscriber')

        self.create_subscription(Imu, '/imu/data', self.imu_callback, 10)

    def imu_callback(self, msg):
        # Accelerometer (linear_acceleration)
        ax = msg.linear_acceleration.x
        ay = msg.linear_acceleration.y
        az = msg.linear_acceleration.z

        accel_magnitude = math.sqrt(ax**2 + ay**2 + az**2)

        # Gyroscope (angular velocity)
        gx = msg.angular_velocity.x
        gy = msg.angular_velocity.y
        gz = msg.angular_velocity.z

        # Orientation (if available, often zero initially)
        orientation = msg.orientation  # Quaternion: x, y, z, w

        # Covariance matrices (uncertainty)
        accel_cov = msg.linear_acceleration_covariance  # 3x3 flattened
        gyro_cov = msg.angular_velocity_covariance

        # Use for orientation estimation, motion detection
        if accel_magnitude > 11:  # ~1.1g deviation from gravity
            self.get_logger().warn(f'Fast motion detected: {accel_magnitude:.1f} m/s²')
```

**Typical IMU fields**:
```
linear_acceleration: [x, y, z] m/s² (9.81 m/s² gravity on flat)
angular_velocity: [x, y, z] rad/s (roll, pitch, yaw rates)
orientation: Quaternion [x, y, z, w] (if computed by IMU)
covariance: 3x3 uncertainty matrix (flattened to 9 elements)
```

---

## LaserScan Messages

2D laser scanner (sick-lidar, RPlidar, etc.):

```python
from sensor_msgs.msg import LaserScan

class LaserScanSubscriber(Node):
    def __init__(self):
        super().__init__('laser_sub')

        self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)

    def scan_callback(self, msg):
        # Scan parameters
        self.get_logger().info(
            f'Scan: angle_min={msg.angle_min:.2f} rad, '
            f'angle_max={msg.angle_max:.2f} rad, '
            f'angle_increment={msg.angle_increment:.4f} rad, '
            f'ranges: {len(msg.ranges)} points, '
            f'range_min={msg.range_min:.2f} m, '
            f'range_max={msg.range_max:.2f} m'
        )

        # Process scan
        import math

        for i, r in enumerate(msg.ranges):
            if msg.range_min <= r <= msg.range_max:  # Valid reading
                # Calculate angle
                angle = msg.angle_min + i * msg.angle_increment

                # Convert to cartesian
                x = r * math.cos(angle)
                y = r * math.sin(angle)

                # Use for obstacle detection, mapping
                if r < 0.5:  # Object within 50cm
                    self.get_logger().warn(f'Obstacle at angle {math.degrees(angle):.1f}°')
```

**Common issues**:
- `inf` in ranges array → Invalid reading (no return)
- `nan` in ranges → Sensor error
- Jump between consecutive angles → Discontinuity in scan

---

## Motion Messages

### Twist (Velocity Command)

```python
from geometry_msgs.msg import Twist

class VelocityController(Node):
    def __init__(self):
        super().__init__('velocity_controller')

        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)

    def move_forward(self, linear_speed: float):
        msg = Twist()

        # Linear motion (m/s)
        msg.linear.x = linear_speed  # Forward/backward
        msg.linear.y = 0              # Strafe (for holonomic robots)
        msg.linear.z = 0              # Vertical (for flying robots)

        # Angular motion (rad/s)
        msg.angular.x = 0             # Roll
        msg.angular.y = 0             # Pitch
        msg.angular.z = 0             # Yaw (rotation)

        self.pub.publish(msg)

    def rotate(self, angular_speed: float):
        msg = Twist()
        msg.linear.x = 0
        msg.angular.z = angular_speed
        self.pub.publish(msg)

    def arc_motion(self, linear_speed: float, angular_speed: float):
        """Move in an arc (forward + rotate)"""
        msg = Twist()
        msg.linear.x = linear_speed
        msg.angular.z = angular_speed
        self.pub.publish(msg)
```

### Odometry (Robot Pose)

```python
from geometry_msgs.msg import Odometry
from nav_msgs.msg import Odometry as NavOdometry

class OdometrySubscriber(Node):
    def __init__(self):
        super().__init__('odom_subscriber')

        self.create_subscription(Odometry, '/odom', self.odom_callback, 10)

    def odom_callback(self, msg):
        # Robot position
        pose = msg.pose.pose
        x = pose.position.x
        y = pose.position.y
        z = pose.position.z

        # Robot orientation (quaternion)
        quat = pose.orientation
        # Convert to Euler angles (roll, pitch, yaw) if needed

        # Robot velocity
        twist = msg.twist.twist
        vx = twist.linear.x   # Forward velocity
        vy = twist.linear.y   # Lateral velocity
        vz = twist.linear.z   # Vertical velocity

        wz = twist.angular.z  # Rotation velocity

        # Covariance (uncertainty)
        pose_cov = msg.pose.covariance      # 6x6 position/orientation uncertainty
        twist_cov = msg.twist.covariance    # 6x6 velocity uncertainty

        self.get_logger().info(
            f'Position: ({x:.2f}, {y:.2f}), '
            f'Velocity: vx={vx:.2f}, wz={wz:.2f} rad/s'
        )
```

---

## Common Message Conversions

### Image to NumPy

```python
from sensor_msgs.msg import Image
import numpy as np

def image_to_numpy(msg: Image) -> np.ndarray:
    """Convert ROS Image to numpy array"""
    data = np.frombuffer(msg.data, dtype=np.uint8)
    return data.reshape((msg.height, msg.width, -1))

def numpy_to_image(arr: np.ndarray, encoding='rgb8') -> Image:
    """Convert numpy array to ROS Image"""
    msg = Image()
    msg.height = arr.shape[0]
    msg.width = arr.shape[1]
    msg.encoding = encoding
    msg.is_bigendian = False
    msg.step = arr.shape[1] * arr.shape[2]  # Bytes per row
    msg.data = arr.tobytes()
    return msg
```

### Quaternion to Euler

```python
from geometry_msgs.msg import Quaternion
import math

def quaternion_to_euler(quat: Quaternion):
    """Convert quaternion to roll, pitch, yaw"""
    x, y, z, w = quat.x, quat.y, quat.z, quat.w

    # Roll (x-axis rotation)
    sinr_cosp = 2 * (w * x + y * z)
    cosr_cosp = 1 - 2 * (x * x + y * y)
    roll = math.atan2(sinr_cosp, cosr_cosp)

    # Pitch (y-axis rotation)
    sinp = 2 * (w * y - z * x)
    pitch = math.asin(sinp)

    # Yaw (z-axis rotation)
    siny_cosp = 2 * (w * z + x * y)
    cosy_cosp = 1 - 2 * (y * y + z * z)
    yaw = math.atan2(siny_cosp, cosy_cosp)

    return roll, pitch, yaw  # In radians
```

---

## Stamped Messages

Messages with timestamps and frame references:

```python
from geometry_msgs.msg import TwistStamped, PoseStamped
from std_msgs.msg import Header

class StampedMessageExample(Node):
    def __init__(self):
        super().__init__('stamped_example')

        self.create_subscription(
            TwistStamped,
            '/motion',
            self.stamped_callback,
            10
        )

    def stamped_callback(self, msg):
        # Header contains timestamp and frame
        header = msg.header
        frame_id = header.frame_id  # Coordinate frame (e.g., 'base_link')
        timestamp = header.stamp    # Message timestamp
        seq = header.seq            # Sequence number

        # Data
        twist = msg.twist
        # Process with frame context
```

**Common stamped types**:
```
TwistStamped    → Velocity with timestamp
PoseStamped     → Position with timestamp
TransformStamped → Coordinate transformation
```

---

## Best Practices

### ✅ DO

- **Check message fields exist** before accessing
- **Validate sensor data** (check for inf/nan)
- **Use stamped messages** for time-critical data
- **Handle coordinate frames** (understand frame_id)

```python
class RobustSensorHandler(Node):
    def sensor_callback(self, msg):
        # Validate header
        if not hasattr(msg, 'header'):
            return

        # Check timestamp
        if msg.header.stamp.sec == 0:
            self.get_logger().warn('Timestamp missing')

        # Validate data
        if math.isnan(msg.data) or math.isinf(msg.data):
            self.get_logger().debug('Invalid sensor reading')
            return

        # Safe to use
        self.process(msg)
```

### ❌ DON'T

- **Don't assume fields exist** (different sensor versions)
- **Don't ignore inf/nan values** (causes crashes)
- **Don't mix coordinate frames** without transformation
- **Don't hardcode frame names** (use parameters)

---

## Key Takeaways

✅ **Standard messages** ensure compatibility across packages
✅ **Image encoding** affects processing (rgb8 vs mono8)
✅ **PointCloud2** is generic (can hold any point data)
✅ **IMU covariance** indicates measurement uncertainty
✅ **Always validate** sensor data before using
✅ **Use stamped messages** for time synchronization

---

## Next Steps

You've completed Chapter 3 advanced pub/sub patterns. Ready for Chapter 4?

**→ [Chapter 4: Services & Actions](../chapter4/intro.md)**

Learn synchronous request-response patterns and long-running operations.

## References

- [ROS 2 Sensor Messages](https://docs.ros.org/en/humble/API-Reference/msg_class/sensor_msgs.html)
- [Geometry Messages](https://docs.ros.org/en/humble/API-Reference/msg_class/geometry_msgs.html)
- [Message Definitions](https://github.com/ros2/common_interfaces)
