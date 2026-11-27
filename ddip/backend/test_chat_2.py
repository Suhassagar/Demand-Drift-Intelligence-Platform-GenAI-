import os
from google import genai

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("Set GEMINI_API_KEY before running this test")
client = genai.Client(api_key=api_key)

print("Testing gemini-3.5-flash...")
try:
    response = client.models.generate_content(
        model='gemini-3.5-flash',
        contents='Say "Hello World!"'
    )
    print(f"[SUCCESS] {response.text}")
except Exception as e:
    print(f"[FAILED] {e}")
