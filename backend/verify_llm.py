
import os
import sys
from dotenv import load_dotenv
import google.generativeai as genai

# Redirect stdout/stderr to a file with utf-8 encoding
log_file = open("llm_test_result.txt", "w", encoding="utf-8")
sys.stdout = log_file
sys.stderr = log_file

print("=" * 60)
print("🔍 LLM Verification Test")
print("=" * 60)

load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')
model_name = os.getenv('LLM_MODEL', 'gemini-pro')

print(f"API Key present: {bool(api_key)}")
print(f"Model Name: {model_name}")

if not api_key:
    print("❌ No API key found")
    sys.exit(1)

try:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name)
    print("✅ Model initialized")
    
    print("Sending request...")
    response = model.generate_content("Hello! Are you working?")
    print(f"✅ Response received: {response.text}")

except Exception as e:
    print(f"❌ Error: {e}")

log_file.close()
