import cv2
import numpy as np
import os
from typing import Optional, Tuple
import pyrealsense2 as rs

class VideoProcessor:
    def __init__(self, video_path: Optional[str] = None):
        """
        Инициализация обработчика видео
        
        Args:
            video_path: Путь к видеофайлу. Если None, будет использоваться камера Astra
        """
        self.video_path = video_path  # Путь к видеофайлу
        self.cap = None  # Объект захвата видео
        self.pipeline = None  # Поток данных камеры Astra
        self.depth_scale = None  # Масштаб глубины для камеры
        self.frame_count = 0  # Общее количество кадров
        self.current_frame = 0  # Текущий кадр
        self.fps = 0  # Частота кадров
        self.frame_size = (0, 0)  # Размер кадра (ширина, высота)
        
    def initialize(self) -> bool:
        """
        Инициализация видеопотока
        
        Returns:
            bool: True если инициализация успешна, False в противном случае
        """
        if self.video_path:
            # Проверка существования видеофайла
            if not os.path.exists(self.video_path):
                print(f"Ошибка: файл {self.video_path} не найден")
                return False
            self.cap = cv2.VideoCapture(self.video_path)
        else:
            # Инициализация камеры Astra
            try:
                # Создание и настройка потока данных
                self.pipeline = rs.pipeline()
                config = rs.config()
                # Настройка потоков глубины и цвета
                config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
                config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
                
                # Запуск потока и получение параметров
                profile = self.pipeline.start(config)
                depth_sensor = profile.get_device().first_depth_sensor()
                self.depth_scale = depth_sensor.get_depth_scale()
                
                # Установка параметров видео
                self.frame_size = (640, 480)
                self.fps = 30
                return True
                
            except Exception as e:
                print(f"Ошибка инициализации камеры Astra: {e}")
                return False
            
        # Проверка успешности открытия видеопотока
        if self.cap is not None and not self.cap.isOpened():
            print("Ошибка: не удалось открыть видеопоток")
            return False
            
        # Получение параметров видео для обычной камеры
        if self.cap is not None:
            self.frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.fps = self.cap.get(cv2.CAP_PROP_FPS)
            self.frame_size = (
                int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            )
        
        return True
        
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray], Optional[np.ndarray]]:
        """
        Чтение следующего кадра и карты глубины
        
        Returns:
            Tuple[bool, Optional[np.ndarray], Optional[np.ndarray]]: 
                - успех операции
                - кадр в формате BGR
                - карта глубины (если доступна)
        """
        if self.video_path:
            # Чтение кадра из видеофайла
            if self.cap is None:
                return False, None, None
                
            ret, frame = self.cap.read()
            if ret:
                self.current_frame += 1
            return ret, frame, None
        else:
            try:
                # Получение кадров с камеры Astra
                frames = self.pipeline.wait_for_frames()
                depth_frame = frames.get_depth_frame()  # Кадр глубины
                color_frame = frames.get_color_frame()  # Цветной кадр
                
                if not depth_frame or not color_frame:
                    return False, None, None
                    
                # Преобразование кадров в numpy массивы
                depth_image = np.asanyarray(depth_frame.get_data())
                color_image = np.asanyarray(color_frame.get_data())
                
                return True, color_image, depth_image
                
            except Exception as e:
                print(f"Ошибка чтения кадра с камеры Astra: {e}")
                return False, None, None
                
    def get_depth_at_point(self, x: int, y: int, depth_frame: np.ndarray) -> float:
        """
        Получение значения глубины в точке (x, y)
        
        Args:
            x: X-координата точки
            y: Y-координата точки
            depth_frame: Карта глубины
            
        Returns:
            float: Значение глубины в миллиметрах
        """
        # Проверка валидности координат и наличия карты глубины
        if depth_frame is None or not (0 <= x < depth_frame.shape[1] and 0 <= y < depth_frame.shape[0]):
            return 0.0
            
        # Получение значения глубины с учетом масштаба
        return depth_frame[y, x] * self.depth_scale if self.depth_scale else 0.0
        
    def get_progress(self) -> float:
        """
        Получение прогресса воспроизведения видео
        
        Returns:
            float: Прогресс от 0 до 1
        """
        if self.frame_count == 0:
            return 0.0
        return self.current_frame / self.frame_count
        
    def reset(self) -> None:
        """Сброс видеопотока в начальное положение"""
        if self.cap is not None:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            self.current_frame = 0
            
    def release(self) -> None:
        """Освобождение ресурсов и закрытие видеопотоков"""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        if self.pipeline is not None:
            self.pipeline.stop()
            self.pipeline = None 