import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState


# Home pose: a common "ready" pose for the Panda. Every value, and every value
# +5, is inside the joint limits. Arm joints are in radians, the finger in metres.
HOME = {
    'panda_joint1': 0.0,
    'panda_joint2': -math.pi / 4,      # -45 deg 0.785398
    'panda_joint3': 0.0,
    'panda_joint4': -3 * math.pi / 4,  # -135 deg (joint4 must always stay negative) -2.35619
    'panda_joint5': 0.0,
    'panda_joint6': math.pi / 2,       # 90 deg 1.5708
    'panda_joint7': math.pi / 4,       # 45 deg 0.785398
    'panda_finger_joint1': 0.02,       # 20 mm open
}

STEP_ARM_RAD = math.radians(20.0)  # +5 degrees for the 7 rotating joints
STEP_FINGER_M = 0.005             # +5 mm for the finger (it slides, it doesn't rotate)

PUBLISH_RATE_HZ = 2.0  # keep streaming all the time, like a real robot driver does
CYCLE_SECONDS = 4     # 2 s from home to home + 5, then 2 s back to home


class SimpleJointPublisher(Node):

    def __init__(self):
        super().__init__('simple_joint_publisher')

        #The timer starts as this class is called 
        self.start_timer = self.get_clock().now() 

        #Stores the joint_Name
        self.names = list(HOME.keys())

        #Stores the Joint home postion angle als can be written as :: 
        #self.home = [HOME[name] for name in self.names]
        self.home_pos = []
        for name in self.names:
            self.home_pos.append(HOME[name])

        #Stores how far the joint can move i,e STEP_ARM_RAD and STEP_FINGER_M >> 
        #self.steps = [STEP_FINGER_M if 'finger' in name else STEP_ARM_RAD for name in self.names]
        self.steps = []
        for name in self.names:
            if "finger" in name:
                self.steps.append(STEP_FINGER_M)
            else:
                self.steps.append(STEP_ARM_RAD)

        self.going_up = None

        self.publisher_ = self.create_publisher(JointState, "/joint_states",10)

        self.timer = self.create_timer(1.0/PUBLISH_RATE_HZ, self.publish_pose)


    def publish_pose(self):
        now = self.get_clock().now() 
        t = (now - self.start_timer).nanoseconds * 1e-9

        phase = (t % CYCLE_SECONDS)/CYCLE_SECONDS
        going_up = phase < 0.5

        fraction = 2.0*phase if going_up else 2.0 * (1.0 - phase)

        msg = JointState()
        msg.header.stamp = now.to_msg()
        msg.name = list(self.names)

        #msg.position = [home + fraction * step for home, step in zip(self.home, self.steps)]
        positions = []
        for home, step in zip(self.home_pos, self.steps):
            positions.append(home + fraction * step)
        msg.position = positions

        self.publisher_.publish(msg)

        if going_up != self.going_up:
                    self.going_up = going_up
                    if going_up:
                        self.get_logger().info('Going up:     home -> home + 5')
                    else:
                        self.get_logger().info('Coming back:  home + 5 -> home')
        
def main(args=None):
    rclpy.init(args=args)
    node = SimpleJointPublisher()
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
