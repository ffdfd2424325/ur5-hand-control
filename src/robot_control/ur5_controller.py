import rospy
import moveit_commander
import geometry_msgs.msg
import time
from math import pi
import sys

class UR5Controller:
    def __init__(self):
        moveit_commander.roscpp_initialize(sys.argv)
        self.robot = moveit_commander.RobotCommander()
        self.scene = moveit_commander.PlanningSceneInterface()
        self.group = moveit_commander.MoveGroupCommander("manipulator")
        
        # Set planning parameters for faster execution
        self.group.set_planning_time(0.5)  # Reduce planning time
        self.group.set_max_velocity_scaling_factor(0.5)  # Reduce speed for better accuracy
        self.group.set_max_acceleration_scaling_factor(0.5)
        
    def move_to_pose(self, pose_data):
        """Convert pose keypoints to robot joint angles and move"""
        try:
            # Convert pose keypoints to joint angles using inverse kinematics
            joint_angles = self._calculate_joint_angles(pose_data)
            
            # Set joint values
            self.group.set_joint_value_target(joint_angles)
            
            # Plan and execute
            plan = self.group.plan()
            if plan[0]:
                self.group.execute(plan[1], wait=True)
                return True
            return False
            
        except Exception as e:
            rospy.logerr(f"Error in move_to_pose: {str(e)}")
            return False
            
    def _calculate_joint_angles(self, pose_data):
        """Convert pose keypoints to joint angles using inverse kinematics via MoveIt!"""
        # Ожидается, что pose_data — это словарь с ключами 'position' и 'orientation',
        # где 'position' — dict с x, y, z, а 'orientation' — dict с x, y, z, w
        pose = geometry_msgs.msg.Pose()
        pose.position.x = pose_data['position']['x']
        pose.position.y = pose_data['position']['y']
        pose.position.z = pose_data['position']['z']
        pose.orientation.x = pose_data['orientation']['x']
        pose.orientation.y = pose_data['orientation']['y']
        pose.orientation.z = pose_data['orientation']['z']
        pose.orientation.w = pose_data['orientation']['w']

        # Используем MoveIt! для IK
        self.group.set_pose_target(pose)
        plan = self.group.plan()
        if plan[0]:
            # Получаем точки траектории (joint values)
            joint_trajectory = plan[1].joint_trajectory
            if joint_trajectory.points:
                # Берём первую точку как IK-решение
                joint_values = joint_trajectory.points[0].positions
                joint_names = joint_trajectory.joint_names
                return dict(zip(joint_names, joint_values))
            else:
                raise ValueError("IK solution not found: trajectory is empty")
        else:
            raise ValueError("IK solution not found: planning failed")
        
    def cleanup(self):
        moveit_commander.roscpp_shutdown() 