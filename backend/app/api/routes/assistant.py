from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from openai import OpenAIError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.api.deps import get_current_user_optional
from app.db.database import get_db
from app.db.models import Analytics, Commute, User
from app.rag.client import embed_text
from app.rag.db import query_document_embeddings
from app.rag.llm import complete_prompt
from app.rag.prompt import build_assistant_prompt
from app.schemas.assistant import AssistantQueryRequest, AssistantResponse, AssistantSource

router = APIRouter(prefix="/assistant", tags=["assistant"])


def _build_user_context(db: Session, user: User | None) -> list[str]:
    if user is None:
        return []

    context = [f"Current user: {user.full_name}."]
    if user.home_address and user.office_address:
        context.append(f"Profile commute: {user.home_address} to {user.office_address}.")
    context.append(f"Preferred mode: {user.preferred_mode.value}.")
    context.append(f"Default arrival time: {user.default_arrival_time.strftime('%H:%M')}.")

    default_commute = (
        db.query(Commute)
        .filter(Commute.user_id == user.id, Commute.is_default.is_(True), Commute.is_active.is_(True))
        .order_by(Commute.updated_at.desc())
        .first()
    )
    if default_commute:
        context.append(
            "Default saved commute: "
            f"{default_commute.origin_address} to {default_commute.destination_address} "
            f"by {default_commute.transport_mode.value}, arriving at "
            f"{default_commute.desired_arrival_time.strftime('%H:%M')}."
        )

    recent = (
        db.query(Analytics)
        .filter(
            Analytics.user_id == user.id,
            Analytics.period_date >= date.today() - timedelta(days=30),
        )
        .order_by(Analytics.period_date.desc())
        .limit(30)
        .all()
    )
    if recent:
        trips = sum(row.trips_count for row in recent)
        saved = sum(row.minutes_saved for row in recent)
        durations = [row.avg_duration_min for row in recent if row.avg_duration_min is not None]
        avg_duration = sum(durations) / len(durations) if durations else None
        summary = f"Recent 30-day trend: {trips} trips and {saved:.0f} minutes saved"
        if avg_duration is not None:
            summary += f", with {avg_duration:.0f} minutes average commute time"
        context.append(summary + ".")

    return context


@router.post("/query", response_model=AssistantResponse)
def query_assistant(
    payload: AssistantQueryRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    if not settings.OPENAI_API_KEY:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                            detail="OpenAI API key is not configured")

    try:
        question_embedding = embed_text(payload.question.strip())
        rows = query_document_embeddings(db, question_embedding, top_k=payload.top_k)
        prompt = build_assistant_prompt(
            question=payload.question.strip(),
            user_context=_build_user_context(db, current_user),
            retrieved_chunks=rows,
        )
        answer = complete_prompt(prompt)
    except OpenAIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The assistant model is temporarily unavailable",
        ) from exc

    sources = [
        AssistantSource(
            source=row["source"],
            text=row["text"],
            similarity=float(row["similarity"]) if row["similarity"] is not None else None,
        )
        for row in rows
    ] if payload.include_sources else []

    return AssistantResponse(answer=answer, sources=sources)
