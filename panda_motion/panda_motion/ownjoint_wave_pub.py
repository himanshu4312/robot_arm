import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

HOME = {
    'panda_joint1': 0.0,
    'panda_joint2': -math.pi / 4,      # -45 deg 0.785398
    'panda_joint3': 0.0,
    'panda_joint4': -3 * math.pi / 4,  # -135 deg (joint4 must always stay negative) -2.35619
    'panda_joint5': 0.0,
    'panda_joint6': math.pi / 2,       # 90 deg 1.5708
    'panda_joint7': math.pi / 4,       # 45 deg 0.785398
    #'panda_finger_joint1': 0.02,       # 20 mm open
}

PUBLISH_RATE = 100 #HZ 
ARM_STEPS = math.radians(60)
FINGER_STEPS = 0.04

TT = 4

class panda_joint_publisher(Node):

    def __init__(self):
        super().__init__("panda_joint_publisher")

        self.names = list(HOME.keys())

        #self.home_postion = [HOME[name] for name in self.names]
        self.home_position = []
        for name in self.names:
            self.home_position.append(HOME[name])
        
        self.publisher_ = self.create_publisher(JointState, "/joint_states", 10)

        timer_period = 1.0/PUBLISH_RATE
        self.timer_ = self.create_timer(timer_period, self.publish_pose)

        self.increment = 0.003
        self.offset = 0
        self.direction = 1

    def publish_pose(self):

        now = self.get_clock().now()
        #time_ = (now - self.star_timer).nanoseconds * 1e-9

        msg = JointState()
        msg.header.stamp = now.to_msg()
        msg.name = list(self.names)

        self.offset += self.direction * self.increment

        if self.offset > ARM_STEPS :
            self.direction = -1
            self.offset = ARM_STEPS
        elif self.offset <= 0.0:
            self.offset = 0.0
            self.direction = 1

        positions = [home + self.offset for home in self.home_position]
        msg.position = positions

        self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = panda_joint_publisher()
    try:
        rclpy.spin(node)  # keeps the timer firing until Ctrl+C
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()   








