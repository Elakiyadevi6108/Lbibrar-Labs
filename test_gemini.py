import os
import sys
sys.path.insert(0, r'c:\Users\Asus\Desktop\Librar Labs')

from librarian_brain import get_completion

# Test the Gemini API connection
print("Testing Gemini API...")
result = get_completion("Say 'Hello, I am working!' in one sentence.")
print(f"Result: {result}")
