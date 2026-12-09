
import json
import uuid
from unittest.mock import MagicMock

import pytest
from app.models import (
    EvaluationQuestionResult,
    EvaluationResult,
    EvaluationRun,
)
from app.services import evaluation_service


def test_load_evaluation_dataset(tmp_path):
    dataset_file = tmp_path / "test_dataset.json"

    dataset_file.write_text(
        json.dumps([
            {
                "id": "Q001",
                "question": "What is RAG?",
                "ground_truth": "Retrieval-Augmented Generation.",
            }
        ]),
        encoding="utf-8",
    )

    dataset = evaluation_service.load_evaluation_dataset(dataset_file)

    assert len(dataset) == 1
    assert dataset[0]["id"] == "Q001"


def test_load_evaluation_dataset_rejects_invalid_item(tmp_path):
    dataset_file = tmp_path / "invalid_dataset.json"

    dataset_file.write_text(
        json.dumps(["invalid item"]),
        encoding="utf-8",
    )

    with pytest.raises(TypeError):
        evaluation_service.load_evaluation_dataset(dataset_file)


def test_run_evaluation_saves_question_and_aggregate_results(
    tmp_path,
    monkeypatch,
):
    dataset_file = tmp_path / "test_dataset.json"

    dataset_file.write_text(
        json.dumps([
            {
                "id": "Q001",
                "question": "What is RAG?",
                "ground_truth": "Retrieval-Augmented Generation.",
            }
        ]),
        encoding="utf-8",
    )

    db = MagicMock()
    added_runs = []

    def mock_add(obj):
        if isinstance(obj, EvaluationRun):
            if obj.id is None:
                obj.id = uuid.uuid4()

            added_runs.append(obj)

    db.add.side_effect = mock_add

    db.get.side_effect = (
        lambda model, run_id: added_runs[0]
    )

    monkeypatch.setattr(
        evaluation_service,
        "generate_rag_answer",
        lambda **kwargs: {
            "question": "What is RAG?",
            "answer": "RAG means Retrieval-Augmented Generation.",
            "sources": [
                {
                    "content": "RAG means Retrieval-Augmented Generation."
                }
            ],
            "latency_seconds": 1.5,
        },
    )

    monkeypatch.setattr(
        evaluation_service,
        "evaluate_faithfulness",
        lambda **kwargs: 0.9,
    )

    monkeypatch.setattr(
        evaluation_service,
        "evaluate_answer_relevancy",
        lambda **kwargs: 0.8,
    )

    monkeypatch.setattr(
        evaluation_service,
        "evaluate_context_precision",
        lambda **kwargs: 0.7,
    )

    monkeypatch.setattr(
        evaluation_service,
        "evaluate_context_recall",
        lambda **kwargs: 0.6,
    )

    result = evaluation_service.run_evaluation(
        db=db,
        name="Test Evaluation",
        dataset_path=dataset_file,
    )

    assert result["status"] == "completed"
    assert result["total_questions"] == 1

    assert result["aggregate_scores"] == {
        "faithfulness": 0.9,
        "answer_relevancy": 0.8,
        "context_precision": 0.7,
        "context_recall": 0.6,
    }

    assert result["average_latency_seconds"] == 1.5

    assert len(result["question_results"]) == 1
    assert added_runs[0].status == "completed"

    added_objects = [
        call.args[0]
        for call in db.add.call_args_list
    ]

    # Verify individual question results.
    saved_question_results = [
        obj
        for obj in added_objects
        if isinstance(obj, EvaluationQuestionResult)
    ]

    assert len(saved_question_results) == 1

    question_result = saved_question_results[0]

    assert question_result.evaluation_run_id == added_runs[0].id
    assert question_result.question_id == "Q001"
    assert question_result.question == "What is RAG?"
    assert question_result.answer == (
        "RAG means Retrieval-Augmented Generation."
    )
    assert question_result.faithfulness_score == 0.9
    assert question_result.answer_relevancy_score == 0.8
    assert question_result.context_precision_score == 0.7
    assert question_result.context_recall_score == 0.6
    assert question_result.latency_seconds == 1.5
    assert question_result.retrieved_context_count == 1

    # Verify aggregate metric results.
    saved_results = [
        obj
        for obj in added_objects
        if isinstance(obj, EvaluationResult)
    ]

    assert len(saved_results) == 5

    saved_metric_names = {
        item.metric_name for item in saved_results
    }

    assert saved_metric_names == {
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall",
        "average_latency_seconds",
    }
