import queue, json, sounddevice as sd
from vosk import Model, KaldiRecognizer
import time

model = Model("vosk-model")
recognizer = KaldiRecognizer(model, 16000)

audio_queue = queue.Queue(maxsize=20)

def callback(indata, frames, time_info, status):
    if not audio_queue.full():
        audio_queue.put(bytes(indata))

def listen_instant(timeout=8):
    recognizer.Reset()
    start = time.time()

    with sd.RawInputStream(
        samplerate=16000,
        blocksize=2000,   # smaller buffer = faster detection
        dtype="int16",
        channels=1,
        callback=callback
    ):
        while time.time() - start < timeout:
            try:
                data = audio_queue.get(timeout=0.5)
            except queue.Empty:
                continue

            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                text = result.get("text", "").strip().lower()

                if text:
                    return text

    return ""
