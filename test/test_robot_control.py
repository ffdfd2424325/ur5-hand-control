import unittest
import numpy as np
from src.robot_control.ur5_controller import UR5Controller

class TestUR5Controller(unittest.TestCase):
    def setUp(self):
        self.controller = UR5Controller()
        
    def test_map_hand_to_robot_space(self):
        # Тестовые координаты руки
        hand_position = (0.5, 0.5, 0.5)
        
        # Отображение в рабочее пространство робота
        robot_position = self.controller.map_hand_to_robot_space(hand_position)
        
        # Проверка результатов
        self.assertEqual(len(robot_position), 3)
        self.assertTrue(self.controller.workspace_limits['x'][0] <= robot_position[0] <= self.controller.workspace_limits['x'][1])
        self.assertTrue(self.controller.workspace_limits['y'][0] <= robot_position[1] <= self.controller.workspace_limits['y'][1])
        self.assertTrue(self.controller.workspace_limits['z'][0] <= robot_position[2] <= self.controller.workspace_limits['z'][1])
        
    def test_calculate_joint_angles(self):
        # Тестовая позиция
        position = (0.1, 0.1, 0.1)
        
        # Расчет углов суставов
        joint_angles = self.controller.calculate_joint_angles(position)
        
        # Проверка результатов
        self.assertEqual(len(joint_angles), 6)
        self.assertTrue(all(isinstance(angle, float) for angle in joint_angles))

if __name__ == '__main__':
    unittest.main() 