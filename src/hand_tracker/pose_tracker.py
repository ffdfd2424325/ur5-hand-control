import cv2
import numpy as np
import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from typing import List, Tuple, Optional

class PoseTracker:
    def __init__(self):
        self.bridge = CvBridge()  # Мост для конвертации между ROS и OpenCV
        # Загрузка модели OpenPose
        self.net = cv2.dnn.readNetFromCaffe(
            'models/pose_deploy_linevec.prototxt',
            'models/pose_iter_440000.caffemodel'
        )
        self.points = []  # Список точек позы
        self.confidence_threshold = 0.1  # Порог уверенности для определения точек
        # Пары точек для соединения линиями (схема скелета)
        self.pose_pairs = [
            [1,2], [1,5], [2,3], [3,4], [5,6], [6,7],  # Руки
            [1,8], [8,9], [9,10], [1,11], [11,12], [12,13],  # Ноги
            [1,0], [0,14], [14,16], [0,15], [15,17]  # Позвоночник и голова
        ]
        
    def process_frame(self, frame: np.ndarray, depth_frame: Optional[np.ndarray] = None) -> List[Tuple[float, float, float]]:
        """
        Обработка кадра для определения позы с 3D координатами
        
        Args:
            frame: Входной кадр в формате BGR
            depth_frame: Карта глубины (опционально)
            
        Returns:
            List[Tuple[float, float, float]]: Список точек с координатами (x, y, z)
        """
        frameWidth = frame.shape[1]  # Ширина кадра
        frameHeight = frame.shape[0]  # Высота кадра
        
        # Подготовка входного блоба для нейронной сети
        blob = cv2.dnn.blobFromImage(frame, 1.0/255, (368, 368), (0, 0, 0), swapRB=False, crop=False)
        self.net.setInput(blob)
        output = self.net.forward()  # Получение предсказаний от сети
        
        # Извлечение ключевых точек
        points_3d = []
        for i in range(18):  # COCO модель имеет 18 ключевых точек
            # Получение карты вероятностей для текущей точки
            probMap = output[0, i, :, :]
            probMap = cv2.resize(probMap, (frameWidth, frameHeight))
            
            # Поиск точки с максимальной вероятностью
            minVal, prob, minLoc, point = cv2.minMaxLoc(probMap)
            
            if prob > self.confidence_threshold:
                x, y = int(point[0]), int(point[1])
                # Получение Z-координаты из карты глубины
                z = 0.0
                if depth_frame is not None:
                    # Усреднение значений глубины в окрестности точки для стабильности
                    window_size = 5  # Размер окна для усреднения
                    x_start = max(0, x - window_size//2)
                    x_end = min(depth_frame.shape[1], x + window_size//2 + 1)
                    y_start = max(0, y - window_size//2)
                    y_end = min(depth_frame.shape[0], y + window_size//2 + 1)
                    
                    # Вычисление среднего значения глубины в окне
                    depth_window = depth_frame[y_start:y_end, x_start:x_end]
                    if depth_window.size > 0:
                        z = np.mean(depth_window[depth_window > 0]) if np.any(depth_window > 0) else 0.0
                
                points_3d.append((x, y, z))
            else:
                points_3d.append(None)  # Точка не обнаружена
                
        return points_3d
    
    def calculate_accuracy(self, current_pose: List[Tuple[float, float, float]], 
                         target_pose: List[Tuple[float, float, float]]) -> float:
        """
        Расчет точности между текущей и целевой позой в 3D пространстве
        
        Args:
            current_pose: Текущая поза (список точек с координатами)
            target_pose: Целевая поза (список точек с координатами)
            
        Returns:
            float: Точность в процентах (0-100)
        """
        if not current_pose or not target_pose:
            return 0.0
            
        valid_points = 0  # Количество валидных точек для сравнения
        total_error = 0  # Суммарная ошибка
        
        # Сравнение каждой пары точек
        for curr, target in zip(current_pose, target_pose):
            if curr is not None and target is not None:
                valid_points += 1
                # Расчет евклидова расстояния в 3D пространстве
                error = np.sqrt(
                    (curr[0] - target[0])**2 + 
                    (curr[1] - target[1])**2 + 
                    (curr[2] - target[2])**2
                )
                total_error += error
                
        if valid_points == 0:
            return 0.0
            
        # Расчет средней ошибки и преобразование в точность
        avg_error = total_error / valid_points
        accuracy = max(0, 100 - (avg_error / 100))  # Нормализация ошибки в проценты
        
        return accuracy
        
    def draw_pose(self, frame: np.ndarray, points: List[Tuple[float, float, float]], 
                 show_coordinates: bool = True) -> np.ndarray:
        """
        Отрисовка позы на кадре с координатами
        
        Args:
            frame: Кадр для отрисовки
            points: Список точек с координатами (x, y, z)
            show_coordinates: Флаг отображения координат точек
            
        Returns:
            np.ndarray: Кадр с отрисованной позой
        """
        frame_copy = frame.copy()  # Создание копии кадра для отрисовки
        
        # Отрисовка линий между точками (скелет)
        for pair in self.pose_pairs:
            if points[pair[0]] is not None and points[pair[1]] is not None:
                pt1 = (int(points[pair[0]][0]), int(points[pair[0]][1]))
                pt2 = (int(points[pair[1]][0]), int(points[pair[1]][1]))
                cv2.line(frame_copy, pt1, pt2, (0, 255, 0), 2)  # Зеленая линия
        
        # Отрисовка точек и их координат
        for i, point in enumerate(points):
            if point is not None:
                x, y, z = point
                # Отрисовка точки
                cv2.circle(frame_copy, (int(x), int(y)), 4, (0, 0, 255), -1)  # Красная точка
                
                # Отрисовка координат
                if show_coordinates:
                    coord_text = f"({int(x)}, {int(y)}, {int(z)})"
                    cv2.putText(frame_copy, coord_text, (int(x) + 5, int(y) - 5),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)  # Белый текст
        
        return frame_copy 