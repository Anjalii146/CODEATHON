"""
Configuration settings for the engagement monitor.
Centralized parameter management.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Global configuration settings"""
    
    # Project paths
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    CACHE_DIR = Path(os.getenv('MODEL_CACHE_DIR', '~/.cache/huggingface')).expanduser()
    LOG_DIR = PROJECT_ROOT / 'logs'
    
    # Device configuration
    DEVICE = os.getenv('DEVICE', 'mps')  # mps, cpu, cuda
    
    # Model identifiers
    MODEL_EDUCATIONAL = "gowdaman/gowdaman-emotion-detection"
    MODEL_EMOTION = "trpakov/vit-face-expression"  # Reliable emotion recognition model
    
    # Processing parameters
    PROCESS_EVERY_N_FRAMES = int(os.getenv('PROCESS_EVERY_N_FRAMES', '10'))
    EMA_ALPHA = float(os.getenv('EMA_ALPHA', '0.6'))
    TEMPORAL_HISTORY_SIZE = int(os.getenv('TEMPORAL_HISTORY_SIZE', '30'))
    
    # Detection thresholds
    FACE_DETECTION_CONFIDENCE = float(os.getenv('FACE_DETECTION_CONFIDENCE', '0.5'))
    FRUSTRATION_ALERT_THRESHOLD = float(os.getenv('FRUSTRATION_ALERT_THRESHOLD', '0.4'))  # Lowered for better detection
    BOREDOM_PROLONGED_RATIO = 0.7  # 70% of recent history (more lenient)
    BOREDOM_MINIMUM_DURATION = 15  # frames (reduced for faster detection)
    
    # Webcam settings
    WEBCAM_INDEX = 0
    WEBCAM_WIDTH = 640
    WEBCAM_HEIGHT = 480
    TARGET_FPS = int(os.getenv('TARGET_FPS', '30'))
    
    # Engagement state labels
    STATES = ['Engagement', 'Confusion', 'Boredom', 'Frustration']
    
    # Emotion labels (from AffectNet model)
    EMOTION_LABELS = [
        'Neutral', 'Happy', 'Sad', 'Surprise',
        'Fear', 'Disgust', 'Anger', 'Contempt'
    ]
    
    # Visualization colors (BGR for OpenCV)
    COLORS = {
        'Engagement': (0, 255, 0),      # Green
        'Confusion': (0, 255, 255),     # Yellow
        'Boredom': (0, 165, 255),       # Orange
        'Frustration': (0, 0, 255)      # Red
    }
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = LOG_DIR / 'engagement_monitor.log'
    
    # Fusion rule weights (from academic research)
    FUSION_WEIGHTS = {
        'confusion_understanding': 0.7,
        'confusion_fear': 0.3,
        'engagement_understanding': 0.6,
        'engagement_positive': 0.4,
        'boredom_emotion': 0.7,
        'frustration_pure': 1.0
    }
    
    @classmethod
    def validate(cls):
        """Validate configuration"""
        cls.LOG_DIR.mkdir(exist_ok=True, parents=True)
        cls.CACHE_DIR.mkdir(exist_ok=True, parents=True)
        
        # Check device availability
        if cls.DEVICE == 'mps':
            import torch
            if not torch.backends.mps.is_available():
                print("⚠️  MPS not available, falling back to CPU")
                cls.DEVICE = 'cpu'

# Validate on import
Settings.validate()
