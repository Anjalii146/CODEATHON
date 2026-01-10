"""
Integration tests for complete pipeline.
Run with: pytest tests/
"""

import pytest
import cv2
import numpy as np

from src.models.dual_model_detector import DualModelEngagementDetector
from src.processors.face_detector import FaceDetector
from src.processors.temporal_smoother import TemporalSmoother

@pytest.fixture
def components():
    """Fixture for all components"""
    return {
        'detector': DualModelEngagementDetector(),
        'face_detector': FaceDetector(),
        'smoother': TemporalSmoother()
    }

@pytest.fixture
def sample_frame():
    """Create a sample frame with a centered rectangle (mock face)"""
    frame = np.ones((480, 640, 3), dtype=np.uint8) * 255
    # Draw a "face" region
    cv2.rectangle(frame, (200, 100), (440, 380), (128, 128, 128), -1)
    return frame

def test_full_pipeline(components, sample_frame):
    """Test complete detection pipeline"""
    detector = components['detector']
    face_detector = components['face_detector']
    smoother = components['smoother']
    
    # Detect face
    detections = face_detector.detect(sample_frame)
    
    # May or may not detect (it's a rectangle, not a real face)
    # But test that it doesn't crash
    if detections:
        bbox = detections[0]['bbox']
        face_crop = face_detector.crop_face(sample_frame, bbox)
        
        if face_crop is not None:
            # Predict
            result = detector.predict(face_crop)
            
            # Smooth
            smoothed = smoother.smooth(result['probabilities'])
            
            # Verify
            assert len(smoothed) == 4
            assert all(0 <= v <= 1 for v in smoothed.values())

def test_temporal_smoothing(components):
    """Test EMA smoothing reduces jitter"""
    smoother = components['smoother']
    
    # Simulate jittery predictions
    probs1 = {'Engagement': 0.8, 'Confusion': 0.1, 'Boredom': 0.05, 'Frustration': 0.05}
    probs2 = {'Engagement': 0.2, 'Confusion': 0.7, 'Boredom': 0.05, 'Frustration': 0.05}
    probs3 = {'Engagement': 0.85, 'Confusion': 0.05, 'Boredom': 0.05, 'Frustration': 0.05}
    
    smooth1 = smoother.smooth(probs1)
    smooth2 = smoother.smooth(probs2)
    smooth3 = smoother.smooth(probs3)
    
    # Smoothed should be less extreme than raw
    assert smooth2['Confusion'] < probs2['Confusion']
    assert smooth2['Engagement'] > probs2['Engagement']

def test_prolonged_detection(components):
    """Test prolonged state detection"""
    smoother = components['smoother']
    
    # Simulate 25 consecutive boredom predictions
    for _ in range(25):
        smoother.update_history('Boredom')
    
    assert smoother.is_prolonged_state('Boredom')
    assert not smoother.is_prolonged_state('Engagement')
