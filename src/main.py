#!/usr/bin/env python3
import rospy
import cv2
import numpy as np
import time
import os
import argparse
from hand_tracker.pose_tracker import PoseTracker
from hand_tracker.video_processor import VideoProcessor
from robot_control.ur5_controller import UR5Controller
from utils.coordinate_transform import CoordinateTransformer

class HandControlSystem:
    def __init__(self, video_path: str = None):
        rospy.init_node('hand_control_system')
        
        # Инициализация компонентов
        self.pose_tracker = PoseTracker()
        self.robot_controller = UR5Controller()
        self.video_processor = VideoProcessor(video_path)
        self.coordinate_transformer = CoordinateTransformer()  # Добавляем преобразователь координат
        
        # Метрики производительности
        self.target_accuracy = 80.0  # Минимальная требуемая точность
        self.max_delay = 5.0  # Максимально допустимая задержка в секундах
        
        # Переменные состояния
        self.target_pose = None
        self.is_recording = False
        self.is_replaying = False
        self.show_coordinates = True
        
    def start_recording(self):
        """Начало записи целевой позы"""
        self.is_recording = True
        self.target_pose = None
        print("Запись начата. Нажмите 'q' для остановки записи.")
        
    def stop_recording(self):
        """Остановка записи и сохранение целевой позы"""
        self.is_recording = False
        print("Запись остановлена.")
        
    def start_replay(self):
        """Начало воспроизведения записанной позы"""
        if self.target_pose is None:
            print("Нет записанной позы. Пожалуйста, сначала запишите позу.")
            return
            
        self.is_replaying = True
        print("Воспроизведение начато. Нажмите 'q' для остановки.")
        
    def stop_replay(self):
        """Остановка воспроизведения позы"""
        self.is_replaying = False
        print("Воспроизведение остановлено.")
        
    def display_info(self, frame: np.ndarray, current_pose, accuracy: float = None):
        """
        Отображение информации на кадре
        
        Args:
            frame: Кадр для отображения
            current_pose: Текущая поза
            accuracy: Точность (опционально)
        """
        # Отображение режима работы
        mode_text = "Режим: "
        if self.is_recording:
            mode_text += "Запись"
        elif self.is_replaying:
            mode_text += "Воспроизведение"
        else:
            mode_text += "Ожидание"
            
        cv2.putText(frame, mode_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Отображение точности
        if accuracy is not None:
            cv2.putText(frame, f"Точность: {accuracy:.1f}%", (10, 70),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Отображение координат робота
        robot_pose = self.robot_controller.get_current_pose()
        if robot_pose is not None:
            # Преобразуем координаты робота в систему координат камеры для отображения
            robot_cam_coords = self.coordinate_transformer.gazebo_to_camera(robot_pose)
            cv2.putText(frame, 
                       f"Робот (камера): ({robot_cam_coords[0]:.1f}, {robot_cam_coords[1]:.1f}, {robot_cam_coords[2]:.1f})",
                       (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, 
                       f"Робот (Gazebo): ({robot_pose[0]:.1f}, {robot_pose[1]:.1f}, {robot_pose[2]:.1f})",
                       (10, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Отображение координат цели
        if self.target_pose is not None and current_pose is not None:
            # Находим центр руки (точка 1 в COCO модели)
            if current_pose[1] is not None and self.target_pose[1] is not None:
                current_center = current_pose[1]
                target_center = self.target_pose[1]
                
                # Преобразуем координаты цели в систему Gazebo
                target_gazebo = self.coordinate_transformer.camera_to_gazebo(target_center)
                current_gazebo = self.coordinate_transformer.camera_to_gazebo(current_center)
                
                cv2.putText(frame, 
                           f"Цель (камера): ({target_center[0]:.1f}, {target_center[1]:.1f}, {target_center[2]:.1f})",
                           (10, 190), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(frame,
                           f"Цель (Gazebo): ({target_gazebo[0]:.1f}, {target_gazebo[1]:.1f}, {target_gazebo[2]:.1f})",
                           (10, 230), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(frame,
                           f"Текущая (Gazebo): ({current_gazebo[0]:.1f}, {current_gazebo[1]:.1f}, {current_gazebo[2]:.1f})",
                           (10, 270), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
    def run(self):
        if not self.video_processor.initialize():
            print("Ошибка инициализации видеопотока")
            return
            
        while not rospy.is_shutdown():
            ret, frame, depth_frame = self.video_processor.read_frame()
            if not ret:
                if self.video_processor.video_path:
                    print("Видео закончилось. Нажмите 'r' для перезапуска или 'q' для выхода.")
                    self.video_processor.reset()
                    continue
                else:
                    break
                
            # Обработка кадра с определением позы
            current_pose = self.pose_tracker.process_frame(frame, depth_frame)
            
            # Отрисовка позы и координат
            frame = self.pose_tracker.draw_pose(frame, current_pose, self.show_coordinates)
            
            if self.is_recording:
                self.target_pose = current_pose
                
            elif self.is_replaying and self.target_pose is not None:
                # Расчет точности
                accuracy = self.pose_tracker.calculate_accuracy(current_pose, self.target_pose)
                
                # Проверка соответствия требованиям точности
                if accuracy >= self.target_accuracy:
                    # Измерение времени выполнения
                    start_time = time.time()
                    
                    # Преобразуем координаты в систему Gazebo перед отправкой роботу
                    if current_pose[1] is not None:
                        gazebo_coords = self.coordinate_transformer.camera_to_gazebo(current_pose[1])
                        # Создаем словарь с координатами в формате, ожидаемом роботом
                        pose_data = {
                            'position': {
                                'x': gazebo_coords[0],
                                'y': gazebo_coords[1],
                                'z': gazebo_coords[2]
                            },
                            'orientation': {
                                'x': 0.0,
                                'y': 0.0,
                                'z': 0.0,
                                'w': 1.0
                            }
                        }
                        # Движение робота
                        success = self.robot_controller.move_to_pose(pose_data)
                        
                        execution_time = time.time() - start_time
                        
                        if success and execution_time <= self.max_delay:
                            print(f"Поза выполнена успешно. Точность: {accuracy:.1f}%, Время: {execution_time:.1f}с")
                            print(f"Координаты в Gazebo: ({gazebo_coords[0]:.3f}, {gazebo_coords[1]:.3f}, {gazebo_coords[2]:.3f})")
                        else:
                            print(f"Не удалось выполнить позу или превышен лимит времени. Время: {execution_time:.1f}с")
            
            # Отображение информации
            self.display_info(frame, current_pose, 
                            self.pose_tracker.calculate_accuracy(current_pose, self.target_pose) 
                            if self.target_pose is not None else None)
            
            # Отображение прогресса для видео
            if self.video_processor.video_path:
                progress = self.video_processor.get_progress()
                cv2.putText(frame, f"Прогресс: {progress:.1%}", (10, 230),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
            cv2.imshow('Система управления рукой', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                self.start_recording()
            elif key == ord('p'):
                self.start_replay()
            elif key == ord('c'):
                self.show_coordinates = not self.show_coordinates
                
        self.video_processor.release()
        cv2.destroyAllWindows()
        self.robot_controller.cleanup()

def main():
    parser = argparse.ArgumentParser(description='Система управления рукой UR5')
    parser.add_argument('--video', type=str, help='Путь к видеофайлу (опционально)')
    args = parser.parse_args()
    
    try:
        system = HandControlSystem(args.video)
        system.run()
    except rospy.ROSInterruptException:
        pass

if __name__ == '__main__':
    main() 