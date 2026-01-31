#!/bin/bash

echo "🚀 Setting up Student Engagement Monitor..."
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv_engagement
source venv_engagement/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Verify PyTorch MPS support
echo ""
echo "🔍 Verifying Apple Silicon GPU support..."
python3 << EOF
import torch
print(f"PyTorch version: {torch.__version__}")
print(f"MPS available: {torch.backends.mps.is_available()}")
print(f"MPS built: {torch.backends.mps.is_built()}")
if torch.backends.mps.is_available():
    print("✅ Metal Performance Shaders (GPU) is available!")
else:
    print("⚠️  MPS not available, will use CPU only")
EOF

# Create necessary directories
echo ""
echo "📁 Creating project directories..."
mkdir -p logs
mkdir -p models/cache
mkdir -p data/samples

# Download models (will be cached by Hugging Face)
echo ""
echo "📥 Pre-downloading models (one-time, ~500MB)..."
python3 << EOF
from transformers import AutoModelForImageClassification, AutoImageProcessor
import torch

print("Downloading model 1: gowdaman/gowdaman-emotion-detection...")
model1 = AutoModelForImageClassification.from_pretrained(
    "gowdaman/gowdaman-emotion-detection"
)
processor1 = AutoImageProcessor.from_pretrained(
    "gowdaman/gowdaman-emotion-detection"
)
print("✅ Model 1 downloaded")

print("\nDownloading model 2: tomas-gajarsky/facetorch-fer-efficientnet-b0...")
model2 = AutoModelForImageClassification.from_pretrained(
    "tomas-gajarsky/facetorch-fer-efficientnet-b0"
)
processor2 = AutoImageProcessor.from_pretrained(
    "tomas-gajarsky/facetorch-fer-efficientnet-b0"
)
print("✅ Model 2 downloaded")

print("\n✅ All models cached successfully!")
EOF

echo ""
echo "✅ Setup complete!"
echo ""
echo "To activate the environment, run:"
echo "  source venv_engagement/bin/activate"
echo ""
echo "To start the webcam monitor, run:"
echo "  python apps/webcam_monitor.py"
