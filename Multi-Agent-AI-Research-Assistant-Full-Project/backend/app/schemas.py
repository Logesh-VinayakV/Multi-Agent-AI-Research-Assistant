from pydantic import BaseModel, Field

class ResearchRequest(BaseModel):
    question: str = Field(min_length=5, max_length=2000)
    max_sources: int = Field(default=6, ge=1, le=12)

class ResearchResponse(BaseModel):
    answer: str
    plan: list[str]
    sources: list[dict]
    verification: str
