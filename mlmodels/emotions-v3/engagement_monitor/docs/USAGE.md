# Usage Guide

## Getting Started

### 1. Installation

```bash
cd /Users/avinashdevray/drishtikosh/DrishtiKosh/mlmodels/emotions-v3/engagement_monitor
chmod +x setup.sh
./setup.sh
```

This will:
- Create virtual environment
- Install all dependencies
- Download pre-trained models (~500MB, one-time)
- Verify MPS support

### 2. Activate Environment

```bash
source venv_engagement/bin/activate
```

### 3. Run Webcam Monitor

```bash
python apps/webcam_monitor.py
```

## Webcam Monitor

### Controls

| Key | Action |
|-----|--------|
| `q` | Quit application |
| `r` | Reset temporal smoothing |
| `s` | Save screenshot |

### Dashboard Elements

The overlay shows:

1. **Title Bar**: "STUDENT ENGAGEMENT MONITOR"
2. **Current State**: Large text with color-coded state
3. **Probability Bars**: Visual representation of all 4 states
4. **Alerts**: Critical warnings (Frustration >60%, Prolonged Boredom)
5. **Footer**: FPS counter, Understanding status, Current emotion

### Color Coding

- 🟢 **Green**: Engagement
- 🟡 **Yellow**: Confusion
- 🟠 **Orange**: Boredom
- 🔴 **Red**: Frustration

## Configuration

### Environment Variables

Create `.env` from template:

```bash
cp .env.example .env
```

Edit `.env`:

```bash
# Device selection
DEVICE=mps  # Options: mps (M2), cpu, cuda

# Processing parameters
PROCESS_EVERY_N_FRAMES=10  # Higher = faster but less responsive
EMA_ALPHA=0.6              # Smoothing (0.0-1.0, higher = more responsive)
TEMPORAL_HISTORY_SIZE=30   # History window for prolonged detection

# Detection thresholds
FACE_DETECTION_CONFIDENCE=0.5      # MediaPipe confidence (0.0-1.0)
FRUSTRATION_ALERT_THRESHOLD=0.6    # Alert trigger threshold

# Performance
TARGET_FPS=30              # Target frame rate
MAX_RESOLUTION=640x480     # Webcam resolution
```

### Tuning Parameters

**For Better Performance:**
- Increase `PROCESS_EVERY_N_FRAMES` to 15-20
- Reduce `MAX_RESOLUTION` to 320x240

**For Better Accuracy:**
- Decrease `PROCESS_EVERY_N_FRAMES` to 5
- Increase `TEMPORAL_HISTORY_SIZE` to 50
- Decrease `EMA_ALPHA` to 0.4 (more smoothing)

**For Faster Response:**
- Increase `EMA_ALPHA` to 0.8
- Decrease `TEMPORAL_HISTORY_SIZE` to 15

## Testing Different Expressions

### Engagement
- Smile while looking at camera
- Show interest and attention
- Slight head nods

### Confusion
- Furrow brow
- Look puzzled
- Tilt head slightly

### Boredom
- Neutral/tired expression
- Maintain for 20+ frames (2-3 seconds)
- Avoid eye contact

### Frustration
- Angry expression
- Frown deeply
- Tense facial muscles

## Troubleshooting

### No Face Detected

**Causes:**
- Poor lighting
- Face too far from camera
- Face partially occluded

**Solutions:**
- Improve lighting
- Move closer to camera
- Ensure full face is visible
- Lower `FACE_DETECTION_CONFIDENCE` in `.env`

### Jittery Predictions

**Causes:**
- `EMA_ALPHA` too high
- `TEMPORAL_HISTORY_SIZE` too small

**Solutions:**
- Decrease `EMA_ALPHA` to 0.4-0.5
- Increase `TEMPORAL_HISTORY_SIZE` to 40-50

### Slow Performance

**Causes:**
- Processing too many frames
- Other applications using resources
- Thermal throttling

**Solutions:**
- Increase `PROCESS_EVERY_N_FRAMES` to 15-20
- Close other applications
- Ensure good ventilation for M2 Air

## Logs

Logs are saved to `logs/engagement_monitor.log`

View logs:
```bash
tail -f logs/engagement_monitor.log
```

Set log level in `.env`:
```bash
LOG_LEVEL=DEBUG  # Options: DEBUG, INFO, WARNING, ERROR
```

## Screenshots

Screenshots are saved to current directory with timestamp:
```
screenshot_1704912345.jpg
```

## Next Steps

- Integrate with learning platform via API
- Analyze recorded sessions
- Generate engagement reports
- Deploy to production environment
