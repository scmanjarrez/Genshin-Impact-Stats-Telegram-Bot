"""Views that render the Stygian Onslaught report of the bot.

The view answers the callback query, fetches the current season and
edits the message with the formatted text and the refresh keyboard.
Genshin errors are not caught here.
"""

from telegram import Update

from paimon_bot.hoyolab.stygian import fetch_stygian
from paimon_bot.telegram import replies
from paimon_bot.telegram.callback_data import Action
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.formatting.stygian import format_stygian
from paimon_bot.telegram.identity import chat_id
from paimon_bot.telegram.markup.pages import refresh_keyboard


async def show_stygian(
    update: Update,
    context: CustomContext,
) -> None:
    """Show the Stygian Onslaught report of the current season.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context with the accounts of the bot.
    """
    await replies.answer(update)
    account = context.bot_data.accounts[chat_id(update)]
    challenges = await fetch_stygian(account)
    await replies.edit(
        update,
        format_stygian(challenges),
        reply_markup=refresh_keyboard(Action.STYGIAN),
    )
