
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class EvaluationResultResponse(BaseModel):
    id: uuid.UUID
    metric_name: str
    score: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EvaluationQuestionResultResponse(BaseModel):
    id: uuid.UUID
    question_id: str
    question: str
    answer: str
    faithfulness_score: float
    answer_relevancy_score: float
    context_precision_score: float
    context_recall_score: float
    latency_seconds: float
    retrieved_context_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EvaluationRunResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None
    status: str
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EvaluationRunListItemResponse(EvaluationRunResponse):
    results: list[EvaluationResultResponse]


class EvaluationRunDetailResponse(EvaluationRunResponse):
    results: list[EvaluationResultResponse]
    question_results: list[EvaluationQuestionResultResponse]


class EvaluationRunListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    runs: list[EvaluationRunListItemResponse]
