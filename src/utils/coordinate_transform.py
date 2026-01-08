import numpy as np
from typing import Tuple, List
import cv2

class CoordinateTransformer:
    def __init__(self, camera_matrix: np.ndarray = None, dist_coeffs: np.ndarray = None):
        """
        Инициализация преобразователя координат
        
        Args:
            camera_matrix: Матрица камеры (3x3) для преобразования координат
            dist_coeffs: Коэффициенты искажения камеры
        """
        # Если матрица камеры не предоставлена, используем значения по умолчанию
        # Эти значения нужно будет откалибровать для конкретной камеры
        if camera_matrix is None:
            self.camera_matrix = np.array([
                [1000, 0, 640],  # fx, 0, cx
                [0, 1000, 480],  # 0, fy, cy
                [0, 0, 1]        # 0, 0, 1
            ])
        else:
            self.camera_matrix = camera_matrix
            
        self.dist_coeffs = dist_coeffs if dist_coeffs is not None else np.zeros(5)
        
        # Параметры для преобразования в метры
        # Эти значения нужно будет настроить в зависимости от реальных размеров
        self.scale_factor = 0.1  # масштабный коэффициент для перевода в метры
        
    def camera_to_gazebo(self, camera_coords: Tuple[float, float, float]) -> Tuple[float, float, float]:
        """
        Преобразование координат из системы координат камеры в систему координат Gazebo
        
        Система координат камеры:
        - x: вправо
        - y: вниз
        - z: в глубину
        
        Система координат Gazebo:
        - x: вправо-влево
        - y: в глубину
        - z: вверх
        
        Args:
            camera_coords: Координаты в системе камеры (x, y, z)
            
        Returns:
            Tuple[float, float, float]: Координаты в системе Gazebo (x, y, z)
        """
        x_cam, y_cam, z_cam = camera_coords
        
        # Преобразование координат
        # 1. Масштабирование в метры
        x_meters = x_cam * self.scale_factor
        y_meters = y_cam * self.scale_factor
        z_meters = z_cam * self.scale_factor
        
        # 2. Преобразование в систему координат Gazebo
        x_gazebo = x_meters  # x остается тем же
        y_gazebo = z_meters  # z камеры становится y в Gazebo
        z_gazebo = -y_meters  # -y камеры становится z в Gazebo
        
        return (x_gazebo, y_gazebo, z_gazebo)
    
    def gazebo_to_camera(self, gazebo_coords: Tuple[float, float, float]) -> Tuple[float, float, float]:
        """
        Преобразование координат из системы координат Gazebo в систему координат камеры
        
        Args:
            gazebo_coords: Координаты в системе Gazebo (x, y, z)
            
        Returns:
            Tuple[float, float, float]: Координаты в системе камеры (x, y, z)
        """
        x_gazebo, y_gazebo, z_gazebo = gazebo_coords
        
        # Преобразование координат
        x_cam = x_gazebo / self.scale_factor  # x остается тем же
        y_cam = -z_gazebo / self.scale_factor  # -z Gazebo становится y камеры
        z_cam = y_gazebo / self.scale_factor  # y Gazebo становится z камеры
        
        return (x_cam, y_cam, z_cam)
    
    def calibrate_camera(self, image_points: List[Tuple[float, float]], 
                        world_points: List[Tuple[float, float, float]]) -> None:
        """
        Калибровка камеры с использованием известных точек
        
        Args:
            image_points: Список точек на изображении (x, y)
            world_points: Список соответствующих точек в реальном мире (x, y, z)
        """
        if len(image_points) < 4 or len(world_points) < 4:
            raise ValueError("Необходимо как минимум 4 точки для калибровки")
            
        # Преобразование точек в numpy массивы
        image_points = np.array(image_points, dtype=np.float32)
        world_points = np.array(world_points, dtype=np.float32)
        
        # Калибровка камеры
        ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(
            [world_points], [image_points], 
            (1280, 720),  # размер изображения
            None, None
        )
        
        if ret:
            self.camera_matrix = mtx
            self.dist_coeffs = dist
        else:
            raise RuntimeError("Ошибка при калибровке камеры") 