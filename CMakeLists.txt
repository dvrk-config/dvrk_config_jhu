# SPDX-License-Identifier: MIT
# Copyright (c) 2023-2026 Johns Hopkins University

cmake_minimum_required (VERSION 3.16)
project (dvrk_config_jhu VERSION 2.5.0)

find_package (ament_cmake QUIET)
if (ament_cmake_FOUND)
  ament_package ()
endif ()

install (
  DIRECTORY jhu-dVRK jhu-daVinci jhu-dVRK-Si jhu-daVinci-Si
  DESTINATION share
  PATTERN "launch" EXCLUDE
  PATTERN "*.launch.py" EXCLUDE
  PATTERN "*.pyc" EXCLUDE
  )

install (
  DIRECTORY launch/
  DESTINATION share/${PROJECT_NAME}/launch
  )

install(FILES LICENSE DESTINATION share/${PROJECT_NAME})
