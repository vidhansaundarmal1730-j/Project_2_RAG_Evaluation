
import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from statistics import mean

from sqlalchemy.orm import Session

from app.evaluation.metrics import evaluate_all_metrics
from app.models import (
    EvaluationQuestionResult,
    EvaluationResult,
    EvaluationRun,
)
from app.services.rag_service import generate_rag_answer

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DEFAULT_DATASET_PATH = (
    PROJECT_ROOT / "datasets" / "rag_evaluation_dataset.json"
)


def load_evaluation_dataset(
    dataset_path: Path = DEFAULT_DATASET_PATH,
) -> list[dict]:
    """Load and validate the RAG evaluation dataset."""

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Evaluation dataset not found: {dataset_path}"
        )

    with dataset_path.open("r", encoding="utf-8-sig") as file:
        dataset = json.load(file)

    if not isinstance(dataset, list) or not dataset:
        raise ValueError(
            "Evaluation dataset must be a non-empty JSON list."
        )

    required_fields = {"id", "question", "ground_truth"}

    for index, item in enumerate(dataset):
        if not isinstance(item, dict):
            raise TypeError(
                f"Dataset item {index} must be a JSON object."
            )

        missing_fields = required_fields - item.keys()

        if missing_fields:
            raise ValueError(
                f"Dataset item {index} is missing fields: "
                f"{', '.join(sorted(missing_fields))}"
            )

        if not all(
            isinstance(item[field], str) and item[field].strip()
            for field in required_fields
        ):
            raise ValueError(
                f"Dataset item {index} contains an empty or invalid field."
            )

    return dataset


def run_evaluation(
    db: Session,
    name: str = "RAG Evaluation",
    description: str | None = None,
    dataset_path: Path = DEFAULT_DATASET_PATH,
) -> dict:
    """
    Run the RAG pipeline against an evaluation dataset.

    Uses one combined Gemini evaluation call per question
    to calculate all four RAG metrics.
    """

    if not name or not name.strip():
        raise ValueError("Evaluation run name cannot be empty.")

    dataset = load_evaluation_dataset(dataset_path)

    evaluation_run = EvaluationRun(
        name=name.strip(),
        description=description,
        status="running",
        started_at=datetime.now(UTC),
    )

    db.add(evaluation_run)
    db.commit()
    db.refresh(evaluation_run)

    run_id = evaluation_run.id

    metric_names = [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall",
    ]

    question_results = []

    try:
        for item in dataset:
            question = item["question"]
            ground_truth = item["ground_truth"]

            logger.info(
                "Evaluating question %s: %s",
                item["id"],
                question,
            )

            # Generate the RAG answer.
            rag_result = generate_rag_answer(
                db=db,
                question=question,
            )

            answer = rag_result["answer"]
            sources = rag_result["sources"]

            contexts = [
                source["content"]
                for source in sources
                if source.get("content")
            ]

            # Calculate all four metrics in one Gemini request.
            scores = evaluate_all_metrics(
                question=question,
                answer=answer,
                contexts=contexts,
                ground_truth=ground_truth,
            )

            faithfulness = scores["faithfulness"]
            answer_relevancy = scores["answer_relevancy"]
            context_precision = scores["context_precision"]
            context_recall = scores["context_recall"]

            latency = rag_result["latency_seconds"]

            # Save individual question results in PostgreSQL.
            db.add(
                EvaluationQuestionResult(
                    evaluation_run_id=run_id,
                    question_id=item["id"],
                    question=question,
                    answer=answer,
                    faithfulness_score=faithfulness,
                    answer_relevancy_score=answer_relevancy,
                    context_precision_score=context_precision,
                    context_recall_score=context_recall,
                    latency_seconds=latency,
                    retrieved_context_count=len(contexts),
                )
            )

            question_results.append({
                "question_id": item["id"],
                "question": question,
                "answer": answer,
                "scores": scores,
                "latency_seconds": latency,
                "retrieved_context_count": len(contexts),
            })

            logger.info(
                "Question %s completed. Scores: %s",
                item["id"],
                scores,
            )

        # Calculate average scores across the dataset.
        aggregate_scores = {
            metric_name: round(
                mean(
                    result["scores"][metric_name]
                    for result in question_results
                ),
                4,
            )
            for metric_name in metric_names
        }

        average_latency = round(
            mean(
                result["latency_seconds"]
                for result in question_results
            ),
            4,
        )

        # Save aggregate metric results in PostgreSQL.
        for metric_name, score in aggregate_scores.items():
            db.add(
                EvaluationResult(
                    evaluation_run_id=run_id,
                    metric_name=metric_name,
                    score=score,
                )
            )

        db.add(
            EvaluationResult(
                evaluation_run_id=run_id,
                metric_name="average_latency_seconds",
                score=average_latency,
            )
        )

        evaluation_run = db.get(EvaluationRun, run_id)
        evaluation_run.status = "completed"
        evaluation_run.completed_at = datetime.now(UTC)

        db.commit()

        return {
            "evaluation_run_id": str(run_id),
            "name": name,
            "status": "completed",
            "total_questions": len(dataset),
            "aggregate_scores": aggregate_scores,
            "average_latency_seconds": average_latency,
            "question_results": question_results,
        }

    except Exception:
        db.rollback()

        logger.exception(
            "Evaluation run %s failed.",
            run_id,
        )

        failed_run = db.get(EvaluationRun, run_id)

        if failed_run is not None:
            failed_run.status = "failed"
            failed_run.completed_at = datetime.now(UTC)
            db.commit()

        raise
