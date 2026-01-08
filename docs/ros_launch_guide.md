# Руководство по запуску системы в ROS

## Подготовка окружения

1. **Активация окружения ROS**
```bash
source /opt/ros/noetic/setup.bash
```

2. **Создание рабочего пространства ROS**
```bash
# Создание директории для рабочего пространства
mkdir -p ~/ur5_ws/src
cd ~/ur5_ws/src

# Инициализация рабочего пространства
catkin_init_workspace

# Копирование проекта в рабочее пространство
cp -r /путь/к/ur5_hand_control .
```

3. **Установка зависимостей**
```bash
# Переход в корень рабочего пространства
cd ~/ur5_ws

# Установка системных зависимостей
sudo apt-get install python3-catkin-tools python3-osrf-pycommon

# Установка Python-зависимостей
pip install -r src/ur5_hand_control/requirements.txt
```

4. **Сборка проекта**
```bash
# В корне рабочего пространства
catkin build
```

## Запуск системы

Откройте три разных терминала и выполните следующие команды:

### Терминал 1 - Запуск ROS
```bash
# Активация окружения ROS
source /opt/ros/noetic/setup.bash
source ~/ur5_ws/devel/setup.bash

# Запуск ROS
roscore
```

### Терминал 2 - Запуск Gazebo и робота
```bash
# Активация окружения ROS
source /opt/ros/noetic/setup.bash
source ~/ur5_ws/devel/setup.bash

# Запуск Gazebo и робота
roslaunch ur5_hand_control ur5.launch
```

### Терминал 3 - Запуск системы управления
```bash
# Активация окружения ROS
source /opt/ros/noetic/setup.bash
source ~/ur5_ws/devel/setup.bash

# Запуск системы управления
roslaunch ur5_hand_control hand_control.launch
```

## Проверка работы системы

После запуска всех компонентов:
- В окне Gazebo должна появиться модель робота UR5
- В отдельном окне появится изображение с веб-камеры с отмеченными ключевыми точками руки
- Движения вашей руки должны отображаться в движении робота

## Остановка системы

Для корректного завершения работы:
1. В каждом терминале нажмите Ctrl+C
2. Сначала завершите `hand_control.launch`
3. Затем `ur5.launch`
4. В последнюю очередь `roscore`

## Диагностика и отладка

### Проверка подключения веб-камеры
```bash
ls /dev/video*
```

### Просмотр активных топиков
```bash
rostopic list
```

### Просмотр сообщений в топике
```bash
rostopic echo /ur5/arm_controller/command
```

### Проверка состояния узлов
```bash
rosnode list
rosnode info /hand_control
```

### Проверка установленных ROS-пакетов
```bash
rospack list
```

## Настройка параметров

### Изменение параметров в файле конфигурации
Отредактируйте файл `ur5_hand_control/launch/hand_control.launch`:
- `smoothing_factor` - коэффициент сглаживания движений (0.0 - 1.0)
- `camera_index` - индекс камеры (обычно 0 для встроенной камеры)

### Изменение параметров во время работы
```bash
rosparam set /hand_control/smoothing_factor 0.5
```

## Возможные проблемы и их решение

1. **Проблемы с веб-камерой**
   - Проверьте подключение камеры
   - Убедитесь, что камера не используется другими приложениями
   - Попробуйте другой индекс камеры в параметрах

2. **Проблемы с Gazebo**
   - Проверьте установку Gazebo
   - Убедитесь, что модель UR5 установлена корректно
   - Проверьте наличие необходимых пакетов ROS

3. **Проблемы с ROS**
   - Проверьте, что ROS запущен (`roscore`)
   - Убедитесь, что все необходимые пакеты установлены
   - Проверьте логи ROS в директории `~/.ros/log`

## Дополнительные ресурсы

- [Документация ROS](http://wiki.ros.org/)
- [Документация Gazebo](http://gazebosim.org/tutorials)
- [Документация UR5](https://www.universal-robots.com/articles/ur/interface-communication/real-time-data-exchange-rtde-guide/) 