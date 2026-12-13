
import os
import logging
from typing import Optional

from openai import OpenAI

logger = logging.getLogger(__name__)


class OpenAIService:
    """Handles AI-powered business insights with demo-mode support."""

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.client: Optional[OpenAI] = None

        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)
            logger.info("OpenAI service initialized.")
        else:
            logger.info("OpenAI API key missing. Running in demo mode.")

    @property
    def is_demo_mode(self) -> bool:
        return self.client is None

    def ask(self, question: str) -> str:
        """Generate a business insight from a user's question."""

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        if self.is_demo_mode:
            return (
                "Demo Mode: Your question was received successfully. "
                "Connect an OpenAI API key to enable AI-generated insights. "
                f"Your question: {question.strip()}"
            )

        try:
            response = self.client.responses.create(
                model=self.model,
                instructions=(
                    "You are InsightPulse AI, a business analytics assistant. "
                    "Provide clear, practical, data-conscious business insights. "
                    "Never invent numerical findings."
                ),
                input=question.strip(),
            )

            return response.output_text

        except Exception:
            logger.exception("OpenAI request failed.")
            raise RuntimeError(
                "Unable to generate an AI response. Please try again later."
            )


openai_service = OpenAIService()
