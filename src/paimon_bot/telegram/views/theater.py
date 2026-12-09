"""Views that render the Imaginarium Theater menus and report.

Each view answers the callback query first, fetches the data it needs
and then edits the message with the formatted text and the keyboard.
Genshin errors are not caught here.
"""

from telegram import Update

from paimon_bot.hoyolab.theater import fetch_theater
from paimon_bot.telegram import replies
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.formatting.theater import format_theater
from paimon_bot.telegram.identity import chat_id
from paimon_bot.telegram.markup import theater


async def show_theater_seasons(update: Update) -> None:
    """Show the keyboard to pick the current or previous theater season.

    Args:
        update: Callback query update whose message is edited.
    """
    await replies.answer(update)
    await replies.edit(
        update,
        "Imaginarium Theater",
        reply_markup=theater.theater_seasons_keyboard(),
    )


async def show_theater(
    update: Update,
    context: CustomContext,
    *,
    previous: bool,
) -> None:
    """Show the Imaginarium Theater report of a season.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context with the accounts of the bot.
        previous: Whether the previous season is selected.
    """
    await replies.answer(update)
    account = context.bot_data.accounts[chat_id(update)]
    theater_data = await fetch_theater(account, previous=previous)
    await replies.edit(
        update,
        format_theater(theater_data, previous=previous),
        reply_markup=theater.theater_keyboard(),
    )
