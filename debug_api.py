import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("GEMINI_API_KEY")
print(f"API Key found: {key[:5]}...{key[-5:]}" if key else "API Key NOT found")

genai.configure(api_key=key)

model_name = "gemini-1.5-flash"
print(f"Testing model: {model_name}")

try:
    model = genai.GenerativeModel(model_name)
    response = model.generate_content("Say 'Gemini is working!'")
    print(f"Success! Response: {response.text}")
except Exception as e:
    print(f"\nFAILED!")
    print(f"Error Type: {type(e).__name__}")
    print(f"Error Message: {e}")
