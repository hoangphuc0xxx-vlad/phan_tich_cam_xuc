import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai


load_dotenv(Path(__file__).resolve().parent.parent / ".env")

try:
    with genai.Client(api_key=os.getenv("GEMINI_API_KEY", "")) as client:
        names = [model.name for model in client.models.list() if "flash" in model.name.lower()]
except Exception as exc:
    print(f"Could not list models: {type(exc).__name__}; status={getattr(exc, 'code', None)}")
    sys.exit(1)

print("\n".join(names[:30]))
