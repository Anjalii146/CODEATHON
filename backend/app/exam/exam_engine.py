
from app.exam.exam_session import ExamSession
import time
import threading
import sys

# Try imports for Voice (Offline/Online)
try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

try:
    import speech_recognition as sr
    STT_AVAILABLE = True
except ImportError:
    STT_AVAILABLE = False

class ExamEngine:
    def __init__(self):
        self.session = ExamSession()
        self.tts_engine = None
        if TTS_AVAILABLE:
            try:
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty('rate', 150) # Slow down a bit for clarity
            except Exception as e:
                print(f"TTS Init failed: {e}")
        
        if STT_AVAILABLE:
            try:
                self.recognizer = sr.Recognizer()
                self.mic = sr.Microphone()
            except Exception as e:
                print(f"STT Init failed (Microphone issue?): {e}")
                self.mic = None
        else:
            self.recognizer = None
            self.mic = None

    def speak(self, text):
        """Outputs text via TTS and prints to console for debugging."""
        print(f"[System]: {text}")
        if self.tts_engine:
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                print(f"TTS Error: {e}")

    def listen_command(self):
        """
        Listens for voice command with fallback to keyboard input.
        Returns the recognized text string.
        """
        command = None
        
        # Priority 1: Voice (if available)
        if STT_AVAILABLE and self.mic:
            print("\n[🎙️ Listening...] (Speak now or press Ctrl+C for keyboard)")
            try:
                with self.mic as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    try:
                        audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=3)
                        command = self.recognizer.recognize_google(audio)
                        print(f"[User Voice]: {command}")
                        return command
                    except sr.WaitTimeoutError:
                        self.speak("I didn't hear anything.")
                    except sr.UnknownValueError:
                        self.speak("I could not understand. Please repeat.")
                    except sr.RequestError:
                        self.speak("Voice service unavailable.")
            except Exception as e:
                print(f"microphone error: {e}")
        
        # Priority 2: Keyboard Fallback
        print("\n[⌨️ input]: ", end="")
        try:
            command = input()
            return command
        except EOFError:
            return "quit"

    def parse_intent(self, text):
        """Maps natural language or keys to specific intents."""
        if not text:
            return None
        
        text = text.lower().strip()
        
        # Options
        if text in ['a', 'option a', 'select a', 'choose a']: return 'A'
        if text in ['b', 'option b', 'select b', 'choose b']: return 'B'
        if text in ['c', 'option c', 'select c', 'choose c']: return 'C'
        if text in ['d', 'option d', 'select d', 'choose d']: return 'D'
        
        # Navigation
        if 'next' in text or text == 'n': return 'NEXT'
        if 'skip' in text or text == 's': return 'SKIP'
        if 'repeat' in text or text == 'r': return 'REPEAT'
        if 'quit' in text or 'end' in text or 'stop' in text or text == 'q': return 'QUIT'
        if 'submit' in text: return 'SUBMIT' 

        return None

    def run_exam(self):
        self.speak("Welcome to the Exam Mode.")
        self.speak(self.session.start_exam())
        self.speak("You can say Answer A, Next, Repeat, or Quit. using keyboard keys A, B, C, D, N, R, Q is also supported.")

        while self.session.is_active:
            question = self.session.get_current_question()
            if not question:
                break
            
            # Read Question
            q_text = f"Question {question['id']}: {question['question']}"
            q_opts = f"Option A: {question['options']['A']}. Option B: {question['options']['B']}. Option C: {question['options']['C']}. Option D: {question['options']['D']}."
            
            self.speak(q_text)
            self.speak(q_opts)

            # Wait for valid input
            waiting_for_answer = True
            while waiting_for_answer:
                user_input = self.listen_command()
                intent = self.parse_intent(user_input)

                if intent in ['A', 'B', 'C', 'D']:
                    confirm = self.session.submit_answer(intent)
                    self.speak(confirm)
                    self.speak("Say Next to continue.")
                    # Do not break waiting_for_answer, so we wait for NEXT or Change answer.
                    
                elif intent == 'NEXT':
                    if self.session.next_question():
                        waiting_for_answer = False
                    else:
                        self.speak("This is the last question. Say 'End Exam' to finish.")
                
                elif intent == 'SKIP':
                    if self.session.skip_question():
                        self.speak("Skipping question.")
                        waiting_for_answer = False
                    else:
                        self.speak("This is the last question.")

                elif intent == 'REPEAT':
                    self.speak(q_text)
                    self.speak(q_opts)

                elif intent == 'QUIT':
                    result = self.session.end_exam()
                    self.speak(result)
                    return
                
                else:
                    self.speak("I didn't catch that. Please say an option or navigation command.")

        # End of questions
        if self.session.is_active:
             self.speak("You have reached the end of the questions.")
             result = self.session.end_exam()
             self.speak(result)

if __name__ == "__main__":
    engine = ExamEngine()
    engine.run_exam()
