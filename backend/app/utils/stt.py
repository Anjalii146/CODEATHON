import whisper
import tempfile
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav

model = whisper.load_model("small")

def listen(seconds=5):
    print("Listening...")
    fs = 16000
    audio = sd.rec(int(seconds * fs), samplerate=fs, channels=1)
    sd.wait()

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        wav.write(f.name, fs, audio)

        result = model.transcribe(f.name)
        print("[STT]", result["text"])
        return result["text"]
