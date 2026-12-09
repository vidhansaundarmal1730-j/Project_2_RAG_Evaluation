
import logging
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.db.session import get_db
from app.models import EvaluationRun
from app.schemas.evaluation import (
    EvaluationRunDetailResponse,
    EvaluationRunListResponse,
)
from app.services.evaluation_service import run_evaluation

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/evaluations",
    tags=["Evaluations"],
)


class EvaluationRequest(BaseModel):
    name: str = Field(
        default="RAG Evaluation",
        min_length=1,
        max_length=255,
    )

    description: str | None = Field(
        default=None,
        max_length=2000,
    )


@router.post("/run", status_code=status.HTTP_201_CREATED)
def start_evaluation(
    request: EvaluationRequest,
    db: Session = Depends(get_db),  # noqa: B008
):
    """Run the evaluation dataset and save its results."""

    try:
        return run_evaluation(
            db=db,
            name=request.name,
            description=request.description,
        )

    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        logger.exception("Evaluation API request failed.")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Evaluation run failed. Check the backend logs.",
        ) from exc


@router.get(
    "/",
    response_model=EvaluationRunListResponse,
)
def list_evaluation_runs(
    db: Session = Depends(get_db),  # noqa: B008
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    """Return paginated evaluation runs with aggregate metrics."""

    total = db.scalar(
        select(func.count()).select_from(EvaluationRun)
    ) or 0

    statement = (
        select(EvaluationRun)
        .options(selectinload(EvaluationRun.results))
        .order_by(EvaluationRun.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    runs = db.scalars(statement).all()

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "runs": runs,
    }


@router.get(
    "/{run_id}",
    response_model=EvaluationRunDetailResponse,
)
def get_evaluation_run(
    run_id: UUID,
    db: Session = Depends(get_db),  # noqa: B008
):
    """Return one evaluation run with all its results."""

    statement = (
        select(EvaluationRun)
        .options(
            selectinload(EvaluationRun.results),
            selectinload(EvaluationRun.question_results),
        )
        .where(EvaluationRun.id == run_id)
    )

    evaluation_run = db.scalar(statement)

    if evaluation_run is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evaluation run not found.",
        )

    return evaluation_run
