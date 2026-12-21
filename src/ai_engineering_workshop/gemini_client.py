import os

from dotenv import load_dotenv
from google import genai

# GEMINI_MODEL = "gemini-4-hydrogen"
GEMINI_MODEL = "gemini-3.8-flash"


def create_gemini_client() -> genai.Client:
    """Create an authenticated Gemini API client."""
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not configured.")

    return genai.Client(api_key=api_key)
