import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

print("Listing models containing 'flash' or 'pro'...")
try:
    for model in client.models.list():
        if 'flash' in model.name or 'pro' in model.name:
            print(f"Model Name: {model.name}")
except Exception as e:
    print(f"Error listing models: {e}")
