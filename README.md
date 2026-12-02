# yildiz_py - Kaplumbağayla Yıldız Çizme

ROS 2 `turtlesim` üzerinde kaplumbağayı `(3.0, 3.0)` başlangıç konumuna (yön `0°`) götürüp ekranı temizledikten (`/clear`) sonra 5 köşeli yıldız çizen Python paketi.

## Derleme

```bash
cd ~/ros2_ws
colcon build --packages-select yildiz_py
source install/setup.bash
```

## Çalıştırma

**1. Terminal (Turtlesim):**

```bash
ros2 run turtlesim turtlesim_node
```

**2. Terminal (Varsayılan `kenar:=4.0` ile):**

```bash
source ~/ros2_ws/install/setup.bash
ros2 run yildiz_py yildiz_ciz
```

Farklı kenar uzunluğu parametresi ile çalıştırmak için:

```bash
ros2 run yildiz_py yildiz_ciz --ros-args -p kenar:=3.0
``` 

## Ekran Görüntüsü

![Turtlesim Yıldız](ekran_goruntusu.png)
