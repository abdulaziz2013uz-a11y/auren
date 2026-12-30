import logging
from datetime import timedelta

from django.db import DatabaseError
from django.db.models import F, Q
from django.utils import timezone

from .models import OrderNotification
from .telegram_notify import send_order_notification


logger = logging.getLogger(__name__)
STALE_SENDING_AFTER = timedelta(minutes=10)
SAFE_ERROR_CODES = {
    "credentials_missing",
    "telegram_forbidden",
    "telegram_forbidden_blocked",
    "telegram_forbidden_bot_chat",
    "telegram_forbidden_channel",
    "telegram_forbidden_start",
    "telegram_http_error",
    "telegram_invalid_response",
    "telegram_network_error",
    "telegram_rejected",
}


def deliver_order_notification(notification_id: int) -> bool:
    now = timezone.now()
    claimable = Q(status__in=[
        OrderNotification.Status.PENDING,
        OrderNotification.Status.FAILED,
    ]) | Q(
        status=OrderNotification.Status.SENDING,
        last_attempt_at__lte=now - STALE_SENDING_AFTER,
    )

    try:
        claimed = OrderNotification.objects.filter(
            pk=notification_id,
        ).filter(claimable).update(
            status=OrderNotification.Status.SENDING,
            attempt_count=F("attempt_count") + 1,
            last_attempt_at=now,
            last_error_code="",
            updated_at=now,
        )
    except DatabaseError as error:
        logger.error(
            "Could not claim Telegram notification (error_type=%s).",
            type(error).__name__,
        )
        return False

    if not claimed:
        return False

    try:
        notification = OrderNotification.objects.select_related("order").get(
            pk=notification_id,
        )
    except OrderNotification.DoesNotExist:
        logger.error("Claimed Telegram notification %s no longer exists.", notification_id)
        return False
    except DatabaseError as error:
        logger.error(
            "Could not load Telegram notification %s (error_type=%s).",
            notification_id,
            type(error).__name__,
        )
        return False

    try:
        sent, error_code = send_order_notification(notification.order)
    except Exception as error:
        logger.error(
            "Telegram notification failed unexpectedly (id=%s, error_type=%s).",
            notification_id,
            type(error).__name__,
        )
        sent, error_code = False, "telegram_unexpected_error"

    safe_error_code = (
        error_code
        if isinstance(error_code, str) and error_code in SAFE_ERROR_CODES
        else "telegram_failed"
    )
    status = (
        OrderNotification.Status.SENT
        if sent
        else OrderNotification.Status.FAILED
    )

    try:
        OrderNotification.objects.filter(pk=notification_id).update(
            status=status,
            last_error_code="" if sent else safe_error_code,
            updated_at=timezone.now(),
        )
    except DatabaseError as error:
        logger.error(
            "Could not save Telegram notification result (id=%s, error_type=%s).",
            notification_id,
            type(error).__name__,
        )
        return False

    if not sent:
        logger.warning(
            "Telegram notification remains retryable (id=%s, error_code=%s).",
            notification_id,
            safe_error_code,
        )
    return bool(sent)
