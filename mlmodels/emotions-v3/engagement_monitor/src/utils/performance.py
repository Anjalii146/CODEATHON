"""
Performance monitoring utilities.
"""

import time
from collections import deque

class FPSCounter:
    """Calculate and track FPS"""
    
    def __init__(self, window_size=30):
        self.window_size = window_size
        self.timestamps = deque(maxlen=window_size)
    
    def update(self):
        """Record current timestamp"""
        self.timestamps.append(time.time())
    
    def get_fps(self):
        """Calculate current FPS"""
        if len(self.timestamps) < 2:
            return 0.0
        
        elapsed = self.timestamps[-1] - self.timestamps[0]
        if elapsed == 0:
            return 0.0
        
        return (len(self.timestamps) - 1) / elapsed

class LatencyTracker:
    """Track inference latency"""
    
    def __init__(self):
        self.start_time = None
    
    def start(self):
        """Start timing"""
        self.start_time = time.perf_counter()
    
    def stop(self):
        """Stop timing and return latency in ms"""
        if self.start_time is None:
            return 0.0
        
        latency = (time.perf_counter() - self.start_time) * 1000
        self.start_time = None
        return latency
