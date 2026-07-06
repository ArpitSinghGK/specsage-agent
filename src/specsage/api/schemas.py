from pydantic import BaseModel


class ChatRequest(BaseModel):
    question: str


class SourceSpan(BaseModel):
    id: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceSpan]
