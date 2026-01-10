"""
Unit tests for model components.
Run with: pytest tests/
"""

import pytest
import torch
import numpy as np
from PIL import Image

from src.models.dual_model_detector import DualModelEngagementDetector
from src.models.fusion_rules import FusionRules
from src.config.settings import Settings

@pytest.fixture
def detector():
    """Fixture for model detector"""
    return DualModelEngagementDetector()

@pytest.fixture
def dummy_image():
    """Fixture for dummy image"""
    return Image.new('RGB', (224, 224), color='white')

def test_detector_initialization(detector):
    """Test detector initializes correctly"""
    assert detector.device is not None
    assert detector.model_edu is not None
    assert detector.model_emotion is not None

def test_prediction_format(detector, dummy_image):
    """Test prediction returns correct format"""
    result = detector.predict(dummy_image)
    
    assert 'engagement_state' in result
    assert 'confidence' in result
    assert 'probabilities' in result
    assert 'understanding' in result
    assert 'emotion' in result
    
    # Check state is valid
    assert result['engagement_state'] in Settings.STATES
    
    # Check probabilities sum to ~1.0
    prob_sum = sum(result['probabilities'].values())
    assert abs(prob_sum - 1.0) < 0.01

def test_fusion_rules():
    """Test fusion logic"""
    # Mock emotion probabilities
    emotion_probs = torch.tensor([
        0.1,  # Neutral
        0.1,  # Happy
        0.6,  # Sad (high)
        0.05, # Surprise
        0.05, # Fear
        0.0,  # Disgust
        0.0,  # Anger
        0.1   # Contempt
    ])
    
    # Test boredom detection
    state, probs = FusionRules.fuse_predictions(
        understanding="Understand",
        understand_prob=0.8,
        emotion="Sad",
        emotion_probs=emotion_probs
    )
    
    # Should detect boredom (understands but sad)
    assert probs['Boredom'] > 0.3

def test_confusion_detection():
    """Test confusion is detected from 'Not Understand'"""
    emotion_probs = torch.tensor([0.5, 0.1, 0.1, 0.1, 0.1, 0.0, 0.0, 0.1])
    
    state, probs = FusionRules.fuse_predictions(
        understanding="Not Understand",
        understand_prob=0.9,
        emotion="Neutral",
        emotion_probs=emotion_probs
    )
    
    # Confusion should be high
    assert state == 'Confusion' or probs['Confusion'] > 0.5

def test_numpy_input(detector):
    """Test detector handles numpy arrays"""
    # Create numpy array (BGR like OpenCV)
    img_array = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    
    result = detector.predict(img_array)
    assert result is not None
    assert 'engagement_state' in result
