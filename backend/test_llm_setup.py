"""
Quick test script to verify LLM setup
"""
import os
from dotenv import load_dotenv

print("=" * 60)
print("🔍 LLM Configuration Test")
print("=" * 60)

# Load environment variables
load_dotenv()

# Check configuration
api_key = os.getenv('GEMINI_API_KEY', '')
use_llm = os.getenv('USE_LLM', 'false')
model = os.getenv('LLM_MODEL', 'gemini-2.5-flash')

print(f"\n📊 Environment Variables:")
print(f"   API Key Set: {'Yes' if api_key else 'No'}")
if api_key:
    print(f"   API Key (first 20 chars): {api_key[:20]}...")
print(f"   USE_LLM: {use_llm}")
print(f"   LLM_MODEL: {model}")

# Try to import and initialize
print(f"\n📦 Dependencies:")
try:
    import google.generativeai as genai
    print(f"   ✅ google-generativeai installed")
    
    if api_key:
        try:
            genai.configure(api_key=api_key)
            model_obj = genai.GenerativeModel(model)
            print(f"   ✅ Gemini API initialized successfully")
            
            # Try a simple test
            print(f"\n🧪 Testing API with simple prompt...")
            response = model_obj.generate_content("Say 'Hello from Gemini!' in one sentence.")
            print(f"   ✅ API Response: {response.text[:100]}")
            
            print(f"\n" + "=" * 60)
            print(f"✅ LLM Setup Complete - Ready to use!")
            print(f"=" * 60)
            
        except Exception as e:
            print(f"   ❌ API initialization failed: {e}")
            print(f"\n⚠️  Check if your API key is valid")
    else:
        print(f"   ⚠️  API key not set in .env file")
        
except ImportError:
    print(f"   ❌ google-generativeai not installed")
    print(f"   Run: pip install google-generativeai python-dotenv")

print()
