from typing import Dict, List, Optional
from app.exam.data import MOCK_QUESTIONS

class ExamSession:
    def __init__(self):
        self.questions = MOCK_QUESTIONS
        self.total_questions = len(self.questions)
        self.current_index = 0
        self.answers: Dict[int, str] = {}
        self.is_active = False

    def start_exam(self):
        self.is_active = True
        self.current_index = 0
        self.answers = {}
        return "Exam started. I will read the instructions now."

    def get_current_question(self) -> Optional[Dict]:
        if 0 <= self.current_index < self.total_questions:
            return self.questions[self.current_index]
        return None

    def submit_answer(self, option: str) -> str:
        if not self.is_active:
            return "Exam is not active."
        
        option = option.upper()
        if option not in ["A", "B", "C", "D"]:
            return "Invalid option. Please say A, B, C, or D."
        
        question = self.get_current_question()
        if question:
            self.answers[question["id"]] = option
            return f"You selected option {option}."
        return "Error getting question."

    def next_question(self):
        if self.current_index < self.total_questions - 1:
            self.current_index += 1
            return True
        return False

    def prev_question(self):
        if self.current_index > 0:
            self.current_index -= 1
            return True
        return False

    def skip_question(self):
        # Simply move next without recording an answer (or keep previous if any)
        # Note: logic can be adjusted to explicitly mark as skipped if needed
        return self.next_question()

    def end_exam(self):
        self.is_active = False
        score = self.calculate_score()
        return f"Exam finished. You answered {len(self.answers)} out of {self.total_questions} questions. Your score is {score}."

    def calculate_score(self):
        score = 0
        for q in self.questions:
            q_id = q["id"]
            if q_id in self.answers:
                if self.answers[q_id] == q["answer"]:
                    score += 1
        return score
