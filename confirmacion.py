import os
import shutil
import subprocess
import sys

# Texto a sintetizar
TEXTO = "Te escucharé durante los próximos cinco segundos."

# Modelo Piper (ajusta la ruta si es necesario)
VOZ_MODELO = os.path.expanduser("/home/pablo/Sistema/llm/es_ES-davefx-medium.onnx")

# Salidas
WAV_TMP = "te_escuchare_tmp.wav"   # se genera con el SR nativo del modelo (16/22.05/etc.)
WAV_OUT = "te_escuchare.wav"       # re-muestreado a 48 kHz

def main():
    # Verificar ffmpeg
    if not shutil.which("ffmpeg"):
        print("❌ No encuentro ffmpeg en PATH. Instalá con: sudo apt-get install -y ffmpeg")
        sys.exit(1)
    if not shutil.which("piper"):
        print("❌ No encuentro piper en PATH.")
        sys.exit(1)

    # 1) Generar audio con Piper (sin --output-rate)
    print(f"🔊 Generando audio temporal con Piper → {WAV_TMP}")
    cmd_piper = [
        "piper",
        "--model", VOZ_MODELO,
        "--output_file", WAV_TMP
    ]
    # Pasamos SOLO el texto por stdin (nada más)
    subprocess.run(cmd_piper, input=TEXTO.encode("utf-8"), check=True)

    if not os.path.exists(WAV_TMP):
        print("❌ Piper no generó el archivo temporal.")
        sys.exit(1)

    # 2) Re-muestrear a 48 kHz con ffmpeg
    print(f"🎚️  Re-muestreando a 48 kHz → {WAV_OUT}")
    cmd_ffmpeg = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", WAV_TMP,
        "-ar", "48000",
        WAV_OUT
    ]
    subprocess.run(cmd_ffmpeg, check=True)

    # 3) Limpieza
    try:
        os.remove(WAV_TMP)
    except OSError:
        pass

    if os.path.exists(WAV_OUT):
        print(f"✅ Audio final listo a 48 kHz: {WAV_OUT}")
    else:
        print("❌ Falló la generación del WAV final a 48 kHz.")
        sys.exit(1)

if __name__ == "__main__":
    main()

