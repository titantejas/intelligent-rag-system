
import os
import time
from typing import Any

from app.services.llm import generate_answer, NO_ANSWER


LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER",
    "ollama"
).strip().lower()


OLLAMA_MODEL_CONFIG = [
    {
        "name": "Llama 3.2",
        "model": "llama3.2:3b",
    },
    {
        "name": "Qwen 2.5",
        "model": "qwen2.5:3b",
    },
    {
        "name": "Gemma 2",
        "model": "gemma2:2b",
    },
]


OPENROUTER_MODEL_CONFIG = [
    {
        "name": "OpenRouter Free",
        "model": os.getenv(
            "OPENROUTER_MODEL",
            "openrouter/free"
        ),
    }
]


def generate_multi_model_answers(
    question: str,
    context: str,
) -> list[dict[str, Any]]:

    if LLM_PROVIDER == "ollama":
        model_config = OLLAMA_MODEL_CONFIG

    elif LLM_PROVIDER == "openrouter":
        model_config = OPENROUTER_MODEL_CONFIG

    else:
        raise ValueError(
            f"Unsupported LLM_PROVIDER: {LLM_PROVIDER}"
        )

    results = []

    for config in model_config:

        start_time = time.perf_counter()

        try:
            answer = generate_answer(
                question=question,
                context=context,
                model_name=config["model"],
            )

            elapsed = time.perf_counter() - start_time

            results.append({
                "model_name": config["name"],
                "model_id": config["model"],
                "answer": answer,
                "response_time_seconds": round(elapsed, 2),
                "status": "success",
                "error": None,
            })

        except Exception as error:

            elapsed = time.perf_counter() - start_time

            results.append({
                "model_name": config["name"],
                "model_id": config["model"],
                "answer": None,
                "response_time_seconds": round(elapsed, 2),
                "status": "failed",
                "error": str(error),
            })

    return results
