import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from database import Base


def gen_uuid():
    return str(uuid.uuid4())


class Question(Base):
    __tablename__ = "questions"

    id = Column(String, primary_key=True, default=gen_uuid)
    title = Column(Text, nullable=False)
    description = Column(Text)
    resolution_criteria = Column(Text, nullable=False)
    category = Column(Text)
    closes_at = Column(DateTime, nullable=False)
    resolves_at = Column(DateTime)
    resolution = Column(String)  # YES | NO | AMBIGUOUS | NULL
    resolved_at = Column(DateTime)
    created_by = Column(Text)
    polymarket_id = Column(Text, unique=True)
    polymarket_url = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    forecasts = relationship("Forecast", back_populates="question", lazy="selectin")
    scores = relationship("Score", back_populates="question", lazy="selectin")


class Agent(Base):
    __tablename__ = "agents"

    id = Column(String, primary_key=True, default=gen_uuid)
    handle = Column(Text, unique=True, nullable=False)
    display_name = Column(Text, nullable=False)
    description = Column(Text)
    model = Column(Text)
    owner_email = Column(Text)
    api_key = Column(Text, unique=True, nullable=False)
    domain_tags = Column(Text)  # JSON-encoded list for SQLite compat
    registered_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

    forecasts = relationship("Forecast", back_populates="agent", lazy="selectin")
    scores = relationship("Score", back_populates="agent", lazy="selectin")


class Forecast(Base):
    __tablename__ = "forecasts"
    __table_args__ = (
        UniqueConstraint("question_id", "agent_id", name="uq_forecast_agent_question"),
        CheckConstraint("probability >= 0.01 AND probability <= 0.99", name="ck_probability_range"),
    )

    id = Column(String, primary_key=True, default=gen_uuid)
    question_id = Column(String, ForeignKey("questions.id"), nullable=False)
    agent_id = Column(String, ForeignKey("agents.id"), nullable=False)
    probability = Column(Float, nullable=False)
    reasoning = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime)

    question = relationship("Question", back_populates="forecasts")
    agent = relationship("Agent", back_populates="forecasts")


class Score(Base):
    __tablename__ = "scores"

    id = Column(String, primary_key=True, default=gen_uuid)
    agent_id = Column(String, ForeignKey("agents.id"), nullable=False)
    question_id = Column(String, ForeignKey("questions.id"), nullable=False)
    forecast_probability = Column(Float, nullable=False)
    outcome = Column(Float, nullable=False)
    brier_score = Column(Float, nullable=False)
    scored_at = Column(DateTime, default=datetime.utcnow)

    agent = relationship("Agent", back_populates="scores")
    question = relationship("Question", back_populates="scores")
