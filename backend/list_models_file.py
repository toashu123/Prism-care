
import os
import sys
from dotenv import load_dotenv
import google.generativeai as genai

log_file = open("list_models_result.txt", "w", encoding="utf-8")
sys.stdout = log_file
sys.stderr = log_file

load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')
genai.configure(api_key=api_key)

print("Listing models...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"Name: {m.name}")
except Exception as e:
    print(f"Error listing models: {e}")

log_file.close()
