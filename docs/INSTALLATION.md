# Инструкция по установке и запуску системы управления UR5

## 1. Требования к системе

### 1.1. Программное обеспечение
- Ubuntu 20.04 LTS или новее
- ROS Noetic
- Python 3.8 или новее
- OpenCV 4.5.0 или новее
- MoveIt!

### 1.2. Аппаратное обеспечение
- UR5 робот
- Веб-камера (опционально)
- Компьютер с поддержкой CUDA (рекомендуется для OpenPose)

## 2. Установка зависимостей

### 2.1. Установка ROS и MoveIt!
```bash
# Установка ROS Noetic
sudo sh -c 'echo "deb http://packages.ros.org/ros/ubuntu $(lsb_release -sc) main" > /etc/apt/sources.list.d/ros-latest.list'
sudo apt-key adv --keyserver 'hkp://keyserver.ubuntu.com:80' --recv-key C1CF6E31E6BADE8868B172B4F42ED6FBAB17C654
sudo apt update
sudo apt install ros-noetic-desktop-full

# Установка MoveIt!
sudo apt install ros-noetic-moveit
```

### 2.2. Установка Python-зависимостей
```bash
pip install -r requirements.txt
```

### 2.3. Установка OpenPose
```bash
# Клонирование репозитория
git clone https://github.com/CMU-Perceptual-Computing-Lab/openpose
cd openpose

# Установка зависимостей
sudo apt-get install cmake libopencv-dev python3-dev python3-numpy

# Сборка
mkdir build
cd build
cmake ..
make -j`nproc`
```

## 3. Настройка проекта

### 3.1. Копирование моделей OpenPose
```bash
# Создание директории для моделей
mkdir -p models

# Копирование моделей из OpenPose
cp openpose/models/pose/coco/pose_deploy_linevec.prototxt models/
cp openpose/models/pose/coco/pose_iter_440000.caffemodel models/
```

### 3.2. Настройка ROS
```bash
# Создание рабочего пространства
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src
catkin_init_workspace

# Копирование пакета
cp -r /path/to/ur5_hand_control ~/catkin_ws/src/

# Сборка
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

## 4. Запуск системы

### 4.1. Запуск ROS и MoveIt!
```bash
# Запуск ROS core
roscore

# В новом терминале
source ~/catkin_ws/devel/setup.bash
roslaunch ur5_moveit_config ur5_moveit_planning_execution.launch
```

### 4.2. Запуск системы управления

#### 4.2.1. Запуск с камерой
```bash
# В новом терминале
source ~/catkin_ws/devel/setup.bash
python3 src/ur5_hand_control/src/main.py
```

#### 4.2.2. Запуск с видеофайлом
```bash
# В новом терминале
source ~/catkin_ws/devel/setup.bash
python3 src/ur5_hand_control/src/main.py --video /path/to/your/video.mp4
```

## 5. Использование

### 5.1. Управление с камеры
1. После запуска программы появится окно с изображением с камеры
2. Нажмите 'r' для начала записи позы
3. Примите нужную позу перед камерой
4. Нажмите 'q' для остановки записи
5. Нажмите 'p' для начала воспроизведения
6. Повторите записанную позу
7. Робот будет повторять движения при достижении точности ≥80%

### 5.2. Управление с видеофайла
1. После запуска программы появится окно с видео
2. В верхнем левом углу отображается прогресс воспроизведения
3. Нажмите 'r' для начала записи позы
4. Дождитесь нужного момента в видео
5. Нажмите 'q' для остановки записи
6. Нажмите 'p' для начала воспроизведения
7. Робот будет повторять движения при достижении точности ≥80%
8. По окончании видео нажмите 'r' для перезапуска или 'q' для выхода

## 6. Устранение неполадок

### 6.1. Проблемы с камерой
- Проверьте подключение камеры
- Убедитесь, что камера не используется другими программами
- Проверьте права доступа к камере

### 6.2. Проблемы с видеофайлом
- Убедитесь, что файл существует и доступен для чтения
- Проверьте формат видео (поддерживаются форматы, которые может открыть OpenCV)
- Проверьте права доступа к файлу

### 6.3. Проблемы с ROS
- Проверьте, что ROS core запущен
- Убедитесь, что все необходимые пакеты установлены
- Проверьте настройки сети для ROS

### 6.4. Проблемы с OpenPose
- Проверьте наличие моделей в директории models/
- Убедитесь, что CUDA установлена и работает корректно
- Проверьте версию OpenCV 