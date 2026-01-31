from transformers import AutoTokenizer, AutoModelForSpeechSeq2Seq, AutoProcessor
# Parler TTS removed
import torch
import soundfile as sf
import os
from google.cloud import texttospeech

class AudioService:
    def __init__(self):
        # Improved device detection for macOS support
        if torch.cuda.is_available():
            self.device = "cuda:0"
            self.supports_fp16 = True
        elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            # Apple Silicon Mac with Metal Performance Shaders
            self.device = "mps"
            self.supports_fp16 = False  # MPS doesn't support fp16 in Whisper well
        else:
            self.device = "cpu"
            self.supports_fp16 = False
        
        print(f"Device selected: {self.device} (fp16 support: {self.supports_fp16})")
        self.models_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "models_data")
        self.stt_path = os.path.join(self.models_dir, "whisper-small")
        
        # Setup Google Cloud Credentials
        # Use the known path if environment variable is not set
        if "GOOGLE_APPLICATION_CREDENTIALS" not in os.environ:
            known_key_path = "/Users/adityajadhav/Drishtii/DrishtiKosh/backend/secrets/gigshield-0a6ad93e326a.json"
            if os.path.exists(known_key_path):
                os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = known_key_path
                print(f"✅ Set GCP Credentials from: {known_key_path}")
            else:
                print("⚠️  GCP Credentials not found. TTS will fail.")

        # Initialize GCP TTS Client
        try:
            self.tts_client = texttospeech.TextToSpeechClient()
            print("✅ Google Cloud TTS Client Initialized")
        except Exception as e:
            print(f"❌ Failed to initialize Google Cloud TTS: {e}")
            self.tts_client = None

        # Vernacular Voice Mappings (best available Indian voices)
        self.VOICE_MAPPING = {
            'en': 'en-IN-Wavenet-D',    # Female
            'hi': 'hi-IN-Neural2-A',    # Female
            'mr': 'mr-IN-Wavenet-A',    # Female
            'bn': 'bn-IN-Wavenet-A',    # Female
            'gu': 'gu-IN-Wavenet-A',    # Female
            'kn': 'kn-IN-Wavenet-A',    # Female
            'ml': 'ml-IN-Wavenet-A',    # Female
            'pa': 'pa-IN-Wavenet-A',    # Female
            'ta': 'ta-IN-Wavenet-A',    # Female
            'te': 'te-IN-Standard-A',   # Female (Neural not always avail)
            'or': 'or-IN-Standard-A',   # Female
            'as': 'bn-IN-Wavenet-A',    # Fallback to Bengali
        }

        # Lazy load STT (Whisper - Transformers Implementation)
        self.stt_model_loaded = False
        self.stt_pipeline = None

        
        # EXPLICIT LANGUAGE SUPPORT - Only these 12 languages are targeted
        self.SUPPORTED_LANGUAGES = {
            'hi': {'name': 'Hindi', 'script': 'Devanagari', 'font_hint': 'Mukta'},
            'en': {'name': 'English', 'script': 'Latin', 'font_hint': 'Inter'},
            'bn': {'name': 'Bengali', 'script': 'Bengali', 'font_hint': 'Hind Siliguri'},
            'ta': {'name': 'Tamil', 'script': 'Tamil', 'font_hint': 'Mukta Malar'},
            'te': {'name': 'Telugu', 'script': 'Telugu', 'font_hint': 'Mandali'},
            'kn': {'name': 'Kannada', 'script': 'Kannada', 'font_hint': 'Nunc'},
            'ml': {'name': 'Malayalam', 'script': 'Malayalam', 'font_hint': 'Manjari'},
            'mr': {'name': 'Marathi', 'script': 'Devanagari', 'font_hint': 'Mukta'},
            'gu': {'name': 'Gujarati', 'script': 'Gujarati', 'font_hint': 'Mukta Vaani'},
            'pa': {'name': 'Punjabi', 'script': 'Gurmukhi', 'font_hint': 'Mukta Mahee'},
            'as': {'name': 'Assamese', 'script': 'Bengali', 'font_hint': 'Hind Siliguri'},
            'or': {'name': 'Odia', 'script': 'Odia', 'font_hint': 'Baloo 2'},
        }
        
        self.LANGUAGE_CODES = list(self.SUPPORTED_LANGUAGES.keys())

    async def text_to_speech(self, text: str, language_code: str = 'en', user_id: str = None, db_session = None):
        """Generate speech using Google Cloud TTS"""
        if not self.tts_client:
            print("ERROR: GCP TTS Client not available")
            return None
        
        print(f"DEBUG: TTS - Starting GCP generation for: '{text[:30]}...' (lang: {language_code})")
        
        try:
            import io
            
            # Select voice based on language code or default to Hindi/English
            voice_name = self.VOICE_MAPPING.get(language_code, 'en-IN-Wavenet-D')
            
            # Parse language code from voice name (e.g. "en-IN")
            lang_entry = "-".join(voice_name.split("-")[:2])

            input_text = texttospeech.SynthesisInput(text=text)

            voice = texttospeech.VoiceSelectionParams(
                language_code=lang_entry,
                name=voice_name
            )

            # Get interest-based speaking rate
            speaking_rate = 1.0  # Default
            if user_id and db_session:
                try:
                    from app.core.utils import get_tts_rate_for_interest
                    speaking_rate = get_tts_rate_for_interest(user_id, db_session)
                    print(f"DEBUG: Using interest-based TTS rate: {speaking_rate}")
                except Exception as e:
                    print(f"DEBUG: Could not fetch interest rate, using default: {e}")

            # Optimizing audio config for natural speed and quality
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.LINEAR16, # Return WAV-ready bytes
                speaking_rate=speaking_rate,  # Interest-based rate
                pitch=0.0
            )

            response = self.tts_client.synthesize_speech(
                input=input_text, voice=voice, audio_config=audio_config
            )

            # Return BytesIO buffer
            buffer = io.BytesIO(response.audio_content)
            buffer.seek(0)
            
            print(f"DEBUG: TTS - GCP generation complete, size: {len(response.audio_content)} bytes")
            return buffer

        except Exception as e:
            print(f"ERROR: GCP TTS generation failed: {e}")
            import traceback
            traceback.print_exc()
            return None

    async def speech_to_text(self, audio_bytes: bytes, language_hint: str = None):
        """Transcribe audio with automatic language detection and multilingual support"""
        
        # Lazy load the STT model if not already loaded
        if not self.stt_model_loaded:
            if os.path.exists(self.stt_path):
                try:
                    from transformers import pipeline
                    print(f"Lazy loading Whisper Model from: {self.stt_path}...")
                    
                    pipe_device = -1
                    if self.device == "cuda:0":
                        pipe_device = 0
                    elif self.device == "mps":
                        pipe_device = "mps"
                    
                    self.stt_pipeline = pipeline(
                        "automatic-speech-recognition",
                        model=self.stt_path,
                        tokenizer=self.stt_path,
                        device=pipe_device,
                        torch_dtype=torch.float16 if self.supports_fp16 else torch.float32
                    )
                    self.stt_model_loaded = True
                    print("✅ STT Model loaded successfully.")
                except Exception as e:
                    print(f"❌ Failed to lazy load Whisper model: {e}")
                    return {"text": "STT Model failed to load", "language": "unknown", "error": str(e)}
            else:
                print(f"❌ CRITICAL: Whisper model path not found at: {self.stt_path}")
                return {"text": "STT Model not found", "language": "unknown"}
        
        import io
        import soundfile as sf
        import numpy as np
        import tempfile
        
        print(f"DEBUG: Received audio bytes: {len(audio_bytes)} bytes")
        
        temp_path = None
        try:
            # Try to detect if this is WebM format (browsers often record in WebM)
            is_webm = audio_bytes[:4] == b'\x1a\x45\xdf\xa3'
            
            # Convert to WAV format and save to temp file
            if is_webm:
                print("DEBUG: Detected WebM format, converting to WAV...")
                try:
                    from pydub import AudioSegment
                    audio = AudioSegment.from_file(io.BytesIO(audio_bytes), format="webm")
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
                        audio.export(temp_audio.name, format="wav")
                        temp_path = temp_audio.name
                except Exception as conv_error:
                    print(f"DEBUG: WebM conversion failed: {conv_error}")
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
                        temp_audio.write(audio_bytes)
                        temp_path = temp_audio.name
            else:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
                    temp_audio.write(audio_bytes)
                    temp_path = temp_audio.name
            
            # WHISPER TRANSCRIBE
            print("DEBUG: Starting Whisper transcription...")
            
            # Use the transformers pipeline
            # generate_kwargs can be used for beam search etc.
            result = self.stt_pipeline(
                temp_path,
                generate_kwargs={"language": language_hint} if language_hint else None
            )
            
            transcription = result["text"].strip()
            
            # Transformers pipeline simple output doesn't always include language
            # We will use the hint or default to unknown if not returned
            # Some advanced usage returns chunks which might have language
            detected_language = language_hint if language_hint else "en" # Fallback
            
            print(f"DEBUG: Transcription result: '{transcription}'")
            print(f"DEBUG: Language used: {detected_language}")
            
            return {
                "text": transcription,
                "language": detected_language,
                "language_name": self.SUPPORTED_LANGUAGES.get(detected_language, {}).get('name', detected_language.title()),
                "script": self.SUPPORTED_LANGUAGES.get(detected_language, {}).get('script', 'Unknown'),
                "font_hint": self.SUPPORTED_LANGUAGES.get(detected_language, {}).get('font_hint', 'Roboto')
            }
            
        except Exception as e:
            print(f"STT Error: {e}")
            import traceback
            traceback.print_exc()
            return {"text": "Error transcribing audio", "language": "unknown", "error": str(e)}
        finally:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except Exception:
                    pass

audio_service = AudioService()