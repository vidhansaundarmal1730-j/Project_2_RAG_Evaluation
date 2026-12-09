
import json
import logging
import re

from app.services.embedding_service import embedding_service

logger = logging.getLogger(__name__)

METRIC_NAMES = (
    "faithfulness",
    "answer_relevancy",
    "context_precision",
    "context_recall",
)


def _validate_score(score: float) -> float:
    """Validate and normalize a metric score between 0 and 1."""

    score = float(score)

    if not 0.0 <= score <= 1.0:
        raise ValueError("Evaluation score must be between 0 and 1.")

    return round(score, 4)


def _evaluate_with_gemini(prompt: str) -> dict:
    """
    Ask Gemini to evaluate a RAG response and return JSON.
    Uses the shared rate limiter and retry mechanism.
    """

    try:
        response = embedding_service.generate_content(
            prompt=prompt,
            temperature=0.2,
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


def evaluate_all_metrics(
    question: str,
    answer: str,
    contexts: list[str],
    ground_truth: str,
) -> dict[str, float]:
    """
    Evaluate all four RAG metrics using one Gemini request.

    Metrics:
        - Faithfulness
        - Answer relevancy
        - Context precision
        - Context recall
    """

    if not question.strip():
        raise ValueError("Question is required.")

    if not answer.strip():
        raise ValueError("Answer is required.")

    if not ground_truth.strip():
        raise ValueError("Ground truth is required.")

    if not isinstance(contexts, list):
        raise TypeError("Contexts must be a list.")

    valid_contexts = [
        context.strip()
        for context in contexts
        if isinstance(context, str) and context.strip()
    ]

    if not valid_contexts:
        return {
            "faithfulness": 0.0,
            "answer_relevancy": 0.0,
            "context_precision": 0.0,
            "context_recall": 0.0,
        }

    context_text = "\n\n".join(
        f"Context {index}: {context}"
        for index, context in enumerate(valid_contexts, start=1)
    )

    prompt = f"""
You are an expert RAG evaluation judge.

Evaluate the following RAG system response using the
four metrics defined below.

QUESTION:
{question}

GENERATED ANSWER:
{answer}

GROUND TRUTH:
{ground_truth}

RETRIEVED CONTEXTS:
{context_text}

METRIC 1: FAITHFULNESS
Measure whether factual claims in the generated answer
are supported by the retrieved contexts.

- 1.0 means fully supported.
- 0.0 means unsupported.
- Penalize invented or unsupported claims.

METRIC 2: ANSWER RELEVANCY
Measure whether the generated answer directly addresses
the user's question.

- 1.0 means highly relevant.
- 0.0 means completely irrelevant.
- Do not judge factual correctness for this metric.

METRIC 3: CONTEXT PRECISION
Measure how relevant the retrieved contexts are to
answering the question.

- 1.0 means all retrieved contexts are relevant.
- 0.0 means none are relevant.
- Consider the ordering and usefulness of contexts.

METRIC 4: CONTEXT RECALL
Measure how much information from the ground truth
is covered by the retrieved contexts.

- 1.0 means all expected information is covered.
- 0.0 means none is covered.
- Give credit for semantically equivalent information.

IMPORTANT:
- Evaluate each metric independently.
- Do not give identical scores automatically.
- Use the actual question, answer, ground truth and contexts.
- Return scores between 0.0 and 1.0.
- Return only one valid JSON object.
- Do not include Markdown or explanations.

Required JSON format:
{{
    "faithfulness": 0.0,
    "answer_relevancy": 0.0,
    "context_precision": 0.0,
    "context_recall": 0.0
}}
"""

    result = _evaluate_with_gemini(prompt)

    missing_metrics = set(METRIC_NAMES) - result.keys()

    if missing_metrics:
        raise ValueError(
            "Gemini response is missing metrics: "
            + ", ".join(sorted(missing_metrics))
        )

    return {
        metric: _validate_score(result[metric])
        for metric in METRIC_NAMES
    }


def evaluate_faithfulness(
    question: str,
    answer: str,
    contexts: list[str],
) -> float:
    """Measure whether the answer is supported by retrieved context."""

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
- Check whether factual claims are supported by the context.
- Penalize unsupported or invented claims.
- Ignore writing style and grammar.

Return only valid JSON:
{{"score": 0.0}}

The score must be between 0.0 and 1.0.
"""

    result = _evaluate_with_gemini(prompt)
    return _validate_score(result["score"])


def evaluate_answer_relevancy(
    question: str,
    answer: str,
) -> float:
    """Measure how relevant the answer is to the question."""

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

Return only valid JSON:
{{"score": 0.0}}

The score must be between 0.0 and 1.0.
"""

    result = _evaluate_with_gemini(prompt)
    return _validate_score(result["score"])


def evaluate_context_precision(
    question: str,
    contexts: list[str],
) -> float:
    """Measure how many retrieved contexts are relevant."""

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

Return only valid JSON:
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
    """Measure how much expected answer information is retrieved."""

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
- Check which expected facts are covered.
- Give credit for semantically equivalent information.
- Penalize missing expected information.
- Do not require exact wording.

Return only valid JSON:
{{"score": 0.0}}

The score must be between 0.0 and 1.0.
"""

    result = _evaluate_with_gemini(prompt)
    return _validate_score(result["score"])
