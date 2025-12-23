import subprocess
import os
import wave


def transcribe_audio(audio_file="my_recording.wav"):

    WHISPER_BIN = "/Users/vladsudoplatov/VsCODE Project/PP_5/whisper.cpp/build/bin/whisper-cli"
    MODEL = "/Users/vladsudoplatov/VsCODE Project/PP_5/whisper.cpp/models/ggml-small.en.bin"

    cmd = [
        str(WHISPER_BIN),
        "-m", str(MODEL),
        "-f", audio_file,
        "-l", "en",
        "--temperature", "0.8",
        "-nt",
    ]

    print("🎧 Транскрибирую аудио...")

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if os.path.exists("output.txt"):
            with open("output.txt", "r", encoding="utf-8") as f:
                text = f.read().strip()
            
            os.remove("output.txt")
            
            return text
        else:
            lines = result.stdout.split('\n')
            text_lines = []
            for line in lines:
                if (line.strip() and 
                    not line.startswith('[') and 
                    not '-->' in line and
                    not line.startswith('whisper_') and
                    not line.startswith('ggml_') and
                    not line.startswith('system_info:') and
                    not line.startswith('main:')):
                    text_lines.append(line.strip())
            
            text = ' '.join(text_lines)
            return text if text.strip() else None
            
    except Exception as e:
        print(f"Ошибка: {e}")
        return None


def check_audio_quality(audio_file="my_recording.wav"):
    """Проверка качества аудиофайла"""
    try:
        with wave.open(audio_file, 'rb') as wav_file:
            frames = wav_file.getnframes()
            rate = wav_file.getframerate()
            duration = frames / float(rate)
            
            print(f"   Длительность: {duration:.2f} секунд")
            

            if duration < 5:
                print("   ⚠️  Слишком короткая запись (< 2 секунд)")
            elif duration > 80:
                print("   ⚠️  Длинная запись, обработка займет время")
            else:
                print("   ✅ Длительность оптимальная")
                
            if rate < 16000:
                print("   ⚠️  Низкая частота дискретизации (< 16kHz)")
            else:
                print("   ✅ Частота дискретизации хорошая")

                
    except Exception as e:
        print(f"❌ Ошибка анализа аудио: {e}")