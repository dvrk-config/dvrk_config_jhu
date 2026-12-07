# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Johns Hopkins University

"""Run both JHU da Vinci consoles with one DeckLink stereo capture."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from dvrk_data.stereo_pipeline_selection import output_socket
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    OpaqueFunction,
    TimerAction,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def _launch_setup(context):
    config_dir = LaunchConfiguration("config_dir").perform(context)
    if config_dir:
        dual_dir = Path(config_dir).expanduser().resolve()
    else:
        relative_dir = Path("jhu-daVinci") / "open-xr-da-vinci"
        jhu_share = Path(get_package_share_directory("dvrk_config_jhu"))
        dual_dir = jhu_share.parent / relative_dir
        if not dual_dir.is_dir():
            dual_dir = Path(__file__).resolve().parent.parent / relative_dir

    cart_dir = dual_dir.parent
    source_config = cart_dir / "stereo_source.json"
    console_share = Path(get_package_share_directory("dvrk_console"))
    pipeline_launch = console_share / "launch" / "stereo_video_pipeline.launch.py"
    davinci_video = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(pipeline_launch)),
        launch_arguments={
            "config_dir": str(dual_dir),
            "source_config": str(source_config),
            "processor": "alignment",
        }.items(),
    )
    openxr_alignment = Node(
        package="dvrk_data",
        executable="stereo_alignment",
        name="stereo_alignment_openxr",
        output="screen",
        arguments=[
            "-c", str(dual_dir / "stereo_alignment_openxr.json"),
            "-i", output_socket(source_config, "@dvrk:stereo_source:stereo"),
            "--color-adjustment", str(dual_dir / "stereo_color_adjustment_openxr.json"),
        ],
    )
    openxr_display = Node(
        package="dvrk_console",
        executable="stereo_display",
        name="stereo_display_openxr",
        output="screen",
        arguments=["-c", str(dual_dir / "stereo_display_openxr.json")],
    )
    dvrk_system = Node(
        package="dvrk_robot",
        executable="dvrk_system",
        output="screen",
        cwd=str(dual_dir),
        arguments=["-j", str(dual_dir / "system-OpenXR-daVinci-DualConsole.json")],
        condition=IfCondition(LaunchConfiguration("robot")),
    )

    return [
        davinci_video,
        TimerAction(period=2.0, actions=[openxr_alignment]),
        TimerAction(period=4.0, actions=[openxr_display]),
        dvrk_system,
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            "config_dir", default_value="", description="Override the open-xr-da-vinci config directory"
        ),
        DeclareLaunchArgument(
            "robot", default_value="true", description="Start dvrk_system alongside the stereo video pipeline"
        ),
        OpaqueFunction(function=_launch_setup),
    ])
