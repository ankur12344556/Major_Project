
import os
from dotenv import load_dotenv
from google import genai
from pathlib import Path

# Load .env
env_path = Path('.') / '.env'
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GEMINI_API_KEY")

if api_key:
    client = genai.Client(api_key=api_key)
    # Using 'models/' prefix
    for model_name in ['models/gemini-2.0-flash-001', 'models/gemini-1.5-flash', 'models/gemini-flash-latest']:
        try:
            print(f"Trying model: {model_name}")
            response = client.models.generate_content(
                model=model_name,
                contents="Say hello!"
            )
            print(f"Response from {model_name}:", response.text)
            break
        except Exception as e:
            print(f"Error with {model_name}: {e}")
else:
    print("No API Key found in .env")
