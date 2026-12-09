
import json
import logging
import re

from app.core.config import settings
from app.services.embedding_service import embedding_service

logger = logging.getLogger(__name__)


def _validate_score(score: float) -> float:
    """Validate and normalize a metric score between 0 and 1."""

    score = float(score)

    if not 0.0 <= score <= 1.0:
        raise ValueError("Evaluation score must be between 0 and 1.")

    return round(score, 4)


def _evaluate_with_gemini(prompt: str) -> dict:
    """
    Ask Gemini to evaluate a RAG response and return JSON.
    """

    try:
        response = embedding_service.client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
        )

        response_text = response.text

        if not response_text:
            raise ValueError("Gemini returned an empty evaluation.")

        # Remove Markdown code fences if Gemini includes them.
        response_text = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            response_text.strip(),
            flags=re.IGNORECASE,
        )

        result = json.loads(response_text)

        if not isinstance(result, dict):
            raise TypeError("Gemini returned an invalid JSON object.")

        return result

    except Exception:
        logger.exception("Gemini evaluation failed.")
        raise


def evaluate_faithfulness(
    question: str,
    answer: str,
    contexts: list[str],
) -> float:
    """
    Measure whether the answer is supported by the retrieved context.

    Score:
        1.0 = Fully supported
        0.0 = Not supported
    """

    if not question.strip() or not answer.strip() or not contexts:
        raise ValueError(
            "Question, answer, and contexts are required."
        )

    context = "\n\n".join(contexts)

    prompt = f"""
You are an expert RAG evaluation judge.

Evaluate the faithfulness of the answer using ONLY the
provided context.

Question:
{question}

Context:
{context}

Answer:
{answer}

Instructions:
- Check whether the answer's factual claims are supported
  by the context.
- Penalize unsupported or invented claims.
- Ignore writing style and grammar.

Return only valid JSON in this format:
{{"score": 0.0}}

The score must be between 0.0 and 1.0.
"""

    result = _evaluate_with_gemini(prompt)

    return _validate_score(result["score"])


def evaluate_answer_relevancy(
    question: str,
    answer: str,
) -> float:
    """
    Measure how relevant the generated answer is to the question.

    Score:
        1.0 = Highly relevant
        0.0 = Completely irrelevant
    """

    if not question.strip() or not answer.strip():
        raise ValueError("Question and answer are required.")

    prompt = f"""
You are an expert RAG evaluation judge.

Evaluate how relevant the answer is to the user's question.

Question:
{question}

Answer:
{answer}

Instructions:
- Check whether the answer directly addresses the question.
- Penalize unrelated or unnecessary information.
- Do not evaluate factual correctness.

Return only valid JSON in this format:
{{"score": 0.0}}

The score must be between 0.0 and 1.0.
"""

    result = _evaluate_with_gemini(prompt)

    return _validate_score(result["score"])


def evaluate_context_precision(
    question: str,
    contexts: list[str],
) -> float:
    """
    Measure how many retrieved contexts are relevant to the question.

    Score:
        1.0 = All contexts are relevant
        0.0 = No contexts are relevant
    """

    if not question.strip() or not contexts:
        raise ValueError("Question and contexts are required.")

    numbered_contexts = "\n\n".join(
        f"Context {index}: {context}"
        for index, context in enumerate(contexts, start=1)
    )

    prompt = f"""
You are an expert RAG evaluation judge.

Evaluate the precision of the retrieved contexts.

Question:
{question}

Retrieved contexts:
{numbered_contexts}

Instructions:
- Judge whether each context is useful for answering the question.
- Relevant contexts should receive higher scores.
- Irrelevant contexts should reduce the score.
- Consider the ordering of contexts.

Return only valid JSON in this format:
{{"score": 0.0}}

The score must be between 0.0 and 1.0.
"""

    result = _evaluate_with_gemini(prompt)

    return _validate_score(result["score"])


def evaluate_context_recall(
    question: str,
    contexts: list[str],
    ground_truth: str,
) -> float:
    """
    Measure how much of the expected answer is covered
    by the retrieved contexts.

    Score:
        1.0 = All expected information is covered
        0.0 = No expected information is covered
    """

    if (
        not question.strip()
        or not contexts
        or not ground_truth.strip()
    ):
        raise ValueError(
            "Question, contexts, and ground truth are required."
        )

    context = "\n\n".join(contexts)

    prompt = f"""
You are an expert RAG evaluation judge.

Evaluate how much of the expected answer can be found
in the retrieved contexts.

Question:
{question}

Expected answer (ground truth):
{ground_truth}

Retrieved contexts:
{context}

Instructions:
- Check which facts from the expected answer are covered
  by the retrieved contexts.
- Give credit for semantically equivalent information.
- Penalize missing expected information.
- Do not require exact wording.

Return only valid JSON in this format:
{{"score": 0.0}}

The score must be between 0.0 and 1.0.
"""

    result = _evaluate_with_gemini(prompt)

    return _validate_score(result["score"])
