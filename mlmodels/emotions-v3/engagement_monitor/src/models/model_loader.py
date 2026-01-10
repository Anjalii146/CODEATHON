"""
Handles loading and initialization of Hugging Face models.
Implements caching and device placement for M2 optimization.
"""

import torch
from transformers import AutoModelForImageClassification, AutoImageProcessor
from src.config.settings import Settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

class ModelLoader:
    """Manages model loading with caching and error handling"""
    
    @staticmethod
    def get_device():
        """Determine the best available device"""
        if Settings.DEVICE == 'mps' and torch.backends.mps.is_available():
            return torch.device('mps')
        elif Settings.DEVICE == 'cuda' and torch.cuda.is_available():
            return torch.device('cuda')
        else:
            return torch.device('cpu')
    
    @staticmethod
    def load_educational_model(device):
        """
        Load the educational context model (Understand/Not Understand)
        
        Returns:
            tuple: (model, processor)
        """
        logger.info(f"Loading educational model: {Settings.MODEL_EDUCATIONAL}")
        
        try:
            # Try to load processor, use ViTImageProcessor as fallback
            try:
                processor = AutoImageProcessor.from_pretrained(
                    Settings.MODEL_EDUCATIONAL,
                    cache_dir=Settings.CACHE_DIR
                )
            except Exception as e:
                logger.warning(f"Could not load AutoImageProcessor, using ViTImageProcessor: {e}")
                from transformers import ViTImageProcessor
                processor = ViTImageProcessor.from_pretrained(
                    "google/vit-base-patch16-224",
                    cache_dir=Settings.CACHE_DIR
                )
            
            model = AutoModelForImageClassification.from_pretrained(
                Settings.MODEL_EDUCATIONAL,
                cache_dir=Settings.CACHE_DIR
            ).to(device)
            
            model.eval()  # Set to inference mode
            
            logger.info("✅ Educational model loaded successfully")
            return model, processor
            
        except Exception as e:
            logger.error(f"Failed to load educational model: {e}")
            raise
    
    @staticmethod
    def load_emotion_model(device):
        """
        Load the emotional valence model (AffectNet)
        
        Returns:
            tuple: (model, processor)
        """
        logger.info(f"Loading emotion model: {Settings.MODEL_EMOTION}")
        
        try:
            # Try to load processor, use EfficientNetImageProcessor as fallback
            try:
                processor = AutoImageProcessor.from_pretrained(
                    Settings.MODEL_EMOTION,
                    cache_dir=Settings.CACHE_DIR
                )
            except Exception as e:
                logger.warning(f"Could not load AutoImageProcessor, using EfficientNetImageProcessor: {e}")
                from transformers import EfficientNetImageProcessor
                processor = EfficientNetImageProcessor.from_pretrained(
                    "google/efficientnet-b0",
                    cache_dir=Settings.CACHE_DIR
                )
            
            model = AutoModelForImageClassification.from_pretrained(
                Settings.MODEL_EMOTION,
                cache_dir=Settings.CACHE_DIR
            ).to(device)
            
            model.eval()  # Set to inference mode
            
            logger.info("✅ Emotion model loaded successfully")
            return model, processor
            
        except Exception as e:
            logger.error(f"Failed to load emotion model: {e}")
            raise
