
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


# Load backend/.env even when the app is started from the repository root.
BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env")

DEFAULT_MODEL = "openai/gpt-oss-120b"


class GroqConfigurationError(Exception):
    """Raised when Groq is not configured correctly."""


class GroqClient:
    def __init__(self, model=None, client=None):
        self.model = model or os.getenv("GROQ_MODEL", DEFAULT_MODEL)

        if client is not None:
            self.client = client
        else:
            api_key = os.getenv("GROQ_API_KEY")

            if not api_key:
                raise GroqConfigurationError(
                    "GROQ_API_KEY is missing. Add it to backend/.env."
                )

            self.client = Groq(api_key=api_key)

    def generate(
        self,
        system_prompt,
        user_prompt,
        temperature=0.2,
        max_tokens=4000,
    ):
        """Generate a response using Groq."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
                max_completion_tokens=max_tokens,
            )

            content = response.choices[0].message.content

            if not content:
                raise RuntimeError("Groq returned an empty response.")

            return content.strip()

        except Exception as exc:
            raise RuntimeError(f"Groq generation failed: {exc}") from exc


groq_client = None


def get_groq_client():
    """Create the client only when an AI operation is requested."""
    global groq_client

    if groq_client is None:
        groq_client = GroqClient()

    return groq_client
