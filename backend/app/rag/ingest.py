import glob
import os
from pathlib import Path

from sqlalchemy import delete

from app.db.database import SessionLocal
from app.db.models import DocumentEmbedding
from app.rag.client import embed_text

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        chunks.append(text[start:end].strip())
        start += size - overlap
        if start >= len(text):
            break
    return [c for c in chunks if c]


def ingest_documents(directory: str):
    files = glob.glob(os.path.join(directory, "**/*.*"), recursive=True)
    session = SessionLocal()
    try:
        for file_path in files:
            if not Path(file_path).is_file():
                continue
            if Path(file_path).suffix.lower() not in {".md", ".txt", ".json"}:
                continue

            with open(file_path, "r", encoding="utf-8") as f:
                contents = f.read().strip()
            if not contents:
                continue

            source = os.path.relpath(file_path, start=directory)
            session.execute(delete(DocumentEmbedding).where(DocumentEmbedding.source == source))
            session.commit()

            for idx, chunk in enumerate(chunk_text(contents)):
                embedding = embed_text(chunk)
                doc = DocumentEmbedding(
                    source=source,
                    text=chunk,
                    metadata_json={"path": source, "chunk_index": idx},
                    embedding=embedding,
                )
                session.add(doc)
            session.commit()
            print(f"Ingested {source} ({os.path.getsize(file_path)} bytes)")
    finally:
        session.close()


if __name__ == "__main__":
    docs_dir = Path(__file__).resolve().parents[2] / "docs"
    print(f"Ingesting documents from {docs_dir}")
    ingest_documents(str(docs_dir))
