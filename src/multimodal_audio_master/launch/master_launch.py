from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # Nodo que recibe audio de Jetson, transcribe con Whisper,
        # consulta a la LLM y devuelve audio sintetizado con Piper
        Node(
            package="multimodal_audio_master",
            executable="audio_llm_bridge",
            name="audio_llm_bridge",
            output="screen"
        ),
    ])
