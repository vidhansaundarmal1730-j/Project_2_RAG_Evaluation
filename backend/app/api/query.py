
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.rag_service import generate_rag_answer

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/query", tags=["RAG Query"])


class QueryRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=2000,
        description="Question to ask the RAG system.",
    )


@router.post("/")
def ask_question(
    request: QueryRequest,
    db: Session = Depends(get_db),  # noqa: B008
):
    try:
        result = generate_rag_answer(
            db=db,
            question=request.question,
        )

        return {
            "question": result["question"],
            "answer": result["answer"],
            "sources": result["sources"],
            "latency_seconds": result["latency_seconds"],
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        logger.exception("RAG query failed.")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate an answer.",
        ) from exc
