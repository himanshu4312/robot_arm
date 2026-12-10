import math
 
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
 
 
class SimpleJointSubscriber(Node):
 
    def __init__(self):
        super().__init__('simple_joint_subscriber')
 
        # SUBSCRIPTION: "every time a JointState arrives on /joint_states,
        # call on_joint_state(msg)". 10 = queue depth, same as the publisher.
        self.subscription = self.create_subscription(
            JointState, 'joint_states', self.on_joint_state, 10)
 
        self.count = 0           # how many messages have arrived
        self.first_stamp = None  # stamp of the first message, to show elapsed time
 
        self.get_logger().info('Listening on /joint_states ...')
 
    def on_joint_state(self, msg):
        """Runs once for EVERY message received (about 50 times a second)."""
        self.count += 1
 
        stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        if self.first_stamp is None:
            self.first_stamp = stamp
 
        # Show each joint in a readable unit: degrees for rotating joints, mm for the finger.
        parts = []
        for name, position in zip(msg.name, msg.position):
            short = name.replace('panda_', '')
            if 'finger' in name:
                parts.append(f'{short}={position * 1000.0:.1f} mm')
            else:
                parts.append(f'{short}={math.degrees(position):.1f} deg')
 
        # 50 lines a second would be unreadable, so print at most one per second.
        # The callback still runs for every message; only the printing is limited.
        self.get_logger().info(
            f'msg #{self.count} ({stamp - self.first_stamp:.2f} s) | ' + ', '.join(parts),
            throttle_duration_sec=1.0)
 
 
def main(args=None):
    rclpy.init(args=args)
    node = SimpleJointSubscriber()
    try:
        rclpy.spin(node)  # waits for messages and calls on_joint_state for each one
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
 
 
if __name__ == '__main__':
    main()
 