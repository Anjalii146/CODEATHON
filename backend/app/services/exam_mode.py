# backend/app/services/exam_mode.py

from app.utils.tts import speak
from app.utils.stt import listen
import time

# -------------------------
# Sample Questions (MCQ)
# Later this can come from DB
# -------------------------
QUESTIONS = [
    {
        "id": 1,
        "question": "What is the capital of India?",
        "options": {
            "A": "Delhi",
            "B": "Mumbai",
            "C": "Kolkata",
            "D": "Chennai"
        }
    },
    {
        "id": 2,
        "question": "Which planet is known as the Red Planet?",
        "options": {
            "A": "Earth",
            "B": "Mars",
            "C": "Jupiter",
            "D": "Venus"
        }
    }
]

answers = {}

# -------------------------
# Helper functions
# -------------------------
def read_question(q):
    speak(f"Question {q['id']}")
    speak(q["question"])
    time.sleep(0.5)

    for key, value in q["options"].items():
        speak(f"Option {key}. {value}")
        time.sleep(0.3)

def get_answer():
    speak("Please say your answer. For example, Option A.")
    text = listen(5).lower()

    if "option a" in text or "a" == text.strip():
        return "A"
    if "option b" in text or "b" == text.strip():
        return "B"
    if "option c" in text or "c" == text.strip():
        return "C"
    if "option d" in text or "d" == text.strip():
        return "D"

    return None

def confirm_answer(option, value):
    speak(f"You selected Option {option}, {value}.")
    speak("Say confirm to save, or repeat to hear the question again.")
    response = listen(4).lower()

    if "confirm" in response:
        return True
    return False

# -------------------------
# Exam Loop
# -------------------------
def start_exam():
    speak("Exam mode started.")
    speak("Answer only by saying option A, B, C, or D.")
    time.sleep(1)

    for q in QUESTIONS:
        while True:
            read_question(q)
            option = get_answer()

            if option is None:
                speak("I did not understand. Let us try again.")
                continue

            value = q["options"][option]
            if confirm_answer(option, value):
                answers[q["id"]] = option
                speak("Answer saved. Moving to next question.")
                time.sleep(1)
                break
            else:
                speak("Repeating the question.")

    speak("You have completed the exam.")
    speak("Thank you.")

    print("FINAL ANSWERS:", answers)


if __name__ == "__main__":
    start_exam()
