# UR5 Hand Control System

Система управления роботом-манипулятором UR5 с помощью жестов руки в реальном времени.

## 📋 Описание

Проект представляет собой систему телеуправления промышленным роботом-манипулятором Universal Robots UR5 с использованием компьютерного зрения для отслеживания движений руки оператора. Система использует веб-камеру для захвата жестов, обрабатывает их с помощью MediaPipe и OpenCV, и преобразует в команды управления роботом через ROS (Robot Operating System).

### Основные возможности

- 🖐️ **Отслеживание жестов руки** - Распознавание и трекинг движений руки в реальном времени
- 🤖 **Управление роботом UR5** - Плавное и точное управление манипулятором
- 📹 **Запись и воспроизведение** - Возможность записи движений для последующего воспроизведения
- 🎯 **Преобразование координат** - Автоматическое преобразование координат руки в координаты робота
- 📊 **Метрики производительности** - Мониторинг точности и времени отклика системы

## 🛠 Технологии

### Основные технологии
- **Python 3.8+** - Основной язык программирования
- **ROS Noetic** - Robot Operating System для управления роботом
- **Gazebo** - Симулятор робота для тестирования
- **OpenCV** - Обработка изображений и компьютерное зрение
- **MediaPipe** - Распознавание жестов и позы руки
- **MoveIt!** - Планирование движений робота

### Зависимости
- `opencv-python >= 4.5.1`
- `numpy >= 1.19.2`
- `mediapipe >= 0.8.9`
- `rospy >= 1.15.9`
- `moveit-python >= 0.4.0`
- `pytest >= 6.0.0`

Полный список зависимостей см. в `requirements.txt`

## 📦 Требования

### Системные требования
- **ОС:** Ubuntu 20.04 (рекомендуется) или совместимая Linux система
- **Python:** 3.8 или выше
- **ROS:** Noetic (для Ubuntu 20.04)
- **Gazebo:** Последняя версия
- **Оборудование:**
  - Веб-камера (USB или встроенная)
  - Робот UR5 (физический или симуляция в Gazebo)

### Программное обеспечение
- ROS Noetic Desktop Full
- Gazebo Simulator
- Python 3.8+
- pip

## 🚀 Установка

### 1. Установка ROS Noetic

```bash
# Добавление репозитория ROS
sudo sh -c 'echo "deb http://packages.ros.org/ros/ubuntu $(lsb_release -sc) main" > /etc/apt/sources.list.d/ros-latest.list'

# Добавление ключа
sudo apt-key adv --keyserver 'hkp://keyserver.ubuntu.com:80' --recv-key C1CF6E31E6BADE8868B172B4F42ED6FBAB17C654

# Обновление пакетов
sudo apt update

# Установка ROS Noetic
sudo apt install ros-noetic-desktop-full

# Инициализация rosdep
sudo rosdep init
rosdep update

# Настройка окружения
echo "source /opt/ros/noetic/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

### 2. Установка Gazebo

```bash
sudo apt install gazebo11 libgazebo11-dev
```

### 3. Установка зависимостей проекта

```bash
# Клонирование репозитория
git clone <repository-url>
cd ur5-hand-control

# Создание виртуального окружения (рекомендуется)
python3 -m venv venv
source venv/bin/activate

# Установка Python зависимостей
pip install -r requirements.txt
```

### 4. Настройка ROS workspace

```bash
# Создание catkin workspace
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src

# Копирование пакета в workspace
cp -r <path-to-project>/ur5_hand_control .

# Установка зависимостей
cd ~/catkin_ws
rosdep install --from-paths src --ignore-src -r -y

# Сборка пакета
catkin_make

# Настройка окружения
source devel/setup.bash
```

## 🎮 Использование

### Запуск системы

#### 1. Запуск ROS и Gazebo

```bash
# Терминал 1: Запуск ROS core
roscore

