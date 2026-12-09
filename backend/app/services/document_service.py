from sqlalchemy.orm import Session

from app.models import Chunk, Document
from app.services.document_processor import (
    extract_text,
    split_text_into_chunks,
)
from app.services.embedding_service import embedding_service


def process_and_store_document(
    db: Session,
    filename: str,
    file_content: bytes,
) -> Document:
    """
    Extract text, generate embeddings for its chunks,
    and store everything in PostgreSQL.
    """

    try:
        # Step 1: Extract text from the uploaded file.
        extracted_text = extract_text(
            filename=filename,
            file_content=file_content,
        )

        # Step 2: Split extracted text into chunks.
        text_chunks = split_text_into_chunks(extracted_text)

        if not text_chunks:
            raise ValueError(
                "The document did not produce any text chunks."
            )

        # Step 3: Create the document record.
        document = Document(
            filename=filename,
            file_type=filename.rsplit(".", 1)[-1].lower(),
            status="processing",
        )

        db.add(document)
        db.flush()

        # Step 4: Generate embeddings and create chunk records.
        chunk_records = []

        for index, chunk_text in enumerate(text_chunks):
            embedding = embedding_service.generate_embedding(
                chunk_text
            )

            chunk = Chunk(
                document_id=document.id,
                content=chunk_text,
                chunk_index=index,
                embedding=embedding,
            )

            chunk_records.append(chunk)

        # Step 5: Add all chunks to the database.
        db.add_all(chunk_records)

        # Step 6: Mark document processing as complete.
        document.status = "completed"

        # Step 7: Commit document, chunks, and embeddings.
        db.commit()
        db.refresh(document)

        return document

    except Exception:
        db.rollback()
        raise
