import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt8MultiArray
import numpy as np
import whisper
import subprocess
import wave
import requests
import os
import uuid
import torch
import soundfile as sf
import scipy.signal
import json

# ================== Config ==================
OLLAMA_URL = "http://localhost:11434/api/chat"
VOICE_MODEL = "/home/pablo/Sistema/llm/es_ES-davefx-medium.onnx"
TEXT_MODEL = "llama3"   # 🔹 volvemos a LLaMA3


class AudioLLMBridge(Node):
    def __init__(self):
        super().__init__('audio_llm_bridge')

        # ROS2 subs/pubs
        self.sub = self.create_subscription(
            UInt8MultiArray, '/audio/recorded', self.cb_audio, 10)
        self.pub = self.create_publisher(
            UInt8MultiArray, '/audio/file', 10)

        # ====== Inicializar Whisper ======
        device = "cuda" if torch.cuda.is_available() else "cpu"
        self.get_logger().info(f"📦 Cargando Whisper en {device}...")
        self.whisper_model = whisper.load_model("small", device=device)

        # ====== Historial de conversación ======
        self.history = [
            {"role": "system", "content": "Eres un asistente que responde en español con claridad y naturalidad. Recuerda datos que el usuario te diga mientras dure la conversación."}
        ]

        self.get_logger().info("🧠 Audio→Texto→LLM→Voz listo (esperando en /audio/recorded)")

    def cb_audio(self, msg):
        self.get_logger().info(f"📥 Recibido audio ({len(msg.data)} bytes) desde Jetson")

        # ====== Guardar el audio como WAV temporal ======
        tmp_in = f"input_{uuid.uuid4().hex[:8]}.wav"
        with wave.open(tmp_in, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(48000)  # Nano graba a 48 kHz
            wf.writeframes(bytes(msg.data))

        # ====== Paso 1: Transcripción con Whisper ======
        try:
            self.get_logger().info("🎙 Transcribiendo con Whisper...")
            result = self.whisper_model.transcribe(
                tmp_in,
                language="es",
                fp16=torch.cuda.is_available()
            )
            text_in = result.get("text", "").strip()
        except Exception as e:
            self.get_logger().error(f"❌ Error transcribiendo: {e}")
            text_in = ""

        self.get_logger().info(f"🗣 Texto detectado: {text_in}")

        # ====== Paso 2: LLM con historial ======
        text_out = ""
        try:
            # Agregamos lo que dijo el usuario al historial
            self.history.append({"role": "user", "content": text_in or "Hola"})

            payload = {
                "model": TEXT_MODEL,
                "messages": self.history
            }
            resp = requests.post(OLLAMA_URL, json=payload, timeout=120)
            resp.raise_for_status()

            parts = []
            for line in resp.text.splitlines():
                if not line.strip():
                    continue
                try:
                    data = json.loads(line)
                    if "message" in data:
                        parts.append(data["message"]["content"])
                except json.JSONDecodeError:
                    continue

            text_out = "".join(parts).strip()

            # 🔹 Guardamos también la respuesta en el historial
            self.history.append({"role": "assistant", "content": text_out})

        except Exception as e:
            self.get_logger().error(f"❌ Error con LLM: {e}")
            text_out = "⚠️ No se pudo obtener respuesta del modelo."

        self.get_logger().info(f"🤖 Respuesta LLM: {text_out}")

        # ====== Paso 3: TTS con Piper ======
        tmp_out = f"resp_{uuid.uuid4().hex[:8]}.wav"
        try:
            if not text_out.strip():
                text_out = "No entendí lo que dijiste."

            cmd = [
                "piper",
                "--model", VOICE_MODEL,
                "--output-file", tmp_out,
                "--length-scale", "1.2",
                "--noise-scale", "0.33",
                "--noise-w", "0.5"
            ]
            subprocess.run(cmd, input=text_out, text=True, check=True)

            audio, sr = sf.read(tmp_out, dtype="int16")
            self.get_logger().info(f"🎶 Piper generó audio a {sr} Hz")

            target_sr = 48000
            if sr != target_sr:
                audio = scipy.signal.resample_poly(audio, target_sr, sr)
                audio = np.asarray(audio, dtype=np.int16)
                sr = target_sr
                self.get_logger().info(f"🔄 Reescalado de voz a {sr} Hz")

            with wave.open(tmp_out, "wb") as wf:
                wf.setnchannels(1 if audio.ndim == 1 else audio.shape[1])
                wf.setsampwidth(2)
                wf.setframerate(sr)
                wf.writeframes(audio.tobytes())

        except Exception as e:
            self.get_logger().error(f"⚠️ Error en Piper: {e}")
            return

        # ====== Paso 4: Publicar audio a Jetson ======
        try:
            with open(tmp_out, "rb") as f:
                data = f.read()

            msg_out = UInt8MultiArray()
            msg_out.data = list(data)
            self.pub.publish(msg_out)
            self.get_logger().info(f"📤 Audio enviado a Jetson ({len(data)} bytes)")
        except Exception as e:
            self.get_logger().error(f"⚠️ Error leyendo WAV generado: {e}")

        # ====== Limpieza ======
        try:
            os.remove(tmp_in)
            os.remove(tmp_out)
        except Exception:
            pass


def main():
    rclpy.init()
    node = AudioLLMBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    rclpy.shutdown()


if __name__ == "__main__":
    main()
