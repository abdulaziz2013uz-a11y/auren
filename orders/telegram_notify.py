import json
import logging
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.utils import timezone

from config.telegram_bot.config import get_order_notification_credentials

logger = logging.getLogger(__name__)


def _extract_telegram_error(body):
    try:
        result = json.loads(body.decode("utf-8"))
    except (AttributeError, UnicodeDecodeError, json.JSONDecodeError):
        return None, ""

    if not isinstance(result, dict):
        return None, ""

    error_code = result.get("error_code")
    if isinstance(error_code, bool) or not isinstance(error_code, int):
        error_code = None

    description = result.get("description")
    return error_code, description if isinstance(description, str) else ""


def _safe_description(description, token, chat_id):
    description = " ".join(description.split())
    for secret in (token, chat_id):
        if secret:
            description = description.replace(secret, "[redacted]")
    description = re.sub(r"https?://\S+", "[redacted-url]", description)
    return description[:500]


def _http_error_code(status, description):
    normalized = description.casefold()
    if status != 403:
        return "telegram_http_error"
    if "bot was blocked by the user" in normalized:
        return "telegram_forbidden_blocked"
    if (
        "bot can't initiate conversation with a user" in normalized
        or "bot cannot initiate conversation with a user" in normalized
    ):
        return "telegram_forbidden_start"
    if "bot is not a member of the channel" in normalized:
        return "telegram_forbidden_channel"
    if (
        "bot can't send messages to the bot" in normalized
        or "bot cannot send messages to the bot" in normalized
    ):
        return "telegram_forbidden_bot_chat"
    return "telegram_forbidden"


def send_order_notification(order):
    token, chat_id = get_order_notification_credentials()

    if not token or not chat_id:
        logger.warning("Telegram order notification credentials are not configured.")
        return False, "credentials_missing"

    description = order.message.strip() or "Not provided"
    if len(description) > 3000:
        description = f"{description[:2997].rstrip()}..."

    submitted_at = timezone.localtime(order.created_at).strftime(
        "%Y-%m-%d %H:%M:%S %Z"
    )
    extra_lines = ""
    for label, value in (
        ("Company", getattr(order, "company", "")),
        ("Package", getattr(order, "package", "")),
        ("Budget", getattr(order, "budget", "")),
    ):
        if value:
            extra_lines += f"{label}: {value}\n"

    requirements = (getattr(order, "requirements", "") or "").strip()
    if len(requirements) > 2000:
        requirements = f"{requirements[:1997].rstrip()}..."
    requirements_line = f"Additional requirements: {requirements}\n" if requirements else ""

    message = (
        "NEW AUREN PROJECT ENQUIRY\n\n"
        f"Order ID: #{order.pk}\n"
        f"Customer: {order.name}\n"
        f"Phone: {order.phone}\n"
        f"Email: {order.email}\n"
        f"Service: {order.service}\n"
        f"{extra_lines}"
        f"Message: {description}\n"
        f"{requirements_line}\n"
        f"Date and time: {submitted_at}\n\n"
        "Status: Successfully saved to database."
    )

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    payload = json.dumps({
        "chat_id": chat_id,
        "text": message
    }).encode("utf-8")

    request = Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urlopen(request, timeout=15) as response:
            result = json.loads(response.read().decode("utf-8"))

        if isinstance(result, dict) and result.get("ok") is True:
            return True, "sent"

        error_code, description = _extract_telegram_error(
            json.dumps(result).encode("utf-8") if isinstance(result, dict) else b""
        )
        safe_description = _safe_description(description, token, chat_id)
        logger.warning(
            "Telegram API rejected an order notification "
            "(telegram_error_code=%s, description=%s).",
            error_code if error_code is not None else "unknown",
            safe_description or "No error description.",
        )
        return False, "telegram_rejected"

    except HTTPError as error:
        telegram_error_code, description = _extract_telegram_error(error.read(8192))
        safe_description = _safe_description(description, token, chat_id)
        logger.warning(
            "Telegram notification returned HTTP status %s "
            "(telegram_error_code=%s, description=%s).",
            error.code,
            telegram_error_code if telegram_error_code is not None else "unknown",
            safe_description or "No error description.",
        )
        return False, _http_error_code(error.code, description)
    except (URLError, TimeoutError, OSError) as error:
        logger.warning(
            "Telegram notification failed (error_type=%s).",
            type(error).__name__,
        )
        return False, "telegram_network_error"
    except (json.JSONDecodeError, UnicodeDecodeError):
        logger.warning("Telegram notification returned an invalid response.")
        return False, "telegram_invalid_response"