# Терминал 2: Запуск робота UR5 в Gazebo
roslaunch ur5_hand_control ur5.launch
```

#### 2. Запуск системы управления жестами

```bash
# Терминал 3: Запуск системы отслеживания руки и управления роботом
roslaunch ur5_hand_control hand_control.launch
```

### Управление

После запуска системы используйте следующие клавиши:

- **`r`** - Начать запись движения руки
- **`q`** - Остановить запись
- **`p`** - Воспроизвести записанное движение
- **`Esc`** или **`q`** - Выход из программы

### Работа с видео

Для работы с предзаписанным видео:

```bash
python src/main.py --video path/to/video.mp4
```

## 📁 Структура проекта

```
ur5_hand_control/
├── src/                          # Исходный код
│   ├── main.py                   # Главный файл системы
│   ├── hand_tracker/             # Модуль отслеживания руки
│   │   ├── hand_tracker.py       # Основной трекер руки
│   │   ├── pose_tracker.py       # Трекер позы
│   │   └── video_processor.py   # Обработка видео
│   ├── robot_control/            # Модуль управления роботом
│   │   └── ur5_controller.py     # Контроллер UR5
│   └── utils/                     # Утилиты
│       └── coordinate_transform.py # Преобразование координат
├── launch/                       # ROS launch файлы
│   ├── ur5.launch               # Запуск робота UR5
│   └── hand_control.launch      # Запуск системы управления
├── test/                         # Тесты
│   ├── test_hand_tracking.py    # Тесты отслеживания руки
│   └── test_robot_control.py    # Тесты управления роботом
├── docs/                         # Документация
│   ├── INSTALLATION.md          # Инструкция по установке
│   ├── technical_specification.md # Техническая спецификация
│   ├── ros_launch_guide.md      # Руководство по ROS launch
│   └── CODE_LISTING.md          # Описание кода
├── requirements.txt              # Python зависимости
├── package.xml                   # ROS package описание
├── CMakeLists.txt               # CMake конфигурация
└── README.md                     # Этот файл
```

## 🏗 Архитектура системы

Система состоит из следующих основных компонентов:

1. **Hand Tracker** - Отслеживание и распознавание жестов руки с помощью MediaPipe
2. **Coordinate Transformer** - Преобразование координат руки в координаты рабочего пространства робота
3. **Robot Controller** - Управление роботом через ROS MoveIt!
4. **Video Processor** - Обработка видео потока (веб-камера или файл)

### Поток данных

```
Веб-камера → Hand Tracker → Coordinate Transformer → Robot Controller → UR5 Robot
```

## 🧪 Тестирование

### Запуск тестов

```bash
# Запуск всех тестов
python -m pytest test/

# Запуск конкретного теста
python -m pytest test/test_hand_tracking.py

# Запуск с подробным выводом
python -m pytest test/ -v
```

### Тестирование компонентов

```bash
# Тест отслеживания руки
python test/test_hand_tracking.py

# Тест управления роботом
python test/test_robot_control.py
```

## 📊 Требования к производительности

Система должна соответствовать следующим метрикам:

- **Повторяемость:** ≥ 80%
- **Точность траектории:** ≥ 95%
- **Время реакции:** ≤ 3 секунды
- **Точность распознавания руки:** ≥ 90%
- **Стабильность работы:** ≥ 99% времени без сбоев

## 🔧 Настройка

### Параметры робота

Параметры управления роботом можно настроить в `src/robot_control/ur5_controller.py`:

- `planning_time` - Время планирования движения
- `max_velocity_scaling_factor` - Максимальная скорость
- `max_acceleration_scaling_factor` - Максимальное ускорение

### Параметры отслеживания

Настройки отслеживания руки находятся в `src/hand_tracker/hand_tracker.py`.

## 🐛 Устранение неполадок

### Проблемы с камерой

Если камера не определяется:
```bash
# Проверка доступных камер
ls /dev/video*

# Установка прав доступа
sudo chmod 666 /dev/video0
```

### Проблемы с ROS

Если ROS не запускается:
```bash
# Проверка окружения ROS
echo $ROS_DISTRO

# Перезагрузка окружения
source /opt/ros/noetic/setup.bash
```

### Проблемы с зависимостями

```bash
# Обновление pip
pip install --upgrade pip

# Переустановка зависимостей
pip install -r requirements.txt --force-reinstall
```

## 📝 Лицензия

Этот проект создан в образовательных целях.

## 👥 Авторы

Проект разработан для управления роботом-манипулятором UR5 с помощью жестов руки.

## 🤝 Вклад в проект

Приветствуются любые улучшения и дополнения! Создавайте Issues и Pull Requests.

## 📞 Контакты

По вопросам и предложениям создавайте Issues в репозитории.

---

**Примечание:** Для работы с физическим роботом UR5 требуется дополнительная настройка и соблюдение мер безопасности. Всегда тестируйте систему сначала в симуляторе Gazebo.
