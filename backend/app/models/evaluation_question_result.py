
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.evaluation_run import EvaluationRun


class EvaluationQuestionResult(Base):
    __tablename__ = "evaluation_question_results"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    evaluation_run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("evaluation_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    question_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    question: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    answer: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    faithfulness_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    answer_relevancy_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    context_precision_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    context_recall_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    latency_seconds: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    retrieved_context_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    evaluation_run: Mapped["EvaluationRun"] = relationship(
        "EvaluationRun",
        back_populates="question_results",
    )

    def __repr__(self) -> str:
        return (
            f"<EvaluationQuestionResult("
            f"question_id={self.question_id!r})>"
        )
