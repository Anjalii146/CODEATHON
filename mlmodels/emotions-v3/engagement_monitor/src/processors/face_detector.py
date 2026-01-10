"""
Face detection using MediaPipe.
Hardware-accelerated on M2 via Metal.
"""

import cv2
import mediapipe as mp
import numpy as np
from src.config.settings import Settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

class FaceDetector:
    """
    MediaPipe-based face detection.
    Optimized for M2 Air with hardware acceleration.
    """
    
    def __init__(self, min_detection_confidence=None):
        if min_detection_confidence is None:
            min_detection_confidence = Settings.FACE_DETECTION_CONFIDENCE
        
        logger.info(f"Initializing MediaPipe Face Detection "
                  f"(confidence={min_detection_confidence})")
        
        self.mp_face = mp.solutions.face_detection
        self.face_detection = self.mp_face.FaceDetection(
            min_detection_confidence=min_detection_confidence,
            model_selection=0  # 0: within 2 meters, 1: within 5 meters
        )
        
        logger.info("✅ Face detector initialized")
    
    def detect(self, frame):
        """
        Detect faces in frame.
        
        Args:
            frame: BGR image (numpy array)
            
        Returns:
            list: List of detection results, each containing:
                - bbox: (x, y, width, height) in pixels
                - confidence: detection confidence score
                - landmarks: facial landmarks (optional)
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Run detection
        results = self.face_detection.process(rgb_frame)
        
        if not results.detections:
            return []
        
        # Parse detections
        detections = []
        h, w, _ = frame.shape
        
        for detection in results.detections:
            bbox = detection.location_data.relative_bounding_box
            
            # Convert relative to absolute coordinates
            x = int(bbox.xmin * w)
            y = int(bbox.ymin * h)
            width = int(bbox.width * w)
            height = int(bbox.height * h)
            
            # Ensure within frame bounds
            x = max(0, x)
            y = max(0, y)
            width = min(w - x, width)
            height = min(h - y, height)
            
            detections.append({
                'bbox': (x, y, width, height),
                'confidence': detection.score[0]
            })
        
        return detections
    
    def crop_face(self, frame, bbox, margin_ratio=0.2):
        """
        Crop face from frame with margin.
        
        Args:
            frame: Source image
            bbox: (x, y, width, height)
            margin_ratio: Extra margin around face (default 20%)
            
        Returns:
            numpy.array: Cropped face image
        """
        x, y, width, height = bbox
        
        # Add margin
        margin_x = int(width * margin_ratio)
        margin_y = int(height * margin_ratio)
        
        x_start = max(0, x - margin_x)
        y_start = max(0, y - margin_y)
        x_end = min(frame.shape[1], x + width + margin_x)
        y_end = min(frame.shape[0], y + height + margin_y)
        
        face_crop = frame[y_start:y_end, x_start:x_end]
        
        return face_crop if face_crop.size > 0 else None
    
    def __del__(self):
        """Cleanup"""
        if hasattr(self, 'face_detection'):
            self.face_detection.close()
