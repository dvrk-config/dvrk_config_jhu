# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Johns Hopkins University

"""Run the jhu-daVinci-Si console with the isaac sim patient cart."""

from dvrk_simulator_base.launch import jhu_launch


def generate_launch_description():
    return jhu_launch("jhu-daVinci-Si", "dvrk_isaac_sim")
