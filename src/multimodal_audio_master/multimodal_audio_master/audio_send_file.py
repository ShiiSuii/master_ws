import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt8MultiArray
import wave

class AudioFileSender(Node):
    def __init__(self, filename):
        super().__init__('audio_file_sender')
        pub = self.create_publisher(UInt8MultiArray, '/audio/file', 10)

        # Abrir archivo WAV
        with wave.open(filename, "rb") as wf:
            self.rate = wf.getframerate()
            self.channels = wf.getnchannels()
            frames = wf.readframes(wf.getnframes())

        # Publicar solo los datos PCM
        msg = UInt8MultiArray()
        msg.data = list(frames)
        pub.publish(msg)
        self.get_logger().info(
            f"📤 Enviado {filename}: {len(frames)} bytes, {self.channels} ch, {self.rate} Hz"
        )

def main(args=None):
    import sys
    if len(sys.argv) < 2:
        print("Uso: ros2 run multimodal_audio_master audio_send_file <archivo.wav>")
        return
    rclpy.init()
    node = AudioFileSender(sys.argv[1])
    rclpy.spin_once(node, timeout_sec=1.0)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
