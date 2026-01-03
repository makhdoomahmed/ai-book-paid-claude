from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess

def generate_launch_description():
    return LaunchDescription([
        ExecuteProcess(
            cmd=['gazebo', '--verbose', 'docusaurus/assets/module-2/worlds/humanoid_lab.world'],
            output='screen'
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='state_publisher',
            parameters=[{'use_sim_time': True}],
            arguments=['sim/models/mini_humanoid.urdf']
        ),
        # Example sensor bridges/publishers; real plugins configured in world/URDF
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='tf_camera',
            arguments=['0','0','0','0','0','0','base_link','camera_link']
        ),
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='tf_lidar',
            arguments=['0','0','0','0','0','0','base_link','lidar_link']
        ),
    ])