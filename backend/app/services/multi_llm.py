
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

from app.services.llm import generate_answer


# ==========================================================
# PROVIDER CONFIGURATION
# ==========================================================

LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER",
    "ollama",
).strip().lower()


# ==========================================================
# LOCAL OLLAMA MODELS
# ==========================================================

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


# ==========================================================
# OPENROUTER CLOUD MODELS
# ==========================================================

OPENROUTER_MODEL_CONFIG = [
    {
        "name": "Nemotron 3.5 Lightning",
        "model": os.getenv(
            "OPENROUTER_MODEL_1",
            "nvidia/nemotron-3.5-lightning:free",
        ),
    },
    {
        "name": "GLM 5.3",
        "model": os.getenv(
            "OPENROUTER_MODEL_2",
            "z-ai/glm-5.3:free",
        ),
    },
    {
        "name": "Nemotron 3.5 Super VL",
        "model": os.getenv(
            "OPENROUTER_MODEL_3",
            "nvidia/nemotron-3.5-super-vl:free",
        ),
    },
]


# ==========================================================
# GENERATE ONE MODEL ANSWER
# ==========================================================

def _generate_single_answer(
    config: dict,
    question: str,
    context: str,
) -> dict[str, Any]:

    start_time = time.perf_counter()

    try:
        answer = generate_answer(
            question=question,
            context=context,
            model_name=config["model"],
        )

        elapsed = time.perf_counter() - start_time

        return {
            "model_name": config["name"],
            "model_id": config["model"],
            "answer": answer,
            "response_time_seconds": round(elapsed, 2),
            "status": "success",
            "error": None,
        }

    except Exception as error:

        elapsed = time.perf_counter() - start_time

        print(
            f"Model {config['name']} failed: {error}"
        )

        return {
            "model_name": config["name"],
            "model_id": config["model"],
            "answer": None,
            "response_time_seconds": round(elapsed, 2),
            "status": "failed",
            "error": str(error),
        }


# ==========================================================
# GENERATE MULTI-MODEL ANSWERS
# ==========================================================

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

    results = {}

    # Run all three models concurrently.
    with ThreadPoolExecutor(
        max_workers=len(model_config)
    ) as executor:

        future_map = {
            executor.submit(
                _generate_single_answer,
                config,
                question,
                context,
            ): index
            for index, config in enumerate(model_config)
        }

        for future in as_completed(future_map):

            index = future_map[future]

            try:
                results[index] = future.result()

            except Exception as error:
                config = model_config[index]

                results[index] = {
                    "model_name": config["name"],
                    "model_id": config["model"],
                    "answer": None,
                    "response_time_seconds": 0.0,
                    "status": "failed",
                    "error": str(error),
                }

    # Preserve the configured model order in the API response.
    return [
        results[index]
        for index in range(len(model_config))
    ]
