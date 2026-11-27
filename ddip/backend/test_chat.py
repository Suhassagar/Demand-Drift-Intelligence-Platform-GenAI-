import os
from google import genai

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("Set GEMINI_API_KEY before running this test")
client = genai.Client(api_key=api_key)

models_to_test = ['gemini-2.5-flash', 'gemini-2.0-flash', 'gemini-1.5-flash', 'gemini-pro']

for model in models_to_test:
    print(f"Testing model: {model}...")
    try:
        response = client.models.generate_content(
            model=model,
            contents='Say "Hello World!"'
        )
        print(f"[SUCCESS] {model} responded: {response.text}")
        break # Stop on first success
    except Exception as e:
        print(f"[FAILED] {model}: {e}")
