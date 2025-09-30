import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt8MultiArray
import wave
import numpy as np

class AudioSaver(Node):
    def __init__(self):
        super().__init__('audio_saver')
        self.sub = self.create_subscription(
            UInt8MultiArray, '/audio/recorded', self.cb, 10)
        self.rate = 44100
        self.channels = 1
        self.get_logger().info("💾 Esperando audio desde Jetson...")

    def cb(self, msg):
        self.get_logger().info(f"📥 Recibidos {len(msg.data)} bytes")
        audio = np.frombuffer(bytes(msg.data), dtype=np.int16)

        with wave.open("received_from_jetson.wav", "wb") as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(2)
            wf.setframerate(self.rate)
            wf.writeframes(audio.tobytes())
        self.get_logger().info("✅ Guardado como received_from_jetson.wav")

def main():
    rclpy.init()
    node = AudioSaver()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    rclpy.shutdown()

if __name__ == "__main__":
    main()
