import google.generativeai as genai
from app.core.config import settings
import base64
import logging
import os

logger = logging.getLogger(__name__)

class VertexService:
    def __init__(self):
        try:
            if settings.GEMINI_API_KEY:
                genai.configure(api_key=settings.GEMINI_API_KEY)
                self.model = genai.GenerativeModel('gemini-1.5-flash')
                self.vision_model = genai.GenerativeModel('gemini-1.5-flash')
                logger.info("Gemini API initialized successfully.")
            else:
                logger.warning("GEMINI_API_KEY not found. AI features will be disabled.")
                self.model = None
                self.vision_model = None

        except Exception as e:
            logger.error(f"Failed to initialize Gemini API: {e}")
            self.model = None
            self.vision_model = None

    async def generate_text(self, prompt: str, video_url: str = None, files: list = None):
        if not self.model:
            return "Gemini API not initialized."
        try:
            contents = [prompt]
            
            if files:
                for file_info in files:
                    uri = file_info.get("uri")
                    mime = file_info.get("mime_type", "")
                    
                    if uri and os.path.exists(uri): # Check if local file
                        try:
                             with open(uri, "rb") as f:
                                 file_data = f.read()
                             
                             contents.append({
                                 "mime_type": mime,
                                 "data": file_data
                             })
                        except Exception as e:
                            logger.error(f"Error reading file {uri}: {e}")
            
            # Handle Video URL (Text-only analysis context or internal knowledge)
            if video_url:
                contents[0] += f"\n\n[Context Video: {video_url}]"

            response = self.model.generate_content(contents)
            return response.text
        except Exception as e:
            logger.error(f"Error generating text: {e}")
            return f"Error generating response: {str(e)}"

    async def analyze_image(self, image_bytes: bytes, prompt: str = "Describe this image."):
        if not self.vision_model:
            return "Vision capabilities unavailable."
        try:
            image_blob = {
                'mime_type': 'image/jpeg',
                'data': image_bytes
            }
            
            response = self.vision_model.generate_content([prompt, image_blob])
            return response.text
        except Exception as e:
            logger.error(f"Error analyzing image: {e}")
            return f"Error analyzing image: {str(e)}"

    # --- Mocks/Placeholders for Imagen & Veo (Not in standard Gemini API yet) ---
    async def generate_image(self, prompt: str):
        # Gemini API standard does not support image generation (Imagen) yet.
        return None

    async def generate_image_base64(self, prompt: str):
        # Gemini API standard does not support image generation (Imagen) yet.
        return None

    async def generate_video(self, prompt: str):
        # Veo is not available in standard Gemini API.
        return None

    async def analyze_video(self, video_url: str, prompt: str):
        """
        Analyze video content using Gemini.
        """
        if not self.model:
            return "Gemini API not initialized."
        try:
            # Pass URL in prompt
            final_prompt = f"VIDEO URL: {video_url}\n\n{prompt}\n\n(Analyze based on the URL context and your knowledge)"
            response = self.model.generate_content(final_prompt)
            return response.text
        except Exception as e:
            logger.error(f"Error analyzing video: {e}")
            return f"Error analyzing video: {str(e)}"

vertex_service = VertexService()
