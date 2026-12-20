from typing import Any

MODEL_RATES_PER_1M: dict[str, tuple[float, float]] = {
    "gpt-4o": (2.50, 10.00),
    "gpt-4o-mini": (0.15, 0.60),
    "llama-3.3-70b-versatile": (0.59, 0.79),
    "mistral-small-2506": (0.10, 0.30),
    "gemini-2.5-flash": (0.15, 0.60),
    "local": (0.0, 0.0),
}

STRONG_ROLES = {"pm", "architect", "reviewer", "planner"}


def route_model(
    role: str,
    budget_remaining_usd: float = 1.0,
    preferred_provider: str | None = None,
) -> dict[str, Any]:
    """Select provider/model by role complexity and remaining USD budget."""
    clean_role = (role or "chat").strip().lower()
    if budget_remaining_usd < 0.05:
        return {"provider": preferred_provider or "openai", "model": "gpt-4o-mini", "tier": "budget_downgrade"}

    if clean_role in STRONG_ROLES:
        return {"provider": preferred_provider or "openai", "model": "gpt-4o", "tier": "strong"}

    return {"provider": preferred_provider or "openai", "model": "gpt-4o-mini", "tier": "fast"}


def estimate_cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    in_rate, out_rate = MODEL_RATES_PER_1M.get(model, (0.15, 0.60))
    return round((input_tokens / 1_000_000) * in_rate + (output_tokens / 1_000_000) * out_rate, 6)
