import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def get_gemini_api_key() -> str | None:
    """Return a configured Gemini key, ignoring common setup placeholders."""
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key.strip() in {
        "",
        "your_gemini_api_key_here",
        "your_google_api_key_here",
    }:
        return None
    return api_key.strip()


def get_gemini_client() -> genai.Client:
    """Create a Gemini client using the private backend API key."""
    api_key = get_gemini_api_key()
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. "
            "Configure it in the project's .env file."
        )

    return genai.Client(api_key=api_key, http_options={"timeout": 30000})
