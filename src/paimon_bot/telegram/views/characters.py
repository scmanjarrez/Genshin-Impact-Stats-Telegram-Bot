"""Views that render the character roster and character details.

Each view answers the callback query first, fetches the data it needs
and then edits the message with the formatted text and the keyboard.
Genshin errors are not caught here.
"""

from telegram import Update

from paimon_bot.domain.limits import CHARACTERS_PAGE_SIZE
from paimon_bot.hoyolab.characters import (
    fetch_character_detail,
    fetch_characters,
)
from paimon_bot.telegram import replies
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.formatting.characters import (
    format_character_detail,
    format_characters_page,
)
from paimon_bot.telegram.identity import chat_id
from paimon_bot.telegram.markup.characters import (
    character_detail_keyboard,
    characters_keyboard,
)


async def show_characters(
    update: Update,
    context: CustomContext,
    page: int,
) -> None:
    """Show one page of the character roster.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context with the accounts of the bot.
        page: Zero-based page index of the roster.
    """
    await replies.answer(update)
    account = context.bot_data.accounts[chat_id(update)]
    chars = await fetch_characters(account)
    await replies.edit(
        update,
        format_characters_page(
            chars,
            page=page,
            page_size=CHARACTERS_PAGE_SIZE,
        ),
        reply_markup=characters_keyboard(
            chars,
            page,
            CHARACTERS_PAGE_SIZE,
        ),
    )


async def show_character(
    update: Update,
    context: CustomContext,
    character_id: int,
    page: int,
) -> None:
    """Show the detail of one character.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context with the accounts of the bot.
        character_id: Identifier of the character to show.
        page: Zero-based roster page to return to.
    """
    await replies.answer(update)
    account = context.bot_data.accounts[chat_id(update)]
    detail = await fetch_character_detail(account, character_id)
    await replies.edit(
        update,
        format_character_detail(detail),
        reply_markup=character_detail_keyboard(page),
    )
