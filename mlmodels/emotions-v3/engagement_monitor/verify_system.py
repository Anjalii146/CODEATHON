#!/usr/bin/env python3
"""
Quick verification script to test the engagement monitor system.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 60)
print("STUDENT ENGAGEMENT MONITOR - Verification Script")
print("=" * 60)
print()

# Test 1: Import modules
print("Test 1: Importing modules...")
try:
    from src.config.settings import Settings
    from src.models.dual_model_detector import DualModelEngagementDetector
    from src.processors.face_detector import FaceDetector
    from src.processors.temporal_smoother import TemporalSmoother
    print("✅ All modules imported successfully")
except Exception as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)

print()

# Test 2: Check device
print("Test 2: Checking device availability...")
try:
    import torch
    print(f"PyTorch version: {torch.__version__}")
    print(f"MPS available: {torch.backends.mps.is_available()}")
    print(f"MPS built: {torch.backends.mps.is_built()}")
    print(f"Selected device: {Settings.DEVICE}")
    print("✅ Device check passed")
except Exception as e:
    print(f"❌ Device check failed: {e}")
    sys.exit(1)

print()

# Test 3: Initialize detector
print("Test 3: Initializing dual-model detector...")
print("(This will download models if not cached - may take a few minutes)")
try:
    detector = DualModelEngagementDetector()
    print("✅ Detector initialized successfully")
except Exception as e:
    print(f"❌ Detector initialization failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()

# Test 4: Test prediction with dummy image
print("Test 4: Testing prediction with dummy image...")
try:
    from PIL import Image
    import numpy as np
    
    # Create a dummy face image
    dummy_image = Image.new('RGB', (224, 224), color='white')
    
    result = detector.predict(dummy_image)
    
    print(f"Engagement State: {result['engagement_state']}")
    print(f"Confidence: {result['confidence']:.2f}")
    print(f"Understanding: {result['understanding']}")
    print(f"Emotion: {result['emotion']}")
    print("Probabilities:")
    for state, prob in result['probabilities'].items():
        print(f"  {state}: {prob:.2f}")
    
    print("✅ Prediction test passed")
except Exception as e:
    print(f"❌ Prediction test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()

# Test 5: Test face detector
print("Test 5: Testing face detector...")
try:
    face_detector = FaceDetector()
    print("✅ Face detector initialized")
except Exception as e:
    print(f"❌ Face detector initialization failed: {e}")
    sys.exit(1)

print()

# Test 6: Test temporal smoother
print("Test 6: Testing temporal smoother...")
try:
    smoother = TemporalSmoother()
    
    # Test smoothing
    probs = {'Engagement': 0.7, 'Confusion': 0.2, 'Boredom': 0.05, 'Frustration': 0.05}
    smoothed = smoother.smooth(probs)
    
    # Test history
    smoother.update_history('Engagement')
    context = smoother.get_temporal_context()
    
    print("✅ Temporal smoother test passed")
except Exception as e:
    print(f"❌ Temporal smoother test failed: {e}")
    sys.exit(1)

print()
print("=" * 60)
print("✅ ALL TESTS PASSED!")
print("=" * 60)
print()
print("System is ready to use!")
print()
print("To run the webcam monitor:")
print("  python apps/webcam_monitor.py")
print()
print("Controls:")
print("  q - Quit")
print("  r - Reset smoothing")
print("  s - Save screenshot")
