# Листинг кода системы управления UR5

## 1. pose_tracker.py

```python
import cv2
import numpy as np
import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

class PoseTracker:
    def __init__(self):
        self.bridge = CvBridge()
        self.net = cv2.dnn.readNetFromCaffe(
            'models/pose_deploy_linevec.prototxt',
            'models/pose_iter_440000.caffemodel'
        )
        self.points = []
        self.confidence_threshold = 0.1
        self.pose_pairs = [
            [1,2], [1,5], [2,3], [3,4], [5,6], [6,7],
            [1,8], [8,9], [9,10], [1,11], [11,12], [12,13],
            [1,0], [0,14], [14,16], [0,15], [15,17]
        ]
        
    def process_frame(self, frame):
        frameWidth = frame.shape[1]
        frameHeight = frame.shape[0]
        
        # Prepare input blob and perform inference
        blob = cv2.dnn.blobFromImage(frame, 1.0/255, (368, 368), (0, 0, 0), swapRB=False, crop=False)
        self.net.setInput(blob)
        output = self.net.forward()
        
        # Extract keypoints
        points = []
        for i in range(18):  # COCO model has 18 keypoints
            probMap = output[0, i, :, :]
            probMap = cv2.resize(probMap, (frameWidth, frameHeight))
            
            # Find global maxima of the probMap
            minVal, prob, minLoc, point = cv2.minMaxLoc(probMap)
            
            if prob > self.confidence_threshold:
                points.append((int(point[0]), int(point[1])))
            else:
                points.append(None)
                
        return points
    
    def calculate_accuracy(self, current_pose, target_pose):
        if not current_pose or not target_pose:
            return 0.0
            
        valid_points = 0
        total_error = 0
        
        for curr, target in zip(current_pose, target_pose):
            if curr is not None and target is not None:
                valid_points += 1
                error = np.sqrt((curr[0] - target[0])**2 + (curr[1] - target[1])**2)
                total_error += error
                
        if valid_points == 0:
            return 0.0
            
        avg_error = total_error / valid_points
        accuracy = max(0, 100 - (avg_error / 100))  # Normalize error to percentage
        
        return accuracy
```

## 2. ur5_controller.py

```python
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
        """Convert pose keypoints to joint angles using inverse kinematics"""
        # This is a simplified version - you'll need to implement proper IK
        # based on your specific requirements and robot configuration
        joint_angles = {
            'shoulder_pan_joint': 0.0,
            'shoulder_lift_joint': -pi/2,
            'elbow_joint': 0.0,
            'wrist_1_joint': -pi/2,
            'wrist_2_joint': 0.0,
            'wrist_3_joint': 0.0
        }
        
        # Calculate joint angles based on pose keypoints
        # This is where you'll implement your IK solution
        
        return joint_angles
        
    def cleanup(self):
        moveit_commander.roscpp_shutdown()
```

## 3. main.py

```python
#!/usr/bin/env python3
import rospy
import cv2
import numpy as np
import time
from hand_tracker.pose_tracker import PoseTracker
from robot_control.ur5_controller import UR5Controller

class HandControlSystem:
    def __init__(self):
        rospy.init_node('hand_control_system')
        
        # Initialize components
        self.pose_tracker = PoseTracker()
        self.robot_controller = UR5Controller()
        
        # Performance metrics
        self.target_accuracy = 80.0  # Minimum required accuracy
        self.max_delay = 5.0  # Maximum allowed delay in seconds
        
        # State variables
        self.target_pose = None
        self.is_recording = False
        self.is_replaying = False
        
    def start_recording(self):
        """Start recording the target pose"""
        self.is_recording = True
        self.target_pose = None
        print("Recording started. Press 'q' to stop recording.")
        
    def stop_recording(self):
        """Stop recording and save the target pose"""
        self.is_recording = False
        print("Recording stopped.")
        
    def start_replay(self):
        """Start replaying the recorded pose"""
        if self.target_pose is None:
            print("No pose recorded. Please record a pose first.")
            return
            
        self.is_replaying = True
        print("Replay started. Press 'q' to stop replay.")
        
    def stop_replay(self):
        """Stop replaying the pose"""
        self.is_replaying = False
        print("Replay stopped.")
        
    def run(self):
        cap = cv2.VideoCapture(0)
        
        while not rospy.is_shutdown():
            ret, frame = cap.read()
            if not ret:
                break
                
            # Process frame with OpenPose
            current_pose = self.pose_tracker.process_frame(frame)
            
            if self.is_recording:
                self.target_pose = current_pose
                
            elif self.is_replaying and self.target_pose is not None:
                # Calculate accuracy
                accuracy = self.pose_tracker.calculate_accuracy(current_pose, self.target_pose)
                
                # Check if accuracy meets requirements
                if accuracy >= self.target_accuracy:
                    # Measure execution time
                    start_time = time.time()
                    
                    # Move robot
                    success = self.robot_controller.move_to_pose(current_pose)
                    
                    execution_time = time.time() - start_time
                    
                    if success and execution_time <= self.max_delay:
                        print(f"Pose executed successfully. Accuracy: {accuracy:.1f}%, Time: {execution_time:.1f}s")
                    else:
                        print(f"Failed to execute pose or exceeded time limit. Time: {execution_time:.1f}s")
                        
            # Display frame
            cv2.imshow('Hand Control System', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
                
        cap.release()
        cv2.destroyAllWindows()
        self.robot_controller.cleanup()

if __name__ == '__main__':
    try:
        system = HandControlSystem()
        system.run()
    except rospy.ROSInterruptException:
        pass
```

## 4. requirements.txt

```
opencv-python>=4.5.0
numpy>=1.19.0
rospkg>=1.4.0
catkin_pkg>=0.4.0
pytest>=6.0.0
matplotlib>=3.3.0
scipy>=1.5.0
moveit-python>=0.4.0
rospy>=1.15.0
tf>=1.13.0
sensor_msgs>=1.13.0
geometry_msgs>=1.13.0
``` 