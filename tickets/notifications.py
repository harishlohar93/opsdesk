import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


logger = logging.getLogger(__name__)


def send_user_notification(user_id, data):

    channel_layer = get_channel_layer()

    try:
        async_to_sync(channel_layer.group_send)(
            f"user_{user_id}",
            {
                "type": "ticket.notification",
                "data": data
            }
        )

    except Exception:
        logger.exception(
            "Failed to send WebSocket notification"
        )