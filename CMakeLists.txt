cmake_minimum_required(VERSION 3.0.2)
project(ur5_hand_control)

find_package(catkin REQUIRED COMPONENTS
  roscpp
  std_msgs
  sensor_msgs
  cv_bridge
)

catkin_package(
  CATKIN_DEPENDS roscpp std_msgs sensor_msgs cv_bridge
)

include_directories(
  ${catkin_INCLUDE_DIRS}
)

# Install Python modules
catkin_install_python(PROGRAMS
  src/hand_tracker/video_processor.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
) 