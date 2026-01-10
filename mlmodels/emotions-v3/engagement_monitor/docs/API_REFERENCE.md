# API Reference

## DualModelEngagementDetector

Main class for engagement state detection.

### Initialization

```python
from src.models.dual_model_detector import DualModelEngagementDetector

detector = DualModelEngagementDetector()
```

### Methods

#### `predict(face_image, temporal_context=None)`

Predict engagement state from face image.

**Parameters:**
- `face_image` (numpy.ndarray or PIL.Image): Face image (RGB or BGR)
- `temporal_context` (dict, optional): Temporal information from smoother

**Returns:**
```python
{
    'engagement_state': str,           # Dominant state
    'confidence': float,               # Confidence (0-1)
    'probabilities': {                 # All state probabilities
        'Engagement': float,
        'Confusion': float,
        'Boredom': float,
        'Frustration': float
    },
    'understanding': str,              # "Understand" or "Not Understand"
    'understanding_confidence': float, # Confidence (0-1)
    'emotion': str,                    # Detected emotion
    'emotion_confidence': float,       # Confidence (0-1)
    'raw_emotion_probs': dict          # All emotion probabilities
}
```

**Example:**
```python
import cv2
from PIL import Image

# From OpenCV
frame = cv2.imread('face.jpg')
result = detector.predict(frame)
print(f"State: {result['engagement_state']}")
print(f"Confidence: {result['confidence']:.2f}")

# From PIL
image = Image.open('face.jpg')
result = detector.predict(image)
```

---

## FaceDetector

MediaPipe-based face detection.

### Initialization

```python
from src.processors.face_detector import FaceDetector

face_detector = FaceDetector(min_detection_confidence=0.5)
```

### Methods

#### `detect(frame)`

Detect faces in frame.

**Parameters:**
- `frame` (numpy.ndarray): BGR image from OpenCV

**Returns:**
```python
[
    {
        'bbox': (x, y, width, height),  # Bounding box in pixels
        'confidence': float              # Detection confidence
    },
    ...
]
```

#### `crop_face(frame, bbox, margin_ratio=0.2)`

Crop face from frame with margin.

**Parameters:**
- `frame` (numpy.ndarray): Source image
- `bbox` (tuple): (x, y, width, height)
- `margin_ratio` (float): Extra margin (default 0.2 = 20%)

**Returns:**
- `numpy.ndarray`: Cropped face image

**Example:**
```python
import cv2

frame = cv2.imread('image.jpg')
detections = face_detector.detect(frame)

if detections:
    bbox = detections[0]['bbox']
    face = face_detector.crop_face(frame, bbox)
    cv2.imshow('Face', face)
```

---

## TemporalSmoother

Temporal smoothing and prolonged state detection.

### Initialization

```python
from src.processors.temporal_smoother import TemporalSmoother

smoother = TemporalSmoother(alpha=0.6, history_size=30)
```

### Methods

#### `smooth(state_probs)`

Apply EMA smoothing to probabilities.

**Parameters:**
- `state_probs` (dict): Current state probabilities

**Returns:**
- `dict`: Smoothed probabilities

#### `update_history(state)`

Add state to history.

**Parameters:**
- `state` (str): Current state

#### `is_prolonged_state(state, threshold_ratio=0.8)`

Check if state is prolonged.

**Parameters:**
- `state` (str): State to check
- `threshold_ratio` (float): Minimum occurrence ratio

**Returns:**
- `bool`: True if prolonged

#### `get_temporal_context()`

Get temporal context for fusion rules.

**Returns:**
```python
{
    'is_prolonged_boredom': bool,
    'is_prolonged_confusion': bool,
    'history_length': int,
    'recent_states': list
}
```

#### `reset()`

Reset smoothing state.

**Example:**
```python
# Smooth predictions
probs = {'Engagement': 0.7, 'Confusion': 0.2, 'Boredom': 0.05, 'Frustration': 0.05}
smoothed = smoother.smooth(probs)

# Update history
smoother.update_history('Engagement')

# Check for prolonged state
if smoother.is_prolonged_state('Boredom'):
    print("Student has been bored for a while")

# Get context
context = smoother.get_temporal_context()
```

---

## Dashboard

Visualization utilities.

### Methods

#### `Dashboard.draw(frame, prediction, bbox=None, fps=None)`

Draw complete dashboard overlay.

**Parameters:**
- `frame` (numpy.ndarray): Video frame (modified in-place)
- `prediction` (dict): Prediction from detector
- `bbox` (tuple, optional): Face bounding box
- `fps` (float, optional): Current FPS

**Example:**
```python
from src.visualization.dashboard import Dashboard

# In video loop
while True:
    ret, frame = cap.read()
    
    # Get prediction
    prediction = detector.predict(face_crop)
    
    # Draw dashboard
    Dashboard.draw(frame, prediction, bbox, fps)
    
    cv2.imshow('Monitor', frame)
```

---

## Settings

Global configuration.

### Access

```python
from src.config.settings import Settings

# Device
print(Settings.DEVICE)  # 'mps', 'cpu', or 'cuda'

# Model identifiers
print(Settings.MODEL_EDUCATIONAL)
print(Settings.MODEL_EMOTION)

# Processing parameters
print(Settings.PROCESS_EVERY_N_FRAMES)
print(Settings.EMA_ALPHA)

# States and colors
print(Settings.STATES)  # ['Engagement', 'Confusion', 'Boredom', 'Frustration']
print(Settings.COLORS)  # BGR color dict
```

---

## Complete Example

```python
import cv2
from src.models.dual_model_detector import DualModelEngagementDetector
from src.processors.face_detector import FaceDetector
from src.processors.temporal_smoother import TemporalSmoother
from src.visualization.dashboard import Dashboard

# Initialize
detector = DualModelEngagementDetector()
face_detector = FaceDetector()
smoother = TemporalSmoother()

# Open webcam
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Detect face
    detections = face_detector.detect(frame)
    
    if detections:
        bbox = detections[0]['bbox']
        face_crop = face_detector.crop_face(frame, bbox)
        
        # Predict
        temporal_context = smoother.get_temporal_context()
        prediction = detector.predict(face_crop, temporal_context)
        
        # Smooth
        smoothed_probs = smoother.smooth(prediction['probabilities'])
        prediction['probabilities'] = smoothed_probs
        
        # Update history
        smoother.update_history(prediction['engagement_state'])
        
        # Visualize
        Dashboard.draw(frame, prediction, bbox)
    else:
        Dashboard.draw(frame, None)
    
    cv2.imshow('Engagement Monitor', frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```
