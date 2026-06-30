"""
Local fallback assistant — used when the OpenAI API is unavailable.

Design philosophy (mirrors google_maps_service.py):
    If OPENAI_API_KEY is unset *or* the OpenAI call fails at runtime
    (rate-limit, network error, billing), the assistant degrades to a
    keyword-search retriever + rule-based answer generator so the app
    never hard-fails on a missing third-party credential.
"""

import glob
import math
import os
import re
from collections import Counter
from pathlib import Path
from typing import Sequence


# ── Lightweight TF-IDF retriever ─────────────────────────────────────────

_STOP_WORDS = frozenset(
    "a an the is are was were be been being have has had do does did "
    "will would shall should may might can could of in to for on with "
    "at by from as into about between through after before above below "
    "and or not no nor but if then else when where how what which who "
    "whom this that these those it its i me my we our you your he him "
    "his she her they them their".split()
)


def _tokenize(text: str) -> list[str]:
    """Lowercase, strip non-alpha, remove stop words."""
    return [
        w for w in re.findall(r"[a-z0-9]+", text.lower())
        if w not in _STOP_WORDS and len(w) > 1
    ]


def _tf(tokens: list[str]) -> dict[str, float]:
    counts = Counter(tokens)
    total = len(tokens) or 1
    return {t: c / total for t, c in counts.items()}


def _idf(doc_tokens: list[list[str]]) -> dict[str, float]:
    n = len(doc_tokens) or 1
    df: dict[str, int] = {}
    for tokens in doc_tokens:
        for t in set(tokens):
            df[t] = df.get(t, 0) + 1
    return {t: math.log((n + 1) / (d + 1)) + 1 for t, d in df.items()}


def _cosine(v1: dict[str, float], v2: dict[str, float]) -> float:
    keys = set(v1) & set(v2)
    if not keys:
        return 0.0
    dot = sum(v1[k] * v2[k] for k in keys)
    mag1 = math.sqrt(sum(x * x for x in v1.values()))
    mag2 = math.sqrt(sum(x * x for x in v2.values()))
    return dot / (mag1 * mag2) if (mag1 and mag2) else 0.0


# ── Document loading ─────────────────────────────────────────────────────

_CHUNK_SIZE = 500
_CHUNK_OVERLAP = 50
_cached_chunks: list[dict] | None = None


def _chunk_text(text: str) -> list[str]:
    chunks, start = [], 0
    while start < len(text):
        end = min(start + _CHUNK_SIZE, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += _CHUNK_SIZE - _CHUNK_OVERLAP
        if start >= len(text):
            break
    return chunks


def _load_docs_from_disk() -> list[dict]:
    """Load and chunk all .md/.txt/.json files from /docs volume."""
    global _cached_chunks
    if _cached_chunks is not None:
        return _cached_chunks

    docs_dir = "/docs"
    if not os.path.isdir(docs_dir):
        # Fallback for local (non-docker) development
        docs_dir = str(Path(__file__).resolve().parents[2] / "docs")
    if not os.path.isdir(docs_dir):
        _cached_chunks = []
        return _cached_chunks

    chunks = []
    for fpath in glob.glob(os.path.join(docs_dir, "**/*.*"), recursive=True):
        if Path(fpath).suffix.lower() not in {".md", ".txt", ".json"}:
            continue
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                text = f.read().strip()
        except Exception:
            continue
        if not text:
            continue
        source = os.path.relpath(fpath, start=docs_dir)
        for chunk in _chunk_text(text):
            chunks.append({
                "source": source,
                "text": chunk,
                "tokens": _tokenize(chunk),
            })

    _cached_chunks = chunks
    return _cached_chunks


# ── Public API ───────────────────────────────────────────────────────────

def local_search(question: str, top_k: int = 5) -> list[dict]:
    """
    TF-IDF keyword search over the docs/ directory.

    Returns a list of dicts with keys: source, text, similarity.
    Same shape as what query_document_embeddings returns.
    """
    chunks = _load_docs_from_disk()
    if not chunks:
        return []

    q_tokens = _tokenize(question)
    if not q_tokens:
        return []

    all_doc_tokens = [c["tokens"] for c in chunks]
    idf = _idf(all_doc_tokens + [q_tokens])

    q_tf = _tf(q_tokens)
    q_tfidf = {t: q_tf[t] * idf.get(t, 1.0) for t in q_tf}

    scored = []
    for chunk in chunks:
        c_tf = _tf(chunk["tokens"])
        c_tfidf = {t: c_tf[t] * idf.get(t, 1.0) for t in c_tf}
        sim = _cosine(q_tfidf, c_tfidf)
        if sim > 0.01:
            scored.append({
                "source": chunk["source"],
                "text": chunk["text"],
                "similarity": round(sim, 4),
                "metadata": {"path": chunk["source"]},
            })

    scored.sort(key=lambda x: x["similarity"], reverse=True)
    return scored[:top_k]


def local_answer(question: str, user_context: Sequence[str], retrieved_chunks: list[dict]) -> str:
    """
    Rule-based answer generator — synthesizes retrieved docs into a
    coherent response without requiring an LLM.
    """
    if not retrieved_chunks:
        return (
            "I don't have enough information to answer that question. "
            "The knowledge base may not have been populated yet. "
            "Try asking about the API, architecture, setup instructions, "
            "or folder structure of CommuteAI."
        )

    # Build a grounded answer from the retrieved chunks
    parts = []
    parts.append("Based on the CommuteAI documentation:\n")

    for i, chunk in enumerate(retrieved_chunks[:3], 1):
        # Clean up the chunk text for presentation
        text = chunk["text"].strip()
        # Remove markdown formatting noise but keep content
        text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
        text = re.sub(r"```[a-z]*\n?", "", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = text.strip()
        if len(text) > 300:
            # Trim to last complete sentence within 300 chars
            cut = text[:300]
            last_period = cut.rfind(".")
            if last_period > 100:
                text = cut[:last_period + 1]
            else:
                text = cut + "..."
        parts.append(f"[{i}] {text}\n")

    # Add user context if available
    if user_context:
        parts.append("\nRegarding your profile:")
        for ctx in user_context[:3]:
            parts.append(f"  • {ctx}")

    parts.append(
        "\n_(This answer was generated using local keyword search. "
        "For richer responses, configure a valid OpenAI API key with sufficient credits.)_"
    )

    return "\n".join(parts)
