from pydantic import BaseModel
from typing import List, Dict, Optional

class QuestionOption(BaseModel):
    key: str
    text: str

class Question(BaseModel):
    id: int
    text: str
    options: Dict[str, str]
    correct_answer: Optional[str] = None

class Exam(BaseModel):
    title: str
    questions: List[Question]
    total_questions: int

class ExamCreate(BaseModel):
    title: str
    content: str  # Raw text content if typed manually
