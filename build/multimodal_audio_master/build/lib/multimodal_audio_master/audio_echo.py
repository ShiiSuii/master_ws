import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt8MultiArray


class AudioEchoNode(Node):
    def __init__(self):
        super().__init__('audio_echo')
        self.subscription = self.create_subscription(
            UInt8MultiArray,
            'audio/raw',
            self.listener_callback,
            10)
        self.publisher = self.create_publisher(UInt8MultiArray, 'audio/response', 10)
        self.get_logger().info("🔁 AudioEchoNode inicializado: reenviando /audio/raw -> /audio/response")

    def listener_callback(self, msg: UInt8MultiArray):
        if msg.data:
            self.publisher.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = AudioEchoNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
