"""Views that render the Genshin event calendar.

The view answers the callback query first, fetches the calendar and then
edits the message with the formatted page and its keyboard. Genshin
errors are not caught here.
"""

from telegram import Update

from paimon_bot.domain.limits import CALENDAR_PAGE_SIZE
from paimon_bot.domain.pagination import clamp_page, page_count
from paimon_bot.hoyolab.calendar import fetch_calendar
from paimon_bot.telegram import replies
from paimon_bot.telegram.callback_data import Action
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.formatting.calendar import (
    calendar_entry_count,
    format_calendar_page,
)
from paimon_bot.telegram.identity import chat_id
from paimon_bot.telegram.markup import pages


async def show_calendar(
    update: Update,
    context: CustomContext,
    page: int,
) -> None:
    """Show one page of the event calendar.

    The requested page is clamped to the valid range before rendering,
    so out-of-range requests show the nearest existing page.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context with the accounts of the bot.
        page: Requested zero-based page index of the calendar.
    """
    await replies.answer(update)
    account = context.bot_data.accounts[chat_id(update)]
    calendar = await fetch_calendar(account)
    count = calendar_entry_count(calendar)
    total_pages = page_count(count, CALENDAR_PAGE_SIZE)
    current = clamp_page(page, count, CALENDAR_PAGE_SIZE)
    await replies.edit(
        update,
        format_calendar_page(
            calendar,
            page=current,
            page_size=CALENDAR_PAGE_SIZE,
        ),
        reply_markup=pages.paged_keyboard(
            Action.CALENDAR,
            current,
            total_pages,
        ),
    )
