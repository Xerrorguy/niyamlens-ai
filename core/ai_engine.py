
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()


def get_ai_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    return genai.Client(api_key=api_key)


def get_model_name():
    return os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )
