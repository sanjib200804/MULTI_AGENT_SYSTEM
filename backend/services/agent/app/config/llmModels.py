import os
from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langchain_mistralai import ChatMistralAI
from langchain_google_genai import ChatGoogleGenerativeAI

_model_cache: dict[str, object] = {}


def _build_openai_model():
    api_key = os.getenv("OPENAI_API_KEY") or None
    base_url = os.getenv("OPENAI_BASE_URL") or None
    model = os.getenv("OPENAI_MODEL") or os.getenv("LLM_MODEL") or "gpt-4o-mini"

    kwargs = {
        "model": model,
        "max_tokens": 8192,
    }
    if api_key:
        kwargs["api_key"] = api_key
    if base_url:
        kwargs["base_url"] = base_url

    return ChatOpenAI(**kwargs)


def _get_provider_model(provider: str):
    provider = provider.strip().lower()
    if provider in _model_cache:
        return _model_cache[provider]

    if provider == "openai":
        model = _build_openai_model()
    elif provider == "groq":
        model = ChatGroq(
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            max_tokens=8192,
        )
    elif provider == "mistral":
        model = ChatMistralAI(
            model=os.getenv("MISTRAL_MODEL", "mistral-small-2506"),
        )
    else:
        model = ChatGoogleGenerativeAI(
            model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash"),
            max_output_tokens=8192,
        )

    _model_cache[provider] = model
    return model


from config.model_router import estimate_cost_usd, route_model


async def get_llm_model(agent: str):
    provider = os.getenv("LLM_PROVIDER", "openai")
    if os.getenv("USE_MODEL_ROUTER", "").lower() == "true":
        routed = route_model(agent, preferred_provider=provider)
        provider = routed["provider"]
    return _get_provider_model(provider)
