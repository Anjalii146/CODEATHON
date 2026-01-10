"""
Main webcam monitoring application.
Real-time student engagement recognition.
"""

#!/usr/bin/env python3

import cv2
import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.dual_model_detector import DualModelEngagementDetector
from src.processors.face_detector import FaceDetector
from src.processors.temporal_smoother import TemporalSmoother
from src.visualization.dashboard import Dashboard
from src.utils.logger import get_logger
from src.utils.performance import FPSCounter, LatencyTracker
from src.config.settings import Settings

logger = get_logger(__name__)

class WebcamMonitor:
    """
    Real-time webcam engagement monitoring application.
    """
    
    def __init__(self):
        logger.info("=" * 60)
        logger.info("STUDENT ENGAGEMENT MONITOR - Webcam Mode")
        logger.info("=" * 60)
        
        # Initialize components
        logger.info("Loading models...")
        self.detector = DualModelEngagementDetector()
        
        logger.info("Initializing face detection...")
        self.face_detector = FaceDetector()
        
        logger.info("Initializing temporal smoother...")
        self.smoother = TemporalSmoother()
        
        # Performance tracking
        self.fps_counter = FPSCounter()
        self.latency_tracker = LatencyTracker()
        
        # Processing control
        self.frame_count = 0
        self.process_every_n = Settings.PROCESS_EVERY_N_FRAMES
        
        # State
        self.current_prediction = None
        self.current_bbox = None
        
        logger.info("✅ Initialization complete")
    
    def process_frame(self, frame):
        """
        Process a single frame.
        
        Args:
            frame: BGR video frame
            
        Returns:
            bool: True if prediction was updated
        """
        self.frame_count += 1
        
        # Only process every Nth frame for efficiency
        if self.frame_count % self.process_every_n != 0:
            return False
        
        # Detect face
        detections = self.face_detector.detect(frame)
        
        if not detections:
            self.current_prediction = None
            self.current_bbox = None
            return False
        
        # Use first detected face
        detection = detections[0]
        bbox = detection['bbox']
        
        # Crop face
        face_crop = self.face_detector.crop_face(frame, bbox)
        
        if face_crop is None:
            return False
        
        # Run inference
        self.latency_tracker.start()
        
        temporal_context = self.smoother.get_temporal_context()
        prediction = self.detector.predict(face_crop, temporal_context)
        
        latency = self.latency_tracker.stop()
        
        # Apply temporal smoothing
        smoothed_probs = self.smoother.smooth(prediction['probabilities'])
        smoothed_state = max(smoothed_probs, key=smoothed_probs.get)
        
        # Update prediction
        prediction['engagement_state'] = smoothed_state
        prediction['probabilities'] = smoothed_probs
        prediction['latency_ms'] = latency
        
        # Update history
        self.smoother.update_history(smoothed_state)
        
        # Store
        self.current_prediction = prediction
        self.current_bbox = bbox
        
        logger.info(f"State: {smoothed_state} | "
                  f"Confidence: {prediction['confidence']:.2f} | "
                  f"Latency: {latency:.1f}ms")
        
        return True
    
    def run(self):
        """
        Main loop.
        """
        # Open webcam
        cap = cv2.VideoCapture(Settings.WEBCAM_INDEX)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, Settings.WEBCAM_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, Settings.WEBCAM_HEIGHT)
        cap.set(cv2.CAP_PROP_FPS, Settings.TARGET_FPS)
        
        if not cap.isOpened():
            logger.error("Failed to open webcam")
            return
        
        logger.info("🎥 Webcam opened successfully")
        logger.info("Press 'q' to quit, 'r' to reset smoothing, 's' to save screenshot")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    logger.warning("Failed to read frame")
                    break
                
                # Process frame
                self.process_frame(frame)
                
                # Update FPS
                self.fps_counter.update()
                fps = self.fps_counter.get_fps()
                
                # Draw dashboard
                Dashboard.draw(
                    frame,
                    self.current_prediction,
                    self.current_bbox,
                    fps
                )
                
                # Display
                cv2.imshow('Student Engagement Monitor', frame)
                
                # Handle keys
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    logger.info("Quit requested")
                    break
                elif key == ord('r'):
                    logger.info("Resetting temporal smoothing")
                    self.smoother.reset()
                elif key == ord('s'):
                    filename = f"screenshot_{int(time.time())}.jpg"
                    cv2.imwrite(filename, frame)
                    logger.info(f"Screenshot saved: {filename}")
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            logger.info("Webcam monitor stopped")

if __name__ == "__main__":
    try:
        monitor = WebcamMonitor()
        monitor.run()
    except KeyboardInterrupt:
        logger.info("\nInterrupted by user")
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
        sys.exit(1)
