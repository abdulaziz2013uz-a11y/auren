import hashlib
import json
import logging

from django.core.cache import cache
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .ai_assistant import (
    ASSISTANT_GUIDANCE,
    AIProviderError,
    AIProviderNotConfigured,
    AIProviderTimeout,
    get_ai_provider,
)


logger = logging.getLogger(__name__)
MESSAGE_MAX_LENGTH = 1000
HISTORY_MAX_MESSAGES = 8
HISTORY_MAX_LENGTH = 8000
RATE_LIMIT = 10
RATE_WINDOW_SECONDS = 60
REQUEST_MAX_BYTES = 16000


def _error(code: str, status: int) -> JsonResponse:
    return JsonResponse({"success": False, "error_code": code}, status=status)


def _valid_history(value: object, message: str) -> list[dict[str, str]] | None:
    if value is None:
        return [{"role": "user", "content": message}]
    if not isinstance(value, list) or len(value) > HISTORY_MAX_MESSAGES:
        return None

    history: list[dict[str, str]] = []
    total_length = 0
    for item in value:
        if not isinstance(item, dict):
            return None
        role = item.get("role")
        content = item.get("content")
        if (
            not isinstance(role, str)
            or role not in {"user", "assistant"}
            or not isinstance(content, str)
            or not content.strip()
            or len(content) > MESSAGE_MAX_LENGTH
        ):
            return None
        normalized_content = content.strip()
        total_length += len(normalized_content)
        history.append({"role": role, "content": normalized_content})

    if total_length > HISTORY_MAX_LENGTH:
        return None
    if history and (
        history[-1]["role"] != "user" or history[-1]["content"] != message
    ):
        return None
    if not history:
        history.append({"role": "user", "content": message})
    return history


def _is_rate_limited(request) -> bool:
    address = request.META.get("REMOTE_ADDR", "unknown")
    address_digest = hashlib.sha256(address.encode("utf-8")).hexdigest()
    key = f"auren-ai-rate:{address_digest}"
    if cache.add(key, 1, timeout=RATE_WINDOW_SECONDS):
        return False
    try:
        attempts = cache.incr(key)
    except ValueError:
        cache.add(key, 1, timeout=RATE_WINDOW_SECONDS)
        return False
    return attempts > RATE_LIMIT


@require_POST
def assistant_reply(request):
    if request.content_type != "application/json":
        return _error("invalid_content_type", 415)
    if len(request.body) > REQUEST_MAX_BYTES:
        return _error("request_too_large", 413)

    try:
        payload = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return _error("invalid_json", 400)
    if not isinstance(payload, dict):
        return _error("invalid_request", 400)

    message = payload.get("message")
    language = payload.get("language")
    if not isinstance(message, str) or not message.strip():
        return _error("invalid_message", 400)
    message = message.strip()
    if len(message) > MESSAGE_MAX_LENGTH:
        return _error("invalid_message", 400)
    if not isinstance(language, str) or language not in {"uz", "en"}:
        return _error("invalid_language", 400)

    history = _valid_history(payload.get("history"), message)
    if history is None:
        return _error("invalid_history", 400)
    if _is_rate_limited(request):
        return _error("rate_limited", 429)

    try:
        provider = get_ai_provider()
        if provider is None:
            logger.info("AI assistant request received without a configured provider.")
            return _error("provider_not_configured", 503)
        reply = provider.generate_reply(history, language, ASSISTANT_GUIDANCE)
    except AIProviderNotConfigured:
        logger.info("AI assistant provider credentials are not configured.")
        return _error("provider_not_configured", 503)
    except AIProviderTimeout:
        logger.warning("AI provider request timed out.")
        return _error("provider_timeout", 504)
    except AIProviderError as error:
        logger.error("AI provider request failed (type=%s).", type(error).__name__)
        return _error("provider_error", 502)

    if not isinstance(reply, str) or not reply.strip() or len(reply) > 4000:
        logger.error("AI provider returned an invalid response.")
        return _error("provider_error", 502)
    return JsonResponse({"success": True, "reply": reply.strip()})
