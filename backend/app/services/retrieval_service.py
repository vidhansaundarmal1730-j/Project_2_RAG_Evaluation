from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import Chunk, Document
from app.services.embedding_service import embedding_service


def retrieve_relevant_chunks(
    db: Session,
    query: str,
    top_k: int | None = None,
) -> list[dict]:
    """
    Retrieve the most relevant document chunks
    using PostgreSQL pgvector cosine similarity.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k is None:
        top_k = settings.TOP_K

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    # Step 1: Convert the user's query into an embedding.
    query_embedding = embedding_service.generate_embedding(
        query,
        task_type="RETRIEVAL_QUERY",
    )

    # Step 2: Calculate cosine distance and retrieve
    # the closest document chunks.
    distance = Chunk.embedding.cosine_distance(query_embedding)

    statement = (
        select(Chunk, Document.filename, distance.label("distance"))
        .join(Document, Chunk.document_id == Document.id)
        .where(
            Chunk.embedding.is_not(None),
            Document.status == "completed",
        )
        .order_by(distance)
        .limit(top_k)
    )

    results = db.execute(statement).all()

    # Step 3: Format the retrieved results.
    retrieved_chunks = []

    for chunk, filename, cosine_distance in results:
        retrieved_chunks.append(
            {
                "chunk_id": str(chunk.id),
                "document_id": str(chunk.document_id),
                "filename": filename,
                "content": chunk.content,
                "chunk_index": chunk.chunk_index,
                "similarity_score": round(
                    1 - float(cosine_distance), 4
                ),
            }
        )

    return retrieved_chunks
