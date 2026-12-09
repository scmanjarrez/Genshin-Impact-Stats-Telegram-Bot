"""Handle the /redeem command that claims Genshin Impact gift codes."""

import dataclasses
import logging

from genshin import GenshinException
from telegram import Update

from paimon_bot.hoyolab.accounts import build_client
from paimon_bot.hoyolab.redeem import redeem_code
from paimon_bot.telegram import identity, messages, replies
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.handlers.guards import allowed_only

logger = logging.getLogger(__name__)

REDEEM_ERROR_MESSAGE = "Could not redeem the code. Try again later."


@allowed_only
async def handle_redeem(update: Update, context: CustomContext) -> None:
    """Redeem the gift code sent as argument of the command.

    Stores and applies the renewed cookie token when HoYoLAB issues one,
    so later requests use the fresh cookies.

    Args:
        update: Update holding the /redeem command.
        context: Callback context with the bot data and command arguments.
    """
    if not context.args:
        await replies.send(update, messages.REDEEM_USAGE)
        return

    chat_id = identity.chat_id(update)
    account = context.bot_data.accounts[chat_id]
    try:
        result = await redeem_code(account, context.args[0])
    except GenshinException:
        logger.warning("Unexpected error while redeeming code.", exc_info=True)
        await replies.send(update, REDEEM_ERROR_MESSAGE)
        return

    token = result.new_cookie_token
    if token is not None:
        await context.bot_data.db.set_cookie_token(chat_id, token)
        context.bot_data.accounts[chat_id] = dataclasses.replace(
            account,
            client=build_client(
                account.ltuid, account.ltoken, token, ltmid=account.ltmid
            ),
        )
    await replies.send(update, result.message)
