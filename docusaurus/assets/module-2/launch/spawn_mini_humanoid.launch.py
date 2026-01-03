import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():

    pkg_share = get_package_share_directory('docusaurus') # This will need to be adjusted based on actual package structure
    sdf_file = os.path.join(pkg_share, 'assets/module-2/models/mini_humanoid/model.sdf')
    
    return LaunchDescription([
        DeclareLaunchArgument(
            'sdf_file',
            default_value=sdf_file,
            description='Path to the SDF file for the mini humanoid model.'
        ),
        
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=[
                '-entity', 'mini_humanoid',
                '-file', LaunchConfiguration('sdf_file'),
                '-x', '0',
                '-y', '0',
                '-z', '1',
            ],
            output='screen'
        ),
    ])
