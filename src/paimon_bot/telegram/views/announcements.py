"""Views that render the paginated game announcements."""

from telegram import Update

from paimon_bot.domain.limits import ANNOUNCEMENTS_PAGE_SIZE
from paimon_bot.domain.pagination import clamp_page, page_count
from paimon_bot.hoyolab.announcements import fetch_announcements
from paimon_bot.telegram import replies
from paimon_bot.telegram.callback_data import Action
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.formatting.announcements import (
    format_announcements_page,
)
from paimon_bot.telegram.identity import chat_id
from paimon_bot.telegram.markup.pages import paged_keyboard


async def show_announcements(
    update: Update,
    context: CustomContext,
    page: int,
) -> None:
    """Show one page of the game announcements.

    The requested page is bounded to the valid range before rendering,
    so out of range requests show the nearest existing page.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context with the accounts of the bot.
        page: Requested zero-based page index.
    """
    await replies.answer(update)
    account = context.bot_data.accounts[chat_id(update)]
    items = await fetch_announcements(account)
    total_pages = page_count(len(items), ANNOUNCEMENTS_PAGE_SIZE)
    page_clamped = clamp_page(page, len(items), ANNOUNCEMENTS_PAGE_SIZE)
    await replies.edit(
        update,
        format_announcements_page(
            items,
            page=page_clamped,
            page_size=ANNOUNCEMENTS_PAGE_SIZE,
        ),
        reply_markup=paged_keyboard(
            Action.ANNOUNCEMENTS,
            page_clamped,
            total_pages,
        ),
    )
