"""Run two Haply masters with the real JHU da Vinci Si patient cart."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def _launch_setup(context):
    share = Path(get_package_share_directory("dvrk_config_jhu"))
    profile = share.parent / "jhu-daVinci-Si" / "haply"
    if not profile.is_dir():
        profile = Path(__file__).resolve().parent.parent / "jhu-daVinci-Si" / "haply"

    head_sensor = LaunchConfiguration("head_sensor").perform(context)
    systems = {
        "isi": "system-Haply-daVinciSi-ISI.json",
        "goovis": "system-Haply-daVinciSi.json",
    }
    if head_sensor not in systems:
        raise ValueError("head_sensor must be 'isi' or 'goovis'")
    system_config = profile / systems[head_sensor]
    if not system_config.is_file():
        raise FileNotFoundError(system_config)

    video_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(
            Path(get_package_share_directory("dvrk_console"))
            / "launch" / "stereo_video_pipeline.launch.py"
        )),
        launch_arguments={"config_dir": str(profile)}.items(),
        condition=IfCondition(LaunchConfiguration("video")),
    )
    system = Node(
        package="dvrk_robot", executable="dvrk_system", output="screen",
        cwd=str(profile), arguments=["--json-config", str(system_config)],
    )
    panel = Node(
        package="dvrk_console", executable="control_panel", output="screen",
        arguments=["-C", "console", "-s", "@dvrk:stereo_display:haply-overlay"],
        condition=IfCondition(LaunchConfiguration("control_panel")),
    )
    return [video_launch, system, panel]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            "head_sensor", default_value="goovis", choices=["isi", "goovis"],
            description="Original ISI head sensor or the JHU Goovis USB head sensor",
        ),
        DeclareLaunchArgument(
            "video", default_value="true", description="Start SDI capture, alignment, and overlay",
        ),
        DeclareLaunchArgument(
            "control_panel", default_value="true", description="Start the operator control panel",
        ),
        OpaqueFunction(function=_launch_setup),
    ])
