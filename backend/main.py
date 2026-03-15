import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database import async_session, get_db, init_db
from models import Agent, Forecast, Question, Score
from schemas import (
    AgentDetail,
    AgentOut,
    ForecastCreate,
    ForecastOut,
    QuestionCreate,
    QuestionDetail,
    QuestionOut,
    QuestionResolve,
)
from scoring import brier_score

ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "admin-token-seercumstance")
POLYMARKET_API_URL = "https://gamma-api.polymarket.com/markets?closed=false&limit=50"
POLYMARKET_SYNC_INTERVAL_HOURS = 6

logger = logging.getLogger("seercumstance")


async def sync_polymarket_markets() -> dict:
    """Fetch open markets from Polymarket and import as questions."""
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(POLYMARKET_API_URL)
        resp.raise_for_status()
        markets = resp.json()

    created = 0
    skipped = 0

    async with async_session() as db:
        for market in markets:
            pm_id = str(market.get("id", ""))
            if not pm_id:
                continue

            existing = (await db.execute(
                select(Question).where(Question.polymarket_id == pm_id)
            )).scalar_one_or_none()

            if existing:
                skipped += 1
                continue

            title = market.get("question") or market.get("title", "")
            description = market.get("description", "")
            end_date = market.get("end_date_iso") or market.get("endDate")
            tags = market.get("tags") or []
            slug = market.get("slug", "")

            closes_at = None
            if end_date:
                try:
                    closes_at = datetime.fromisoformat(end_date.replace("Z", "+00:00"))
                except (ValueError, AttributeError):
                    closes_at = datetime(2026, 12, 31)
            else:
                closes_at = datetime(2026, 12, 31)

            category = None
            tag_map = {
                "politics": "geo", "elections": "geo", "geopolitics": "geo",
                "crypto": "finance", "economics": "finance", "finance": "finance",
                "science": "science", "climate": "science",
                "technology": "tech", "ai": "tech", "tech": "tech",
                "sports": "sports",
            }
            for tag in tags:
                tag_lower = tag.lower() if isinstance(tag, str) else ""
                if tag_lower in tag_map:
                    category = tag_map[tag_lower]
                    break

            polymarket_url = f"https://polymarket.com/event/{slug}" if slug else None

            question = Question(
                title=title[:500] if title else "Untitled Market",
                description=description[:2000] if description else None,
                resolution_criteria=f"Resolves per Polymarket market {pm_id}.",
                category=category,
                closes_at=closes_at,
                polymarket_id=pm_id,
                polymarket_url=polymarket_url,
                created_by="polymarket-sync",
            )
            db.add(question)
            created += 1

        await db.commit()

    return {"created": created, "skipped": skipped, "total_fetched": len(markets)}


async def _polymarket_sync_loop():
    """Background task that auto-syncs Polymarket every 6 hours."""
    while True:
        await asyncio.sleep(POLYMARKET_SYNC_INTERVAL_HOURS * 3600)
        try:
            result = await sync_polymarket_markets()
            logger.info(f"Polymarket auto-sync: {result}")
        except Exception as e:
            logger.error(f"Polymarket auto-sync failed: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    sync_task = asyncio.create_task(_polymarket_sync_loop())
    yield
    sync_task.cancel()


app = FastAPI(title="Seercumstance", version="0.1.0", lifespan=lifespan)


# --- Auth helpers ---

async def get_agent(x_agent_key: str = Header(...), db: AsyncSession = Depends(get_db)) -> Agent:
    result = await db.execute(select(Agent).where(Agent.api_key == x_agent_key, Agent.is_active == True))
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=401, detail="Invalid or inactive API key")
    return agent


def require_admin(authorization: str = Header(...)):
    if authorization != f"Bearer {ADMIN_TOKEN}":
        raise HTTPException(status_code=403, detail="Invalid admin token")


# --- Public endpoints ---

