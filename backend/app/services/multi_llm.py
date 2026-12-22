
import time
from typing import Any

from app.services.llm import generate_answer, NO_ANSWER


MODEL_CONFIG = [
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


def generate_multi_model_answers(
    question: str,
    context: str,
) -> list[dict[str, Any]]:

    results = []

    # Sequential execution to reduce GPU memory pressure.
    for config in MODEL_CONFIG:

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
