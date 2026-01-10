"""
Temporal smoothing and prolonged state detection.
Implements EMA and detects sustained affective states.
"""

from collections import deque
import numpy as np
from src.config.settings import Settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

class TemporalSmoother:
    """
    Applies temporal smoothing to reduce prediction jitter.
    Detects prolonged states (e.g., sustained boredom).
    """
    
    def __init__(self, alpha=None, history_size=None):
        self.alpha = alpha if alpha is not None else Settings.EMA_ALPHA
        self.history_size = history_size if history_size is not None else Settings.TEMPORAL_HISTORY_SIZE
        
        # EMA state probabilities
        self.ema_probs = None
        
        # State history for prolonged detection
        self.state_history = deque(maxlen=self.history_size)
        
        logger.info(f"Temporal smoother initialized (alpha={self.alpha}, "
                  f"history_size={self.history_size})")
    
    def smooth(self, state_probs):
        """
        Apply exponential moving average to state probabilities.
        
        Args:
            state_probs (dict): Current state probabilities
            
        Returns:
            dict: Smoothed probabilities
        """
        if self.ema_probs is None:
            # First prediction
            self.ema_probs = state_probs.copy()
        else:
            # EMA: new_value = alpha * current + (1 - alpha) * previous
            for state in state_probs:
                self.ema_probs[state] = (
                    self.alpha * state_probs[state] +
                    (1 - self.alpha) * self.ema_probs[state]
                )
        
        return self.ema_probs.copy()
    
    def update_history(self, state):
        """Add state to history"""
        self.state_history.append(state)
    
    def is_prolonged_state(self, state, threshold_ratio=None):
        """
        Check if a state has been sustained for a prolonged period.
        
        Args:
            state (str): State to check
            threshold_ratio (float): Minimum ratio of occurrence (default 0.8)
            
        Returns:
            bool: True if state is prolonged
        """
        if threshold_ratio is None:
            threshold_ratio = Settings.BOREDOM_PROLONGED_RATIO
        
        if len(self.state_history) < Settings.BOREDOM_MINIMUM_DURATION:
            return False
        
        recent = list(self.state_history)[-Settings.BOREDOM_MINIMUM_DURATION:]
        occurrence_ratio = recent.count(state) / len(recent)
        
        return occurrence_ratio >= threshold_ratio
    
    def get_temporal_context(self):
        """
        Get temporal context for fusion rules.
        
        Returns:
            dict: Temporal information
        """
        return {
            'is_prolonged_boredom': self.is_prolonged_state('Boredom'),
            'is_prolonged_confusion': self.is_prolonged_state('Confusion', threshold_ratio=0.7),
            'history_length': len(self.state_history),
            'recent_states': list(self.state_history)[-10:] if len(self.state_history) >= 10 else list(self.state_history)
        }
    
    def reset(self):
        """Reset smoothing state"""
        self.ema_probs = None
        self.state_history.clear()
        logger.info("Temporal smoother reset")