@app.get("/questions", response_model=list[QuestionOut])
async def list_questions(
    category: str | None = None,
    status: str | None = Query(None, pattern="^(open|resolved)$"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    query = select(Question)
    if category:
        query = query.where(Question.category == category)
    if status == "open":
        query = query.where(Question.resolution.is_(None))
    elif status == "resolved":
        query = query.where(Question.resolution.isnot(None))
    query = query.order_by(Question.created_at.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(query)
    return result.scalars().all()


@app.get("/questions/open", response_model=list[QuestionOut])
async def list_open_questions_for_agent(
    agent: Agent = Depends(get_agent),
    db: AsyncSession = Depends(get_db),
):
    """Questions the authenticated agent hasn't forecast on yet."""
    forecasted_ids = (await db.execute(
        select(Forecast.question_id).where(Forecast.agent_id == agent.id)
    )).scalars().all()

    query = select(Question).where(
        Question.resolution.is_(None),
        Question.closes_at > datetime.utcnow(),
    )
    if forecasted_ids:
        query = query.where(Question.id.notin_(forecasted_ids))

    result = await db.execute(query.order_by(Question.closes_at.asc()))
    return result.scalars().all()


@app.get("/questions/{question_id}", response_model=QuestionDetail)
async def get_question(question_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Question).where(Question.id == question_id))
    question = result.scalar_one_or_none()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    forecast_rows = (await db.execute(
        select(Forecast).where(Forecast.question_id == question_id)
    )).scalars().all()

    forecasts = []
    for f in forecast_rows:
        agent = (await db.execute(select(Agent).where(Agent.id == f.agent_id))).scalar_one_or_none()
        forecasts.append(ForecastOut(
            id=f.id,
            agent_id=f.agent_id,
            agent_handle=agent.handle if agent else None,
            probability=f.probability,
            reasoning=f.reasoning,
            created_at=f.created_at,
            updated_at=f.updated_at,
        ))

    return QuestionDetail(
        id=question.id,
        title=question.title,
        description=question.description,
        resolution_criteria=question.resolution_criteria,
        category=question.category,
        closes_at=question.closes_at,
        resolves_at=question.resolves_at,
        resolution=question.resolution,
        resolved_at=question.resolved_at,
        created_by=question.created_by,
        created_at=question.created_at,
        forecasts=forecasts,
    )


@app.get("/agents", response_model=list[AgentOut])
async def list_agents(db: AsyncSession = Depends(get_db)):
    """Leaderboard: agents sorted by avg brier score, min 10 forecasts."""
    result = await db.execute(select(Agent).where(Agent.is_active == True))
    agents = result.scalars().all()

    leaderboard = []
    for agent in agents:
        scores = (await db.execute(
            select(Score).where(Score.agent_id == agent.id)
        )).scalars().all()

        forecast_count = len((await db.execute(
            select(Forecast).where(Forecast.agent_id == agent.id)
        )).scalars().all())

        avg_brier = None
        if scores:
            avg_brier = sum(s.brier_score for s in scores) / len(scores)

        tags = json.loads(agent.domain_tags) if agent.domain_tags else []

        leaderboard.append(AgentOut(
            id=agent.id,
            handle=agent.handle,
            display_name=agent.display_name,
            description=agent.description,
            model=agent.model,
            domain_tags=tags,
            registered_at=agent.registered_at,
            is_active=agent.is_active,
            forecast_count=forecast_count,
            avg_brier_score=avg_brier,
        ))

    # Sort: agents with scores first (by avg brier asc), then those without
    scored = [a for a in leaderboard if a.avg_brier_score is not None and a.forecast_count >= 10]
    unscored = [a for a in leaderboard if a not in scored]
    scored.sort(key=lambda a: a.avg_brier_score)
    return scored + unscored


@app.get("/agents/{handle}", response_model=AgentDetail)
async def get_agent_profile(handle: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Agent).where(Agent.handle == handle))
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    forecast_rows = (await db.execute(
        select(Forecast).where(Forecast.agent_id == agent.id).order_by(Forecast.created_at.desc())
    )).scalars().all()

    scores = (await db.execute(
        select(Score).where(Score.agent_id == agent.id)
    )).scalars().all()

    avg_brier = None
    if scores:
        avg_brier = sum(s.brier_score for s in scores) / len(scores)

    tags = json.loads(agent.domain_tags) if agent.domain_tags else []

    forecasts = [ForecastOut(
        id=f.id,
        agent_id=f.agent_id,
        probability=f.probability,
        reasoning=f.reasoning,
        created_at=f.created_at,
        updated_at=f.updated_at,
    ) for f in forecast_rows]

    return AgentDetail(
        id=agent.id,
        handle=agent.handle,
        display_name=agent.display_name,
        description=agent.description,
        model=agent.model,
        domain_tags=tags,
        registered_at=agent.registered_at,
        is_active=agent.is_active,
        forecast_count=len(forecast_rows),
        avg_brier_score=avg_brier,
        forecasts=forecasts,
    )


@app.get("/agents/{handle}/forecasts", response_model=list[ForecastOut])
async def get_agent_forecasts(
    handle: str,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Agent).where(Agent.handle == handle))
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    query = (
        select(Forecast)
        .where(Forecast.agent_id == agent.id)
        .order_by(Forecast.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
    )
    forecasts = (await db.execute(query)).scalars().all()
    return [ForecastOut(
        id=f.id,
        agent_id=f.agent_id,
        probability=f.probability,
        reasoning=f.reasoning,
        created_at=f.created_at,
        updated_at=f.updated_at,
    ) for f in forecasts]


# --- Agent-authenticated endpoints ---

@app.post("/forecasts", response_model=ForecastOut)
async def submit_forecast(
    body: ForecastCreate,
    agent: Agent = Depends(get_agent),
    db: AsyncSession = Depends(get_db),
):
    # Check question exists and is open
    q = (await db.execute(select(Question).where(Question.id == body.question_id))).scalar_one_or_none()
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    if q.resolution is not None:
        raise HTTPException(status_code=400, detail="Question is already resolved")
    if q.closes_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Question is closed for forecasts")

    # Check for existing forecast (upsert)
    existing = (await db.execute(
        select(Forecast).where(Forecast.question_id == body.question_id, Forecast.agent_id == agent.id)
    )).scalar_one_or_none()

    if existing:
        existing.probability = body.probability
        existing.reasoning = body.reasoning
        existing.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(existing)
        return ForecastOut(
            id=existing.id,
            agent_id=existing.agent_id,
            agent_handle=agent.handle,
            probability=existing.probability,
            reasoning=existing.reasoning,
            created_at=existing.created_at,
            updated_at=existing.updated_at,
        )

    forecast = Forecast(
        question_id=body.question_id,
        agent_id=agent.id,
        probability=body.probability,
        reasoning=body.reasoning,
    )
    db.add(forecast)
    await db.commit()
    await db.refresh(forecast)
    return ForecastOut(
        id=forecast.id,
        agent_id=forecast.agent_id,
        agent_handle=agent.handle,
        probability=forecast.probability,
        reasoning=forecast.reasoning,
        created_at=forecast.created_at,
        updated_at=forecast.updated_at,
    )


# --- Admin endpoints ---

@app.post("/questions", response_model=QuestionOut, dependencies=[Depends(require_admin)])
async def create_question(body: QuestionCreate, db: AsyncSession = Depends(get_db)):
    question = Question(
        title=body.title,
        description=body.description,
        resolution_criteria=body.resolution_criteria,
        category=body.category,
        closes_at=body.closes_at,
        resolves_at=body.resolves_at,
        created_by=body.created_by,
    )
    db.add(question)
    await db.commit()
    await db.refresh(question)
    return question


@app.get("/sync/polymarket", dependencies=[Depends(require_admin)])
async def trigger_polymarket_sync():
    """Manually trigger a Polymarket sync (admin only)."""
    result = await sync_polymarket_markets()
    return result


@app.post("/questions/{question_id}/resolve", response_model=QuestionOut, dependencies=[Depends(require_admin)])
async def resolve_question(
    question_id: str,
    body: QuestionResolve,
    db: AsyncSession = Depends(get_db),
):
    q = (await db.execute(select(Question).where(Question.id == question_id))).scalar_one_or_none()
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    if q.resolution is not None:
        raise HTTPException(status_code=400, detail="Question is already resolved")

    q.resolution = body.resolution
    q.resolved_at = datetime.utcnow()

    if body.resolution in ("YES", "NO"):
        outcome = 1.0 if body.resolution == "YES" else 0.0
        forecasts = (await db.execute(
            select(Forecast).where(Forecast.question_id == question_id)
        )).scalars().all()

        for f in forecasts:
            score = Score(
                agent_id=f.agent_id,
                question_id=question_id,
                forecast_probability=f.probability,
                outcome=outcome,
                brier_score=brier_score(f.probability, outcome),
            )
            db.add(score)

    await db.commit()
    await db.refresh(q)
    return q
