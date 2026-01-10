"""
Frame preprocessing utilities.
"""

import cv2
import numpy as np
from PIL import Image

class FramePreprocessor:
    """
    Utilities for preprocessing video frames and images.
    """
    
    @staticmethod
    def resize_frame(frame, target_width=640, target_height=480):
        """
        Resize frame to target dimensions.
        
        Args:
            frame: Input frame
            target_width: Target width
            target_height: Target height
            
        Returns:
            Resized frame
        """
        return cv2.resize(frame, (target_width, target_height))
    
    @staticmethod
    def bgr_to_rgb(frame):
        """Convert BGR (OpenCV) to RGB"""
        return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    @staticmethod
    def rgb_to_bgr(frame):
        """Convert RGB to BGR (OpenCV)"""
        return cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    
    @staticmethod
    def normalize_image(image, mean=None, std=None):
        """
        Normalize image to [0, 1] or with custom mean/std.
        
        Args:
            image: Input image (numpy array)
            mean: Mean values for normalization
            std: Standard deviation values
            
        Returns:
            Normalized image
        """
        image = image.astype(np.float32) / 255.0
        
        if mean is not None and std is not None:
            image = (image - mean) / std
        
        return image
    
    @staticmethod
    def numpy_to_pil(image):
        """Convert numpy array to PIL Image"""
        if image.dtype != np.uint8:
            image = (image * 255).astype(np.uint8)
        return Image.fromarray(image)
    
    @staticmethod
    def pil_to_numpy(image):
        """Convert PIL Image to numpy array"""
        return np.array(image)
