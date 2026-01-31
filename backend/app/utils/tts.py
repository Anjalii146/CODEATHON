import pyttsx3

_engine = pyttsx3.init()
_engine.setProperty("rate", 170)  # speech speed
_engine.setProperty("volume", 1.0)

def speak(text: str):
    """
    Offline Text-to-Speech
    """
    if not text:
        return
    _engine.say(text)
    _engine.runAndWait()
