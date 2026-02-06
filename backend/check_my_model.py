
import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load key from .env
load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')

# Explicitly try to use the PRO model
model_name = "gemini-1.5-pro" 

print("=" * 60)
print(f"🕵️  MANUAL CHECK: access to '{model_name}'")
print("=" * 60)

if not api_key:
    print("❌ API Key not found in .env")
    exit(1)

try:
    print("Connecting to Google API...")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name)
    
    print("Sending request (this proves access)...")
    response = model.generate_content("Confirm your identity.")
    
    print("\n✅ SUCCESS! You HAVE access to Gemini 1.5 Pro.")
    print(f"Response: {response.text}")
    print("=" * 60)
    
except Exception as e:
    print("\n❌ ACCESS DENIED / FAILED")
    print(f"Error details: {e}")
    print("\nPossible reasons:")
    print("1. Your API key is valid but billing is not enabled for Pro.")
    print("2. The model 'gemini-1.5-pro' is not available in your region.")
    print("=" * 60)
