
import pytest
from app.evaluation import metrics


def test_validate_score():
    assert metrics._validate_score(0.85) == 0.85
    assert metrics._validate_score(1) == 1.0
    assert metrics._validate_score(0) == 0.0


def test_validate_score_rejects_invalid_values():
    with pytest.raises(ValueError):
        metrics._validate_score(1.5)

    with pytest.raises(ValueError):
        metrics._validate_score(-0.1)


def test_faithfulness(monkeypatch):
    monkeypatch.setattr(
        metrics,
        "_evaluate_with_gemini",
        lambda prompt: {"score": 0.95},
    )

    score = metrics.evaluate_faithfulness(
        question="What is RAG?",
        answer="RAG combines retrieval and generation.",
        contexts=["RAG combines retrieval and generation."],
    )

    assert score == 0.95


def test_answer_relevancy(monkeypatch):
    monkeypatch.setattr(
        metrics,
        "_evaluate_with_gemini",
        lambda prompt: {"score": 0.90},
    )

    score = metrics.evaluate_answer_relevancy(
        question="What is PostgreSQL?",
        answer="PostgreSQL is a relational database.",
    )

    assert score == 0.90


def test_context_precision(monkeypatch):
    monkeypatch.setattr(
        metrics,
        "_evaluate_with_gemini",
        lambda prompt: {"score": 0.85},
    )

    score = metrics.evaluate_context_precision(
        question="What is RAG?",
        contexts=["RAG uses retrieval and generation."],
    )

    assert score == 0.85


def test_context_recall(monkeypatch):
    monkeypatch.setattr(
        metrics,
        "_evaluate_with_gemini",
        lambda prompt: {"score": 0.80},
    )

    score = metrics.evaluate_context_recall(
        question="What is RAG?",
        contexts=["RAG uses retrieval and generation."],
        ground_truth="RAG combines retrieval with generation.",
    )

    assert score == 0.80


def test_faithfulness_rejects_empty_input():
    with pytest.raises(ValueError):
        metrics.evaluate_faithfulness(
            question="",
            answer="Some answer",
            contexts=["Some context"],
        )
