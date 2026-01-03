import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from std_msgs.msg import Header
from sensor_msgs.msg import LaserScan, Image, Imu
import time
import json

class TopicValidator(Node):
    def __init__(self):
        super().__init__('topic_validator')
        self.scan_count = 0
        self.depth_count = 0
        self.imu_count = 0
        self.start_time = time.time()

        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )

        self.scan_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            qos_profile
        )
        self.depth_sub = self.create_subscription(
            Image,
            '/camera/depth/image_raw',
            self.depth_callback,
            qos_profile
        )
        self.imu_sub = self.create_subscription(
            Imu,
            '/imu',
            self.imu_callback,
            qos_profile
        )
        self.get_logger().info('Topic Validator Node Started')

    def scan_callback(self, msg):
        self.scan_count += 1

    def depth_callback(self, msg):
        self.depth_count += 1

    def imu_callback(self, msg):
        self.imu_count += 1

    def get_rates(self):
        elapsed_time = time.time() - self.start_time
        if elapsed_time == 0:
            return {'/scan': 0, '/camera/depth/image_raw': 0, '/imu': 0}
        return {
            '/scan': self.scan_count / elapsed_time,
            '/camera/depth/image_raw': self.depth_count / elapsed_time,
            '/imu': self.imu_count / elapsed_time
        }

def main(args=None):
    rclpy.init(args=args)
    node = TopicValidator()

    target_rates = {
        '/scan': 10.0,
        '/camera/depth/image_raw': 15.0,
        '/imu': 100.0,
    }
    tolerance = 0.1 # 10% tolerance
    duration = 5 # seconds to collect data

    print(f"Collecting topic rates for {duration} seconds...")
    start_collection_time = time.time()
    while rclpy.ok() and (time.time() - start_collection_time < duration):
        rclpy.spin_once(node, timeout_sec=0.1)

    current_rates = node.get_rates()
    results = {}
    overall_pass = True

    for topic, current_rate in current_rates.items():
        target_rate = target_rates.get(topic)
        if target_rate is None:
            results[topic] = {"status": "FAIL", "reason": "Target rate not defined", "current_rate": current_rate}
            overall_pass = False
            continue

        lower_bound = target_rate * (1 - tolerance)
        upper_bound = target_rate * (1 + tolerance)

        if lower_bound <= current_rate <= upper_bound:
            results[topic] = {"status": "PASS", "current_rate": current_rate, "target_rate": target_rate, "tolerance": tolerance}
        else:
            results[topic] = {"status": "FAIL", "current_rate": current_rate, "target_rate": target_rate, "tolerance": tolerance}
            overall_pass = False

    node.destroy_node()
    rclpy.shutdown()

    summary = {"overall_status": "PASS" if overall_pass else "FAIL", "topic_results": results}
    print("\n--- Topic Validation Summary ---")
    print(json.dumps(summary, indent=2))

    if not overall_pass:
        raise Exception("Topic rate validation failed for one or more topics.")

if __name__ == '__main__':
    main()
