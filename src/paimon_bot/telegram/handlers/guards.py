"""Access guards shared by the Telegram handlers."""

import logging
from collections.abc import Callable, Coroutine
from functools import wraps

from telegram import Update

from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.identity import chat_id

type Handler = Callable[
    [Update, CustomContext], Coroutine[object, object, None]
]

logger = logging.getLogger(__name__)


def allowed_only(handler: Handler) -> Handler:
    """Restrict a handler to chats that have a configured account.

    Updates from unknown chats are ignored without replying. Only the
    fact of the rejection is logged, never the chat identifier.

    Args:
        handler: The handler to protect.

    Returns:
        A wrapped handler that runs only for allowed chats.
    """

    @wraps(handler)
    async def wrapper(update: Update, context: CustomContext) -> None:
        if update.effective_chat is None:
            return
        if chat_id(update) not in context.bot_data.accounts:
            logger.info("Ignored update from a chat without account.")
            return
        await handler(update, context)

    return wrapper
