import sounddevice as sd
import numpy as np
import wave
import threading
import queue
import sys


def record_audio(filename="my_recording.wav", sample_rate=16000):
    print("Нажмите ENTER чтобы начать запись")
    input()

    print("🎙️ Запись... Нажмите ENTER чтобы остановить")

    audio_queue = queue.Queue()
    stop_event = threading.Event()

    def callback(indata, frames, time_info, status):
        if status:
            print(f"⚠️ Audio status: {status}")
        audio_queue.put(indata.copy())

    def wait_for_enter():
        sys.stdin.readline()
        stop_event.set()

    stream = sd.InputStream(
        samplerate=sample_rate,
        channels=1,
        dtype="float32",
        callback=callback
    )

    stream.start()

    listener = threading.Thread(target=wait_for_enter, daemon=True)
    listener.start()
    stop_event.wait()

    stream.stop()
    stream.close()

    print("⏹️ Запись остановлена")

    frames = []
    while not audio_queue.empty():
        frames.append(audio_queue.get())

    if not frames:
        print("❌ Аудио не записано")
        return None

    audio = np.concatenate(frames, axis=0)
    audio_int16 = np.int16(audio * 32767)

    with wave.open(filename, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(audio_int16.tobytes())

    return filename
