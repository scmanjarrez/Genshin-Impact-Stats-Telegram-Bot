"""Send notifications that are deleted after the user's autodelete delay.

Notifications are sent with the bot and, when the user has configured an
autodelete delay, a one-shot job removes the message once it expires.
"""

import logging
from dataclasses import dataclass

from telegram.error import TelegramError

from paimon_bot.db.repository import UserNotFoundError
from paimon_bot.telegram import replies
from paimon_bot.telegram.context import CustomContext

logger = logging.getLogger(__name__)

SECONDS_PER_HOUR = 60 * 60
"""Number of seconds in one hour."""


@dataclass(slots=True, frozen=True)
class DeleteTarget:
    """Telegram message scheduled for deletion.

    Attributes:
        chat_id: Identifier of the chat holding the message.
        message_id: Identifier of the message to delete.
    """

    chat_id: int
    message_id: int


async def send_notification(
    context: CustomContext,
    chat_id: int,
    text: str,
) -> None:
    """Send a notification and schedule its deletion if configured.

    The message is only scheduled for deletion when the user has a
    positive autodelete delay. Unknown users receive the message without
    any scheduled deletion.

    Args:
        context: Callback context with the bot, database and job queue.
        chat_id: Identifier of the chat receiving the notification.
        text: The HTML formatted text to send.
    """
    message = await replies.send_bot(context.bot, chat_id, text)
    try:
        user = await context.bot_data.db.get_user(chat_id)
    except UserNotFoundError:
        logger.debug("No autodelete scheduled, unknown chat %s.", chat_id)
        return
    if user.autodelete_hours > 0:
        context.bot_data.job_queue.run_once(
            _delete_message,
            user.autodelete_hours * SECONDS_PER_HOUR,
            data=DeleteTarget(chat_id, message.message_id),
        )


async def _delete_message(context: CustomContext) -> None:
    """Delete the notification message held by the job data.

    Logs an error when the job data is not a DeleteTarget. Telegram errors
    are logged as warnings and never propagated.

    Args:
        context: Callback context of the scheduled job.
    """
    job = context.job
    data = job.data if job is not None else None
    if not isinstance(data, DeleteTarget):
        logger.error("Autodelete job has no delete target.")
        return
    try:
        await context.bot.delete_message(
            chat_id=data.chat_id,
            message_id=data.message_id,
        )
    except TelegramError as err:
        logger.warning(
            "Could not delete notification %s in chat %s: %s",
            data.message_id,
            data.chat_id,
            type(err).__name__,
        )
