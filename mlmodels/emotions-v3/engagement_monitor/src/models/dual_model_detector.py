"""
Main dual-model engagement detector.
Orchestrates both models and fusion logic.
"""

import torch
import numpy as np
from PIL import Image
import cv2

from src.models.model_loader import ModelLoader
from src.models.fusion_rules import FusionRules
from src.config.settings import Settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

class DualModelEngagementDetector:
    """
    Dual-model system for engagement state recognition.
    
    Combines:
    1. Educational model: Understand/Not Understand
    2. Emotion model: 8 basic emotions from AffectNet
    
    Applies fusion rules to output 4 engagement states.
    """
    
    def __init__(self):
        logger.info("Initializing Dual-Model Engagement Detector")
        
        # Determine device
        self.device = ModelLoader.get_device()
        logger.info(f"Using device: {self.device}")
        
        # Load models
        logger.info("Loading pre-trained models...")
        self.model_edu, self.processor_edu = ModelLoader.load_educational_model(self.device)
        self.model_emotion, self.processor_emotion = ModelLoader.load_emotion_model(self.device)
        
        # Initialize fusion module
        self.fusion = FusionRules()
        
        # Warm up models with dummy input (optimizes M2 performance)
        self._warmup()
        
        logger.info("✅ Dual-Model Detector initialized successfully")
    
    def _warmup(self):
        """
        Warm up models with dummy input.
        First inference is slow due to graph compilation on M2.
        """
        logger.info("Warming up models...")
        dummy_image = Image.new('RGB', (224, 224), color='white')
        
        try:
            _ = self.predict(dummy_image, temporal_context=None)
            logger.info("✅ Models warmed up")
        except Exception as e:
            logger.warning(f"Warmup failed (non-critical): {e}")
    
    def _preprocess_face(self, face_image):
        """
        Convert face image to PIL format if needed.
        
        Args:
            face_image: numpy array (BGR) or PIL Image
            
        Returns:
            PIL.Image: RGB image
        """
        if isinstance(face_image, np.ndarray):
            # OpenCV uses BGR, convert to RGB
            if len(face_image.shape) == 3 and face_image.shape[2] == 3:
                face_rgb = cv2.cvtColor(face_image, cv2.COLOR_BGR2RGB)
            else:
                face_rgb = face_image
            return Image.fromarray(face_rgb)
        elif isinstance(face_image, Image.Image):
            return face_image.convert('RGB')
        else:
            raise ValueError(f"Unsupported image type: {type(face_image)}")
    
    @torch.no_grad()  # Disable gradient computation for inference
    def predict(self, face_image, temporal_context=None):
        """
        Predict engagement state from face image.
        
        Args:
            face_image: Face image (numpy array or PIL Image)
            temporal_context: Optional dict with temporal information
            
        Returns:
            dict: {
                'engagement_state': str,
                'confidence': float,
                'probabilities': dict,
                'understanding': str,
                'understanding_confidence': float,
                'emotion': str,
                'emotion_confidence': float
            }
        """
        # Preprocess
        face_pil = self._preprocess_face(face_image)
        
        # Model 1: Educational Understanding
        inputs_edu = self.processor_edu(face_pil, return_tensors="pt")
        inputs_edu = {k: v.to(self.device) for k, v in inputs_edu.items()}
        
        outputs_edu = self.model_edu(**inputs_edu)
        probs_edu = torch.softmax(outputs_edu.logits, dim=1)[0]
        
        # Assuming binary: [Not Understand, Understand]
        # (Check model config to verify order)
        understand_prob = probs_edu[1].item()
        not_understand_prob = probs_edu[0].item()
        understanding = "Understand" if understand_prob > not_understand_prob else "Not Understand"
        understanding_confidence = max(understand_prob, not_understand_prob)
        
        # Model 2: Emotional Valence
        inputs_emotion = self.processor_emotion(face_pil, return_tensors="pt")
        inputs_emotion = {k: v.to(self.device) for k, v in inputs_emotion.items()}
        
        outputs_emotion = self.model_emotion(**inputs_emotion)
        probs_emotion = torch.softmax(outputs_emotion.logits, dim=1)[0]
        
        emotion_idx = torch.argmax(probs_emotion).item()
        emotion = Settings.EMOTION_LABELS[emotion_idx]
        emotion_confidence = probs_emotion[emotion_idx].item()
        
        # Fusion: Combine both models
        engagement_state, state_probs = self.fusion.fuse_predictions(
            understanding=understanding,
            understand_prob=understanding_confidence,
            emotion=emotion,
            emotion_probs=probs_emotion,
            temporal_context=temporal_context
        )
        
        # Build result
        result = {
            'engagement_state': engagement_state,
            'confidence': max(state_probs.values()),
            'probabilities': state_probs,
            'understanding': understanding,
            'understanding_confidence': understanding_confidence,
            'emotion': emotion,
            'emotion_confidence': emotion_confidence,
            'raw_emotion_probs': {
                Settings.EMOTION_LABELS[i]: probs_emotion[i].item() 
                for i in range(min(len(Settings.EMOTION_LABELS), len(probs_emotion)))
            }
        }
        
        return result
