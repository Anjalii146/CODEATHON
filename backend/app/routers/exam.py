from fastapi import APIRouter, File, UploadFile, HTTPException
from typing import List
from app.services.exam_parser import exam_parser
from app.schemas.exam import Exam

router = APIRouter()

@router.post("/upload", response_model=Exam)
async def upload_exam_paper(file: UploadFile = File(...)):
    """
    Uploads a question paper (PDF, DOCX, TXT) and parses it into structured JSON.
    """
    allowed_types = ["application/pdf", "text/plain", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]
    
    # Basic mime type check (optional, can be bypassed)
    # if file.content_type not in allowed_types:
    #     raise HTTPException(status_code=400, detail="Invalid file type. Only PDF, DOCX, and TXT are supported.")
    
    try:
        content = await file.read()
        exam = exam_parser.parse_file_content(file.filename, content)
        return exam
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@router.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    """
    Transcribes audio file to text using backend Whisper model.
    Used as fallback for browsers without SpeechRecognition.
    """
    from app.services.audio import audio_service
    
    try:
        content = await file.read()
        # Hint english for exam commands
        result = await audio_service.speech_to_text(content, language_hint="en")
        
        text = ""
        if isinstance(result, dict):
            text = result.get("text", "")
        else:
            text = str(result)
            
        return {"text": text}
    except Exception as e:
        print(f"Transcription error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
