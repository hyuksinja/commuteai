from sqlalchemy import Column, DateTime, JSON, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import declarative_base

from app.db.database import Base


class DocumentEmbedding(Base):
    __tablename__ = "document_embeddings"

    id = Column(UUID(as_uuid=True), primary_key=True)
    source = Column(String(255), nullable=False)
    text = Column(String, nullable=False)
    metadata_json = Column("metadata", JSONB)
    embedding = Column(JSONB)
    created_at = Column(DateTime(timezone=True))
