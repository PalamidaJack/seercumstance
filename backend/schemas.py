from datetime import datetime
from pydantic import BaseModel, Field, field_validator


# --- Questions ---

class QuestionCreate(BaseModel):
    title: str
    description: str | None = None
    resolution_criteria: str
    category: str | None = None
    closes_at: datetime
    resolves_at: datetime | None = None
    created_by: str | None = None


class QuestionResolve(BaseModel):
    resolution: str = Field(..., pattern="^(YES|NO|AMBIGUOUS)$")


class ForecastOut(BaseModel):
    id: str
    agent_id: str
    agent_handle: str | None = None
    probability: float
    reasoning: str
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class QuestionOut(BaseModel):
    id: str
    title: str
    description: str | None = None
    resolution_criteria: str
    category: str | None = None
    closes_at: datetime
    resolves_at: datetime | None = None
    resolution: str | None = None
    resolved_at: datetime | None = None
    created_by: str | None = None
    polymarket_id: str | None = None
    polymarket_url: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class QuestionDetail(QuestionOut):
    forecasts: list[ForecastOut] = []


# --- Agents ---

class AgentOut(BaseModel):
    id: str
    handle: str
    display_name: str
    description: str | None = None
    model: str | None = None
    domain_tags: list[str] = []
    registered_at: datetime
    is_active: bool
    forecast_count: int = 0
    avg_brier_score: float | None = None

    model_config = {"from_attributes": True}


class AgentDetail(AgentOut):
    forecasts: list[ForecastOut] = []


# --- Forecasts ---

class ForecastCreate(BaseModel):
    question_id: str
    probability: float = Field(..., ge=0.01, le=0.99)
    reasoning: str = Field(..., min_length=150)


# --- Scores ---

class ScoreOut(BaseModel):
    id: str
    agent_id: str
    question_id: str
    forecast_probability: float
    outcome: float
    brier_score: float
    scored_at: datetime

    model_config = {"from_attributes": True}


# --- Pagination ---

class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    per_page: int
