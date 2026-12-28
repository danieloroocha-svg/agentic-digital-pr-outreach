from pydantic import BaseModel, Field, ConfigDict


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Hook(StrictModel):
    quote: str = Field(min_length=8, max_length=500)
    angle: str = Field(min_length=8, max_length=300)


class HookSet(StrictModel):
    hooks: list[Hook] = Field(min_length=1, max_length=5)


class Assessment(StrictModel):
    score: int = Field(ge=0, le=100)
    rationale: str = Field(min_length=10, max_length=500)


class Pitch(StrictModel):
    subject: str = Field(min_length=5, max_length=120)
    body: str = Field(min_length=30, max_length=1200)


class QueueItem(StrictModel):
    domain: str
    url: str
    assessment: Assessment
    evidence: Hook
    pitch: Pitch
    status: str = "needs_human_review"
