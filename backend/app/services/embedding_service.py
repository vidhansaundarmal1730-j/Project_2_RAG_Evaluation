
import logging
import threading
import time

from google import genai
from google.genai import types
from tenacity import (
    before_sleep_log,
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_random_exponential,
)

from app.core.config import settings

logger = logging.getLogger(__name__)

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
MIN_REQUEST_INTERVAL = 4.5

DAILY_QUOTA_INDICATORS = (
    "per day",
    "per_day",
    "daily limit",
    "daily quota",
    "requests per day",
    "perday",
)


def is_retryable_gemini_error(exception: Exception) -> bool:
    """Retry temporary Gemini errors, but not exhausted daily quotas."""

    status_code = getattr(exception, "code", None)

    if status_code is None:
        status_code = getattr(exception, "status_code", None)

    if status_code is None:
        response = getattr(exception, "response", None)
        status_code = getattr(response, "status_code", None)

    if status_code not in RETRYABLE_STATUS_CODES:
        return False

    error_message = str(exception).lower()

    if status_code == 429 and any(
        indicator in error_message
        for indicator in DAILY_QUOTA_INDICATORS
    ):
        logger.error(
            "Gemini daily quota exhausted. Skipping automatic retries."
        )
        return False

    return True


class EmbeddingService:
    """Generate embeddings and rate-limited Gemini content."""

    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not configured.")

        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

        self.model = settings.EMBEDDING_MODEL
        self.dimensions = settings.EMBEDDING_DIMENSIONS

        self._generation_lock = threading.Lock()
        self._last_generation_request = 0.0

    @retry(
        retry=retry_if_exception(is_retryable_gemini_error),
        wait=wait_random_exponential(multiplier=2, max=30),
        stop=stop_after_attempt(3),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True,
    )
    def generate_content(
        self,
        prompt: str,
        temperature: float = 0.2,
    ):
        """Generate content with shared request pacing and retries."""

        with self._generation_lock:
            elapsed = (
                time.monotonic() - self._last_generation_request
            )

            remaining = MIN_REQUEST_INTERVAL - elapsed

            if remaining > 0:
                time.sleep(remaining)

            self._last_generation_request = time.monotonic()

            return self.client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=temperature,
                ),
            )

    def generate_embedding(
        self,
        text: str,
        task_type: str = "RETRIEVAL_DOCUMENT",
    ) -> list[float]:
        """Generate a text embedding vector."""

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
