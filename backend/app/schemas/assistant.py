from pydantic import BaseModel, Field


class AssistantQueryRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    top_k: int = Field(default=5, ge=3, le=5)
    include_sources: bool = True


class AssistantSource(BaseModel):
    source: str
    text: str
    similarity: float | None = None


class AssistantResponse(BaseModel):
    answer: str
    sources: list[AssistantSource] = Field(default_factory=list)
