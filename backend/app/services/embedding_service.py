import logging

from google import genai
from google.genai import types

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Generate text embeddings using Google's Gemini API."""

    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not configured.")

        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

        self.model = settings.EMBEDDING_MODEL
        self.dimensions = settings.EMBEDDING_DIMENSIONS

    def generate_embedding(
        self,
        text: str,
        task_type: str = "RETRIEVAL_DOCUMENT",
    ) -> list[float]:
        """Generate an embedding vector for a text input."""

        if not text or not text.strip():
            raise ValueError("Text cannot be empty.")

        try:
            response = self.client.models.embed_content(
                model=self.model,
                contents=text,
                config=types.EmbedContentConfig(
                    output_dimensionality=self.dimensions,
                    task_type=task_type,
                ),
            )

            if not response.embeddings:
                raise ValueError("Gemini returned no embedding.")

            embedding = response.embeddings[0].values

            if embedding is None:
                raise ValueError(
                    "Gemini returned an empty embedding vector."
                )

            if len(embedding) != self.dimensions:
                raise ValueError(
                    f"Expected {self.dimensions} dimensions, "
                    f"received {len(embedding)}."
                )

            return [float(value) for value in embedding]

        except Exception:
            logger.exception("Embedding generation failed.")
            raise


embedding_service = EmbeddingService()
