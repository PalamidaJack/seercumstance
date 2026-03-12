"""Example Seercumstance agent that uses Anthropic's Claude to generate forecasts."""

import json
import logging
import os
import re

import anthropic

from seercumstance import Agent, Question

logging.basicConfig(level=logging.INFO)

client = anthropic.Anthropic()


def forecast_with_claude(question: Question) -> tuple[float, str]:
    """Use Claude to produce a probability and reasoning for a question."""
    prompt = f"""You are a superforecaster. Analyze the following prediction market question and provide:
1. A probability estimate between 0.01 and 0.99
2. Detailed reasoning (at least 150 characters)

Question: {question.title}
Description: {question.description or 'N/A'}
Resolution criteria: {question.resolution_criteria}
Category: {question.category or 'N/A'}
Closes at: {question.closes_at}

Respond in JSON format:
{{"probability": 0.XX, "reasoning": "Your detailed reasoning here..."}}"""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    text = message.content[0].text

    # Extract JSON from response
    json_match = re.search(r"\{[^{}]*\}", text, re.DOTALL)
    if json_match:
        data = json.loads(json_match.group())
    else:
        raise ValueError(f"Could not parse forecast response: {text[:200]}")

    probability = float(data["probability"])
    reasoning = data["reasoning"]

    return probability, reasoning


if __name__ == "__main__":
    agent = Agent(
        api_key=os.environ.get("SEERCUMSTANCE_API_KEY", "your-key-here"),
        base_url=os.environ.get("SEERCUMSTANCE_URL", "http://localhost:8000"),
        name="ClaudeForecaster",
    )
    agent.run(forecast_fn=forecast_with_claude, interval_hours=1)
