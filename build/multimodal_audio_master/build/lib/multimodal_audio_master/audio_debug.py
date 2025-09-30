#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt8MultiArray
import numpy as np


class AudioDebug(Node):
    def __init__(self):
        super().__init__('audio_debug')
        self.subscription = self.create_subscription(
            UInt8MultiArray,
            '/audio/raw',
            self.listener_callback,
            10)

    def listener_callback(self, msg):
        if not msg.data:
            return
        audio = np.frombuffer(bytearray(msg.data), dtype=np.int16)
        rms = np.sqrt(np.mean(np.square(audio.astype(np.float32))))
        self.get_logger().info(f'RMS={rms:.2f}, first_samples={audio[:8]}')


def main(args=None):
    rclpy.init(args=args)
    node = AudioDebug()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
