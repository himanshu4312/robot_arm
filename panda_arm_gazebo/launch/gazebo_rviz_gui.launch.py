import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg_gazebo = get_package_share_directory('panda_arm_gazebo')
    pkg_desc = get_package_share_directory('franka_description')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')

    load_gripper = LaunchConfiguration('load_gripper')
    rviz = LaunchConfiguration('rviz')
    gui = LaunchConfiguration('gui')

    xacro_file = os.path.join(pkg_gazebo, 'urdf', 'panda_gazebo.urdf.xacro')
    robot_description = ParameterValue(
        Command([FindExecutable(name='xacro'), ' ', xacro_file, ' hand:=', load_gripper]),
        value_type=str)

    rviz_file = os.path.join(pkg_desc, 'rviz', 'visualize_franka.rviz')

    # Lets Gazebo resolve package://franka_description/meshes/...
    resource_path = SetEnvironmentVariable(
        'IGN_GAZEBO_RESOURCE_PATH',
        os.path.dirname(pkg_desc) + ':' + os.environ.get('IGN_GAZEBO_RESOURCE_PATH', ''))

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': '-r empty.sdf'}.items())   # -r = start unpaused

    robot_state_publisher = Node(
        package='robot_state_publisher', executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}])

    spawn = Node(
        package='ros_gz_sim', executable='create', output='screen',
        arguments=['-topic', 'robot_description', '-name', 'panda', '-z', '0.0'])

    clock_bridge = Node(
        package='ros_gz_bridge', executable='parameter_bridge', output='screen',
        arguments=['/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock'])

    # gui:=false -> RViz mirrors the simulated arm (joint states come from Gazebo)
    joint_state_bridge = Node(
        package='ros_gz_bridge', executable='parameter_bridge', output='screen',
        arguments=['/world/empty/model/panda/joint_state@sensor_msgs/msg/JointState[ignition.msgs.Model'],
        remappings=[('/world/empty/model/panda/joint_state', '/joint_states')],
        condition=UnlessCondition(gui))

    # gui:=true -> sliders drive RViz only (Gazebo cannot follow until ros2_control is added)
    joint_state_publisher_gui = Node(
        package='joint_state_publisher_gui', executable='joint_state_publisher_gui',
        parameters=[{'use_sim_time': True}],
        condition=IfCondition(gui))

    rviz_node = Node(
        package='rviz2', executable='rviz2', output='screen',
        arguments=['--display-config', rviz_file],
        parameters=[{'use_sim_time': True}],
        condition=IfCondition(rviz))

    return LaunchDescription([
        DeclareLaunchArgument('load_gripper', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true', description='Start RViz'),
        DeclareLaunchArgument('gui', default_value='false',
                              description='Start joint_state_publisher_gui (drives RViz only)'),
        resource_path,
        gazebo,
        robot_state_publisher,
        spawn,
        clock_bridge,
        joint_state_bridge,
        joint_state_publisher_gui,
        rviz_node,
    ])
