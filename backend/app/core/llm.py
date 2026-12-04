import logging
import threading
import time

import httpx
from langchain_mistralai import ChatMistralAI
from langchain_ollama import ChatOllama
from sqlalchemy import text

from app.core.config import settings
from app.core.database import engine

logger = logging.getLogger(__name__)
_inference_lock = threading.Lock()
_DATABASE_INFERENCE_LOCK_ID = 741_903_262


def build_llm():
    provider = settings.LLM_PROVIDER.strip().lower()

    if provider == "ollama":
        return ChatOllama(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0,
            keep_alive=-1,
            client_kwargs={
                "timeout": httpx.Timeout(
                    180.0,
                    connect=5.0,
                )
            },
        )

    if provider == "mistral":
        if not settings.MISTRAL_API_KEY or not settings.MISTRAL_MODEL:
            raise ValueError(
                "LLM_PROVIDER is 'mistral', so MISTRAL_API_KEY and MISTRAL_MODEL must be set."
            )

        return ChatMistralAI(
            model=settings.MISTRAL_MODEL,
            mistral_api_key=settings.MISTRAL_API_KEY,
            temperature=0,
        )

    raise ValueError(
        f"Unsupported LLM_PROVIDER '{settings.LLM_PROVIDER}'. "
        "Expected 'ollama' or 'mistral'."
    )


llm = build_llm()


def invoke_llm(prompt: str):
    started_at = time.perf_counter()
    connection = None
    lock_acquired = False
    try:
        with _inference_lock:
            connection = engine.connect()
            if connection.dialect.name == "postgresql":
                connection.execute(
                    text("SELECT pg_advisory_lock(:lock_id)"),
                    {"lock_id": _DATABASE_INFERENCE_LOCK_ID},
                )
                connection.commit()
                lock_acquired = True
            response = llm.invoke(prompt)
    except Exception:
        logger.exception(
            "LLM inference failed",
            extra={
                "provider": settings.LLM_PROVIDER,
                "model": (
                    settings.OLLAMA_MODEL
                    if settings.LLM_PROVIDER.strip().lower() == "ollama"
                    else settings.MISTRAL_MODEL
                ),
                "duration_seconds": round(
                    time.perf_counter() - started_at,
                    3,
                ),
            },
        )
        raise
    finally:
        if connection is not None:
            if lock_acquired:
                try:
                    connection.execute(
                        text("SELECT pg_advisory_unlock(:lock_id)"),
                        {"lock_id": _DATABASE_INFERENCE_LOCK_ID},
                    )
                    connection.commit()
                except Exception:
                    logger.exception("Could not release global LLM inference lock")
            connection.close()

    logger.info(
        "LLM inference completed",
        extra={
            "provider": settings.LLM_PROVIDER,
            "model": (
                settings.OLLAMA_MODEL
                if settings.LLM_PROVIDER.strip().lower() == "ollama"
                else settings.MISTRAL_MODEL
            ),
            "duration_seconds": round(
                time.perf_counter() - started_at,
                3,
            ),
        },
    )
    return response
