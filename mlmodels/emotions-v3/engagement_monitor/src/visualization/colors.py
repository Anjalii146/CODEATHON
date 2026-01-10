"""
Color scheme definitions for visualization.
"""

class Colors:
    """BGR color constants for OpenCV visualization"""
    
    # Engagement states
    ENGAGEMENT = (0, 255, 0)      # Green
    CONFUSION = (0, 255, 255)     # Yellow
    BOREDOM = (0, 165, 255)       # Orange
    FRUSTRATION = (0, 0, 255)     # Red
    
    # UI elements
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    GRAY = (128, 128, 128)
    LIGHT_GRAY = (200, 200, 200)
    DARK_GRAY = (60, 60, 60)
    
    # Alerts
    ALERT_RED = (0, 0, 255)
    WARNING_ORANGE = (0, 165, 255)
    INFO_BLUE = (255, 165, 0)
    SUCCESS_GREEN = (0, 255, 0)
