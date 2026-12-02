import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from std_srvs.srv import Empty


def normalize_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


class YildizCizici(Node):
    def __init__(self):
        super().__init__('yildiz_cizici')

        self.declare_parameter('kenar', 4.0)
        self.kenar = float(self.get_parameter('kenar').value)

        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pose_sub = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.clear_client = self.create_client(Empty, '/clear')

        self.pose = None

    def pose_callback(self, msg):
        self.pose = msg

    def wait_for_pose(self):
        while rclpy.ok() and self.pose is None:
            rclpy.spin_once(self, timeout_sec=0.1)

    def stop(self):
        self.cmd_pub.publish(Twist())

    def clear_screen(self):
        if self.clear_client.wait_for_service(timeout_sec=2.0):
            future = self.clear_client.call_async(Empty.Request())
            rclpy.spin_until_future_complete(self, future)
        else:
            self.get_logger().warn('/clear servisi bulunamadi.')

    def turn_to_angle(self, target_theta):
        msg = Twist()
        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.02)
            err = normalize_angle(target_theta - self.pose.theta)
            if abs(err) < 0.005:
                break
            msg.linear.x = 0.0
            msg.angular.z = max(min(2.0 * err, 1.5), -1.5)
            self.cmd_pub.publish(msg)
        self.stop()

    def go_to_goal(self, target_x, target_y, target_theta=0.0):
        msg = Twist()
        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.02)
            dx = target_x - self.pose.x
            dy = target_y - self.pose.y
            dist = math.hypot(dx, dy)

            if dist < 0.03:
                break

            angle_to_goal = math.atan2(dy, dx)
            angle_err = normalize_angle(angle_to_goal - self.pose.theta)

            if abs(angle_err) > 0.05:
                msg.linear.x = 0.0
                msg.angular.z = max(min(2.0 * angle_err, 2.0), -2.0)
            else:
                msg.linear.x = min(1.5 * dist, 2.0)
                msg.angular.z = 2.0 * angle_err

            self.cmd_pub.publish(msg)

        self.stop()
        self.turn_to_angle(target_theta)

    def move_forward(self, distance):
        start_x = self.pose.x
        start_y = self.pose.y
        msg = Twist()

        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.02)
            traveled = math.hypot(self.pose.x - start_x, self.pose.y - start_y)
            remaining = distance - traveled

            if remaining <= 0.01:
                break

            msg.linear.x = max(min(1.5 * remaining, 1.5), 0.1)
            msg.angular.z = 0.0
            self.cmd_pub.publish(msg)

        self.stop()

    def draw_star(self):
        self.wait_for_pose()

        self.get_logger().info('Baslangic konumuna (3.0, 3.0) gidiliyor...')
        self.go_to_goal(3.0, 3.0, 0.0)

        self.get_logger().info('Ekran temizleniyor (/clear)...')
        self.clear_screen()

        self.get_logger().info(f'Yildiz ciziliyor (kenar={self.kenar})...')
        for _ in range(5):
            self.move_forward(self.kenar)
            target_theta = normalize_angle(self.pose.theta + math.radians(144.0))
            self.turn_to_angle(target_theta)

        self.get_logger().info('Yildiz tamamlandi.')


def main(args=None):
    rclpy.init(args=args)
    node = YildizCizici()
    try:
        node.draw_star()
    finally:
        node.stop()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
