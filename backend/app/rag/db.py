from sqlalchemy import delete, text
from sqlalchemy.orm import Session

from app.db.models import DocumentEmbedding


def delete_embeddings_for_source(session: Session, source: str) -> None:
    session.execute(delete(DocumentEmbedding).where(DocumentEmbedding.source == source))
    session.commit()


def query_document_embeddings(session: Session, embedding: list[float], top_k: int = 5):
    top_k = max(3, min(top_k, 5))
    sql = text(
        "SELECT id, source, text, metadata, 1 - (embedding <=> :embedding) AS similarity "
        "FROM document_embeddings "
        "ORDER BY similarity DESC "
        "LIMIT :top_k"
    )
    rows = session.execute(sql, {"embedding": embedding, "top_k": top_k}).mappings().all()
    return rows
