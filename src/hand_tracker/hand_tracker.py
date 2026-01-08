import cv2
import mediapipe as mp
import numpy as np
from typing import Tuple, List, Optional

class HandTracker:
    def __init__(self):
        # Инициализация MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.mp_draw = mp.solutions.drawing_utils
        
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Optional[List]]:
        """
        Обработка кадра для обнаружения руки и ключевых точек
        
        Args:
            frame: Входной кадр с веб-камеры
            
        Returns:
            Tuple[np.ndarray, Optional[List]]: Обработанный кадр и список ключевых точек
        """
        # Конвертация BGR в RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Обработка кадра для обнаружения руки
        results = self.hands.process(rgb_frame)
        
        # Если рука обнаружена
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Отрисовка ключевых точек
                self.mp_draw.draw_landmarks(
                    frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                
            return frame, results.multi_hand_landmarks[0].landmark
        
        return frame, None
    
    def get_hand_position(self, landmarks: List) -> Tuple[float, float, float]:
        """
        Получение позиции центра руки
        
        Args:
            landmarks: Список ключевых точек руки
            
        Returns:
            Tuple[float, float, float]: Координаты (x, y, z) центра руки
        """
        # Получение координат центра ладони (landmark 0)
        x = landmarks[0].x
        y = landmarks[0].y
        z = landmarks[0].z
        
        return (x, y, z)
    
    def release(self):
        """Освобождение ресурсов"""
        self.hands.close() 