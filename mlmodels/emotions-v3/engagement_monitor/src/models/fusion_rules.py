"""
Implements physiological fusion rules based on academic research.
Maps basic emotions and understanding to engagement states.

Based on:
Section 6 - "Mapping Strategy: The Physiological Rosetta Stone"
from the DAiSEE analysis paper.
"""

import numpy as np
from src.config.settings import Settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

class FusionRules:
    """
    Implements rule-based fusion of dual model outputs.
    
    The fusion follows Facial Action Coding System (FACS) mappings:
    - Confusion: AU4 (brow lower) + AU7 (lid tighten) → cognitive effort
    - Boredom: AU43 (eyes droop) + AU25/26 (jaw drop) → low arousal
    - Frustration: AU4 + AU24 (lip press) → suppressed anger
    - Engagement: AU1+2 (brow raise) + AU12 (smile) → positive attention
    """
    
    @staticmethod
    def fuse_predictions(understanding, understand_prob, emotion, emotion_probs, 
                        temporal_context=None):
        """
        Fuse dual model outputs into engagement state probabilities.
        
        Args:
            understanding (str): "Understand" or "Not Understand"
            understand_prob (float): Confidence of understanding prediction
            emotion (str): Predicted emotion label
            emotion_probs (torch.Tensor): Probabilities for all 8 emotions
            temporal_context (dict): Optional temporal information
            
        Returns:
            tuple: (dominant_state, state_probabilities_dict)
        """
        # Extract individual emotion probabilities (handle variable number of classes)
        neutral_p = emotion_probs[0].item() if len(emotion_probs) > 0 else 0.0
        happy_p = emotion_probs[1].item() if len(emotion_probs) > 1 else 0.0
        sad_p = emotion_probs[2].item() if len(emotion_probs) > 2 else 0.0
        surprise_p = emotion_probs[3].item() if len(emotion_probs) > 3 else 0.0
        fear_p = emotion_probs[4].item() if len(emotion_probs) > 4 else 0.0
        disgust_p = emotion_probs[5].item() if len(emotion_probs) > 5 else 0.0
        anger_p = emotion_probs[6].item() if len(emotion_probs) > 6 else 0.0
        contempt_p = emotion_probs[7].item() if len(emotion_probs) > 7 else 0.0
        
        # Initialize state probabilities
        state_probs = {
            'Engagement': 0.0,
            'Confusion': 0.0,
            'Boredom': 0.0,
            'Frustration': 0.0
        }
        
        # Rule 1: CONFUSION (Highest Priority - Direct from educational model)
        # Mapping: "Not Understand" + Fear (uncertainty)
        if understanding == "Not Understand":
            confusion_score = (
                Settings.FUSION_WEIGHTS['confusion_understanding'] * understand_prob +
                Settings.FUSION_WEIGHTS['confusion_fear'] * fear_p
            )
            state_probs['Confusion'] = confusion_score
            
            logger.debug(f"Confusion detected: understand_prob={understand_prob:.2f}, "
                       f"fear={fear_p:.2f}, score={confusion_score:.2f}")
        
        # Rule 2: FRUSTRATION (High Priority - Strong negative override)
        # Mapping: Anger OR Contempt OR Disgust (negative emotions in learning)
        # Lowered threshold for better detection
        frustration_signal = max(anger_p, contempt_p, disgust_p)
        if frustration_signal > 0.25:  # Lower threshold for better sensitivity
            state_probs['Frustration'] = min(1.0, frustration_signal * 1.2)  # Boost signal
            
            logger.debug(f"Frustration detected: anger={anger_p:.2f}, "
                       f"contempt={contempt_p:.2f}, disgust={disgust_p:.2f}, signal={frustration_signal:.2f}")
        
        # Rule 3: ENGAGEMENT (Default positive state)
        # Mapping: "Understand" + (Happy OR Surprise) → positive attention
        if understanding == "Understand":
            positive_affect = happy_p * 0.6 + surprise_p * 0.4
            # Include neutral if it's the dominant calm-engaged state
            if neutral_p > 0.5 and happy_p < 0.3:
                positive_affect += neutral_p * 0.2
            
            engagement_score = (
                Settings.FUSION_WEIGHTS['engagement_understanding'] * understand_prob +
                Settings.FUSION_WEIGHTS['engagement_positive'] * positive_affect
            )
            state_probs['Engagement'] = engagement_score
            
            logger.debug(f"Engagement detected: understand_prob={understand_prob:.2f}, "
                       f"positive={positive_affect:.2f}, score={engagement_score:.2f}")
        
        # Rule 4: BOREDOM (Low arousal emotions)
        # Mapping: Low arousal (Sad + Neutral) - can occur with or without understanding
        # Improved detection: lower threshold and works independently
        boredom_base = sad_p * 0.7 + neutral_p * 0.3
        
        # Detect boredom if low arousal emotions are present
        if boredom_base > 0.35:  # Lower threshold for better detection
            boredom_score = boredom_base * 0.8
            
            # Boost if understanding but disengaged (classic boredom)
            if understanding == "Understand":
                boredom_score *= 1.2
            
            # Apply temporal boost if prolonged
            if temporal_context and temporal_context.get('is_prolonged_boredom'):
                boredom_score *= 1.3  # 30% boost for sustained boredom
                logger.debug(f"Prolonged boredom detected (temporal boost applied)")
            
            state_probs['Boredom'] = min(1.0, boredom_score)
            
            logger.debug(f"Boredom detected: sad={sad_p:.2f}, neutral={neutral_p:.2f}, "
                       f"base={boredom_base:.2f}, score={boredom_score:.2f}")
        
        # Normalize probabilities to sum to 1.0
        total = sum(state_probs.values())
        if total > 0:
            state_probs = {k: v / total for k, v in state_probs.items()}
        else:
            # Default to engagement if no clear signal
            state_probs['Engagement'] = 1.0
            logger.warning("No clear state detected, defaulting to Engagement")
        
        # Determine dominant state
        dominant_state = max(state_probs, key=state_probs.get)
        
        logger.debug(f"Final state probabilities: {state_probs}")
        logger.debug(f"Dominant state: {dominant_state}")
        
        return dominant_state, state_probs
