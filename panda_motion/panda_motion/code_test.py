import math


STEP_ARM_RAD = math.radians(20.0)  # +5 degrees for the 7 rotating joints
STEP_FINGER_M = 0.005  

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

names = list(HOME.keys())

home_position = []
for name in names:
    home_position.append(HOME[name])

steps = []
for name in names:
    if "finger" in name:
        steps.append(STEP_FINGER_M)
    else:
        steps.append(STEP_ARM_RAD)

positions = []
for home in home_position:
    positions.append(home + STEP_ARM_RAD)

print(home_position)
print(steps)
print(positions)