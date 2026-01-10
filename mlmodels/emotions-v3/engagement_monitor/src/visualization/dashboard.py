"""
Overlay dashboard for real-time engagement visualization.
"""

import cv2
import numpy as np
from src.config.settings import Settings

class Dashboard:
    """
    Renders engagement state dashboard on video frames.
    """
    
    @staticmethod
    def draw(frame, prediction, bbox=None, fps=None):
        """
        Draw complete dashboard overlay.
        
        Args:
            frame: Video frame to draw on
            prediction: Prediction dict from detector
            bbox: Face bounding box (x, y, w, h)
            fps: Current FPS
        """
        if prediction is None:
            Dashboard._draw_no_face(frame)
            return
        
        # Draw face bounding box
        if bbox is not None:
            Dashboard._draw_face_box(frame, bbox, prediction['engagement_state'])
        
        # Draw main dashboard
        Dashboard._draw_main_panel(frame, prediction, fps)
    
    @staticmethod
    def _draw_face_box(frame, bbox, state):
        """Draw bounding box around detected face"""
        x, y, w, h = bbox
        color = Settings.COLORS[state]
        
        # Box
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        
        # Label
        label = state
        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(frame, (x, y - label_size[1] - 10), 
                    (x + label_size[0] + 10, y), color, -1)
        cv2.putText(frame, label, (x + 5, y - 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    @staticmethod
    def _draw_main_panel(frame, prediction, fps):
        """Draw main information panel"""
        h, w = frame.shape[:2]
        
        # Semi-transparent overlay
        overlay = frame.copy()
        panel_w = 480
        panel_h = 240
        cv2.rectangle(overlay, (10, 10), (10 + panel_w, 10 + panel_h), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)
        
        # Title
        cv2.putText(frame, "STUDENT ENGAGEMENT MONITOR", (20, 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Current dominant state (large)
        state = prediction['engagement_state']
        state_color = Settings.COLORS[state]
        cv2.putText(frame, f"Current State: {state}", (20, 75),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.65, state_color, 2)
        
        # Separator line
        cv2.line(frame, (20, 85), (470, 85), (100, 100, 100), 1)
        
        # State probabilities with progress bars
        y_pos = 115
        for state_name in Settings.STATES:
            prob = prediction['probabilities'][state_name]
            color = Settings.COLORS[state_name]
            
            # State label
            cv2.putText(frame, f"{state_name}:", (20, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Progress bar background
            bar_x = 170
            bar_y = y_pos - 14
            bar_w = 250
            bar_h = 12
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h),
                        (60, 60, 60), -1)
            
            # Progress bar fill
            fill_w = int(prob * bar_w)
            if fill_w > 0:
                cv2.rectangle(frame, (bar_x, bar_y), (bar_x + fill_w, bar_y + bar_h),
                            color, -1)
            
            # Percentage text
            cv2.putText(frame, f"{prob*100:.0f}%", (bar_x + bar_w + 10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
            
            y_pos += 28
        
        # Alert zone
        Dashboard._draw_alerts(frame, prediction)
        
        # Footer with FPS
        if fps is not None:
            cv2.putText(frame, f"FPS: {fps:.1f}", (20, panel_h - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)
        
        # Model info
        cv2.putText(frame, f"Understanding: {prediction['understanding']}", 
                   (250, panel_h - 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.35, (150, 150, 150), 1)
        
        # Debug: Show top 3 emotions
        if 'raw_emotion_probs' in prediction:
            sorted_emotions = sorted(prediction['raw_emotion_probs'].items(), 
                                    key=lambda x: x[1], reverse=True)[:3]
            debug_y = panel_h + 20
            cv2.putText(frame, "Top Emotions:", (20, debug_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
            for i, (emotion, prob) in enumerate(sorted_emotions):
                debug_y += 15
                cv2.putText(frame, f"{emotion}: {prob:.2f}", (20, debug_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.35, (180, 180, 180), 1)
    
    @staticmethod
    def _draw_alerts(frame, prediction):
        """Draw alert messages for critical states"""
        alert_y = 225
        
        # Frustration alert
        if (prediction['engagement_state'] == 'Frustration' and 
            prediction['probabilities']['Frustration'] > Settings.FRUSTRATION_ALERT_THRESHOLD):
            cv2.putText(frame, "! ALERT: Student Frustrated!", (20, alert_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        
        # Prolonged boredom (if temporal context available)
        elif (prediction['engagement_state'] == 'Boredom' and 
              prediction['probabilities']['Boredom'] > 0.7):
            cv2.putText(frame, "! WARNING: Prolonged Disengagement", (20, alert_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 165, 255), 2)
    
    @staticmethod
    def _draw_no_face(frame):
        """Draw message when no face detected"""
        h, w = frame.shape[:2]
        msg = "No face detected"
        text_size, _ = cv2.getTextSize(msg, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)
        x = (w - text_size[0]) // 2
        y = h // 2
        
        # Background
        cv2.rectangle(frame, (x - 20, y - text_size[1] - 20),
                    (x + text_size[0] + 20, y + 20), (0, 0, 0), -1)
        
        # Text
        cv2.putText(frame, msg, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 2)
