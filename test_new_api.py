import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

# Test the new API
print("Testing new google.genai API...")
try:
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    response = client.models.generate_content(
        model="gemini-2.0-flash-exp",
        contents="Say 'Hello from Gemini 2.0!' in one sentence."
    )
    print(f"Success! Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
    print(f"Error type: {type(e)}")
