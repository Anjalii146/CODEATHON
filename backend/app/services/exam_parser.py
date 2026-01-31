import re
import io
from typing import List, Dict, Optional
from app.schemas.exam import Question, Exam
# These imports will be used when we handle file uploads directly
# import docx
# from pypdf import PdfReader

class ExamParser:
    def parse_text(self, text: str) -> List[Question]:
        """
        Parses raw text into a list of Questions.
        Assumes format:
        1. Question text?
        a) Option 1
        b) Option 2
        ...
        """
        if not text:
             return []

        # Pre-process: Handle inline options like "(a) Option A (b) Option B"
        # We look for patterns like "(a)", "a)", "a." preceded by space or newline
        # and insert a newline before them to ensure they appear on separate lines.
        
        # Pattern: space followed by (a-d) or a-d followed by . or )
        # We replace with \n\1 to force a line break
        
        # Regex to find inline options: (?:\s|^)(\([a-dA-D]\)|[a-dA-D][\.\)])
        # We capture the option marker to preserve it.
        # Note: We need to be careful not to break words, so we ensure whitespace check.
        
        # Insert newline before (a), (b), (c), (d)
        text = re.sub(r'(\s)(\([a-dA-D]\)|[a-dA-D][\.\)])', r'\n\2', text)

        questions = []
        lines = text.split('\n')
        current_q = None
        current_options = {}
        q_id = 1

        # Regex patterns
        # Matches: "1. Question", "1) Question", "Q1. Question"
        q_start_pattern = re.compile(r'^(?:Q\d+|^\d+)[\.\)]\s*(.+)', re.IGNORECASE)
        
        # Matches: "(a) Option", "a) Option", "a. Option", "A. Option"
        option_pattern = re.compile(r'^(\([a-dA-D]\)|[a-dA-D][\.\)])\s*(.+)')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check for new question
            q_match = q_start_pattern.match(line)
            if q_match:
                # Save previous question if exists
                if current_q:
                    questions.append(Question(
                        id=q_id,
                        text=current_q,
                        options=current_options
                    ))
                    q_id += 1
                    current_options = {}
                
                current_q = q_match.group(1)
                continue
            
            # Check for option
            opt_match = option_pattern.match(line)
            if opt_match and current_q:
                # Normalize key: "(a)" -> "A", "a)" -> "A"
                raw_key = opt_match.group(1)
                key_char = re.search(r'[a-dA-D]', raw_key).group(0).upper()
                
                val = opt_match.group(2)
                current_options[key_char] = val
                continue
            
            # Append to current question text if not a new Q or Option
            if current_q and not current_options:
                current_q += " " + line

        # Add last question
        if current_q:
             questions.append(Question(
                id=q_id,
                text=current_q,
                options=current_options
            ))
            
        return questions

    def parse_file_content(self, filename: str, content: bytes) -> Exam:
        text = ""
        if filename.endswith(".txt"):
            text = content.decode("utf-8")
        elif filename.endswith(".pdf"):
            import pypdf
            reader = pypdf.PdfReader(io.BytesIO(content))
            for page in reader.pages:
                text += page.extract_text() + "\n"
        elif filename.endswith(".docx"):
            import docx
            doc = docx.Document(io.BytesIO(content))
            text = "\n".join([p.text for p in doc.paragraphs])
        
        questions = self.parse_text(text)
        return Exam(title=filename, questions=questions, total_questions=len(questions))

exam_parser = ExamParser()
