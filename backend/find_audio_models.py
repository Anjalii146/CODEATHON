"""
Find models that support Live API / audio modalities
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from google import genai
from google.genai.types import HttpOptions
from app.core.config import settings

client = genai.Client(
    api_key=settings.GEMINI_API_KEY,
    http_options=HttpOptions(api_version="v1alpha")
)

print("Finding models with audio/live support...")
print("=" * 70)

models = list(client.models.list())
audio_models = []

for model in models:
    if hasattr(model, 'name'):
        name = model.name
        # Check if model name suggests audio/flash/2.0+
        if 'gemini-2' in name.lower() or 'flash' in name.lower():
            print(f"\n📦 {name}")
            audio_models.append(name)

print("\n" + "=" * 70)
print(f"Found {len(audio_models)} potential models")
print("\n🎯 Recommended for Live API (try these in order):")
print("  1. models/gemini-2.5-flash-preview-04-17-2025-audio-preview")
print("  2. models/gemini-2.0-flash-exp")  
print("  3. models/gemini-1.5-pro")

# Try the audio preview model
print("\n" + "=" * 70)
print("Testing audio model...")
try:
    test_model = "models/gemini-2.5-flash-preview-04-17-2025-audio-preview"
    response = client.models.generate_content(
        model=test_model,
        contents="Say hello"
    )
    print(f"✅ {test_model} WORKS!")
    print(f"   Response: {response.text[:100]}")
except Exception as e:
    print(f"❌ Failed: {str(e)[:200]}")
