import os 
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import(DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    pkg_gazebo = get_package_share_directory('panda_arm_gazebo')
    pkg_desc = get_package_share_directory('franka_description')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')

    load_gripper = LaunchConfiguration('load_gripper')
    xacro_file = os.path.join(pkg_gazebo, 'urdf', 'panda_gazebo.urdf.xacro')
    robot_description = ParameterValue(
        Command([FindExecutable(name='xacro'), ' ', xacro_file, ' hand:=', load_gripper]),
        value_type=str)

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

    return LaunchDescription([
        DeclareLaunchArgument('load_gripper', default_value='true'),
        resource_path,
        gazebo,
        robot_state_publisher,
        spawn,
        clock_bridge,
    ])