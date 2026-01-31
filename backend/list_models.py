"""
List available Gemini models
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from google import genai
from google.genai.types import HttpOptions
from app.core.config import settings

API_KEY = settings.GEMINI_API_KEY

print("Checking available models...")
try:
    client = genai.Client(
        api_key=API_KEY,
        http_options=HttpOptions(api_version="v1alpha")
    )
    
    print("\n✅ Client initialized")
    print("\nListing models (this may take a moment)...")
    
    models = client.models.list()
    
    print("\n📋 Available Models:")
    print("=" * 60)
    
    live_models = []
    for model in models:
        if hasattr(model, 'name'):
            print(f"  - {model.name}")
            if 'live' in model.name.lower() or 'flash' in model.name.lower():
                live_models.append(model.name)
    
    print("\n🎤 Recommended for Live API (with audio support):")
    print("=" * 60)
    if live_models:
        for m in live_models:
            print(f"  ✅ {m}")
    else:
        print("  ℹ️  Try: gemini-2.0-flash-exp or models/gemini-2.0-flash-exp")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
