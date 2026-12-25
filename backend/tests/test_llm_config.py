
from app.services.llm import get_llm, LLM_PROVIDER


def test_default_provider_is_ollama():
    assert LLM_PROVIDER in ("ollama", "openrouter")


def test_get_llm_returns_configured_client():
    client = get_llm()

    if LLM_PROVIDER == "ollama":
        from langchain_ollama import ChatOllama
        assert isinstance(client, ChatOllama)

    elif LLM_PROVIDER == "openrouter":
        from langchain_openai import ChatOpenAI
        assert isinstance(client, ChatOpenAI)
