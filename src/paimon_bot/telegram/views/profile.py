"""Views that render the profile statistics of the bot.

The view answers the callback query first, fetches the profile of the
account and then edits the message with the formatted text and the
refresh keyboard. Genshin errors are not caught here.
"""

from telegram import Update

from paimon_bot.hoyolab.profile import fetch_profile
from paimon_bot.telegram import replies
from paimon_bot.telegram.callback_data import Action
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.formatting.profile import format_profile
from paimon_bot.telegram.identity import chat_id
from paimon_bot.telegram.markup.pages import refresh_keyboard


async def show_profile(update: Update, context: CustomContext) -> None:
    """Show the profile statistics of the account of the chat.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context with the accounts of the bot.
    """
    await replies.answer(update)
    account = context.bot_data.accounts[chat_id(update)]
    stats = await fetch_profile(account)
    await replies.edit(
        update,
        format_profile(stats),
        reply_markup=refresh_keyboard(Action.PROFILE),
    )
