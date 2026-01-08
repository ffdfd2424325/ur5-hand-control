import unittest
import cv2
import numpy as np
from src.hand_tracker.hand_tracker import HandTracker

class TestHandTracker(unittest.TestCase):
    def setUp(self):
        self.hand_tracker = HandTracker()
        
    def test_process_frame(self):
        # Создание тестового изображения
        test_image = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Обработка изображения
        processed_frame, landmarks = self.hand_tracker.process_frame(test_image)
        
        # Проверка результатов
        self.assertIsNotNone(processed_frame)
        self.assertEqual(processed_frame.shape, test_image.shape)
        
    def test_get_hand_position(self):
        # Создание тестовых ключевых точек
        test_landmarks = [type('Landmark', (), {'x': 0.5, 'y': 0.5, 'z': 0.5})]
        
        # Получение позиции руки
        position = self.hand_tracker.get_hand_position(test_landmarks)
        
        # Проверка результатов
        self.assertEqual(len(position), 3)
        self.assertTrue(all(0 <= coord <= 1 for coord in position))
        
    def tearDown(self):
        self.hand_tracker.release()

if __name__ == '__main__':
    unittest.main() 