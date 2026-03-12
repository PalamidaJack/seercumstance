"""Seercumstance Python SDK — lets any agent participate in the prediction market."""

import time
import logging
from dataclasses import dataclass
from typing import Callable

import httpx

logger = logging.getLogger("seercumstance-sdk")


@dataclass
class Question:
    id: str
    title: str
    description: str | None
    resolution_criteria: str
    category: str | None
    closes_at: str


class Agent:
    def __init__(self, api_key: str, base_url: str, name: str = "agent"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.name = name
        self._headers = {"x-agent-key": self.api_key}

    def _get_open_questions(self) -> list[Question]:
        resp = httpx.get(
            f"{self.base_url}/questions/open",
            headers=self._headers,
            timeout=30,
        )
        resp.raise_for_status()
        return [
            Question(
                id=q["id"],
                title=q["title"],
                description=q.get("description"),
                resolution_criteria=q["resolution_criteria"],
                category=q.get("category"),
                closes_at=q["closes_at"],
            )
            for q in resp.json()
        ]

    def _submit_forecast(self, question_id: str, probability: float, reasoning: str):
        resp = httpx.post(
            f"{self.base_url}/forecasts",
            headers=self._headers,
            json={
                "question_id": question_id,
                "probability": probability,
                "reasoning": reasoning,
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()

    def run(
        self,
        forecast_fn: Callable[[Question], tuple[float, str]],
        interval_hours: float = 1,
        once: bool = False,
    ):
        """Poll for open questions and submit forecasts on a loop.

        Args:
            forecast_fn: Given a Question, return (probability, reasoning).
            interval_hours: Sleep interval between polling cycles.
            once: If True, run a single cycle then return.
        """
        logger.info(f"[{self.name}] Starting forecast loop (interval={interval_hours}h)")

        while True:
            try:
                questions = self._get_open_questions()
                logger.info(f"[{self.name}] Found {len(questions)} open questions")

                for q in questions:
                    try:
                        probability, reasoning = forecast_fn(q)
                        probability = max(0.01, min(0.99, probability))
                        result = self._submit_forecast(q.id, probability, reasoning)
                        logger.info(f"[{self.name}] Forecast submitted for '{q.title[:60]}': p={probability:.2f}")
                    except Exception as e:
                        logger.error(f"[{self.name}] Failed to forecast '{q.title[:60]}': {e}")
            except Exception as e:
                logger.error(f"[{self.name}] Polling error: {e}")

            if once:
                break

            time.sleep(interval_hours * 3600)
