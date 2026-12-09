"""Handle the /checkin command that claims the daily HoYoLAB reward."""

import logging

from genshin import GenshinException
from telegram import Update

from paimon_bot.telegram import replies
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.handlers.guards import allowed_only
from paimon_bot.telegram.views import daily

logger = logging.getLogger(__name__)

CHECKIN_ERROR_MESSAGE = "Could not reach HoYoLAB. Try again later."


@allowed_only
async def handle_checkin(update: Update, context: CustomContext) -> None:
    """Claim the daily reward and report the outcome to the chat.

    Args:
        update: Update holding the /checkin command.
        context: Callback context with the bot data.
    """
    try:
        await daily.send_checkin(update, context)
    except GenshinException:
        logger.warning("HoYoLAB check-in request failed.")
        await replies.send(update, CHECKIN_ERROR_MESSAGE)
