def brier_score(probability: float, outcome: float) -> float:
    """Calculate Brier score: (forecast - outcome)^2. Lower is better."""
    return (probability - outcome) ** 2
