"""Single AI access point.

Any OpenAI-compatible endpoint works (OpenAI, OpenRouter, a self-hosted
gateway): only AI_BASE_URL, AI_API_KEY and model names change.
"""
import logging

import httpx
from django.conf import settings

logger = logging.getLogger("kunai.ai")


class AINotConfigured(Exception):
    """AI_API_KEY is missing — the feature must be enabled by the owner."""


class AIProviderError(Exception):
    """Upstream AI provider failed or returned an unusable answer."""


def is_configured() -> bool:
    return bool(settings.AI_API_KEY)


def chat_completion(
    messages: list,
    model: str | None = None,
    temperature: float = 0.3,
    max_tokens: int = 800,
    response_format: dict | None = None,
) -> dict:
    if not settings.AI_API_KEY:
        raise AINotConfigured(
            "AI xizmati kaliti sozlanmagan. backend/.env faylida AI_API_KEY ni kiriting."
        )

    payload = {
        "model": model or settings.AI_CHAT_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if response_format:
        payload["response_format"] = response_format

    try:
        with httpx.Client(timeout=settings.AI_TIMEOUT_SECONDS) as client:
            response = client.post(
                f"{settings.AI_BASE_URL}/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.AI_API_KEY}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
    except httpx.TimeoutException as exc:
        raise AIProviderError("AI xizmati javob berishga ulgurmadi. Qayta urinib ko‘ring.") from exc
    except httpx.HTTPError as exc:
        raise AIProviderError("AI xizmatiga ulanib bo‘lmadi. Internet aloqasini tekshiring.") from exc

    if response.status_code >= 400:
        logger.warning("AI provider HTTP %s", response.status_code)
        raise AIProviderError(
            "AI xizmati xatolik qaytardi. Administrator AI kaliti va limitini tekshirsin."
        )

    try:
        data = response.json()
        text = data["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise AIProviderError("AI javobi kutilgan formatda emas.") from exc

    usage = data.get("usage") or {}
    return {
        "text": text or "",
        "model": payload["model"],
        "prompt_tokens": int(usage.get("prompt_tokens") or 0),
        "completion_tokens": int(usage.get("completion_tokens") or 0),
        "total_tokens": int(usage.get("total_tokens") or 0),
    }
