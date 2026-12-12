"""Views that render the menus and reports of the bot.

Each view answers the callback query first, fetches the data it needs
and then sends or edits the message with the formatted text and the
keyboard. Genshin errors are not caught here.
"""

from datetime import datetime
from typing import Final
from zoneinfo import ZoneInfo

from telegram import Update
from telegram.ext import JobQueue

from paimon_bot.domain.preferences import Alert
from paimon_bot.hoyolab.abyss import fetch_abyss
from paimon_bot.hoyolab.diary import fetch_diary
from paimon_bot.hoyolab.notes import fetch_notes
from paimon_bot.telegram import replies
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.formatting.abyss import format_abyss
from paimon_bot.telegram.formatting.diary import format_diary
from paimon_bot.telegram.formatting.notes import format_notes
from paimon_bot.telegram.identity import chat_id
from paimon_bot.telegram.jobs import NotesTarget
from paimon_bot.telegram.markup import menus
from paimon_bot.telegram.notifiers import (
    schedule_notes_refresh,
    schedule_notifiers,
)

_NON_NOTES_ALERTS: Final[frozenset[Alert]] = frozenset(
    {Alert.CHECKIN, Alert.MIMO},
)
"""Alerts that do not depend on the daily notes, so no fetch is needed."""


def _zone(context: CustomContext) -> ZoneInfo:
    """Return the configured timezone of the bot.

    Args:
        context: Callback context holding the application configuration.

    Returns:
        The timezone named in the bot settings.
    """
    return ZoneInfo(context.bot_data.config.bot_settings.timezone)


def _queue(context: CustomContext) -> JobQueue[CustomContext]:
    """Return the job queue stored in the bot data.

    Args:
        context: Callback context of the current update.

    Returns:
        The job queue used to schedule notifications.
    """
    return context.bot_data.job_queue


def _callback_message_id(update: Update) -> int:
    """Return the identifier of the message holding the callback query.

    Args:
        update: Callback query update whose message is inspected.

    Returns:
        The identifier of the message that sent the inline keyboard.

    Raises:
        ValueError: If the update has no callback query message.
    """
    query = update.callback_query
    if query is None or query.message is None:
        msg = "Update has no callback query message."
        raise ValueError(msg)
    return query.message.message_id


async def send_main_menu(update: Update) -> None:
    """Send the main menu as a reply to a command.

    Args:
        update: Update carrying the command message.
    """
    await replies.send(
        update,
        "Menu",
        reply_markup=menus.main_keyboard(),
    )


async def show_main_menu(update: Update) -> None:
    """Edit the message of a callback query into the main menu.

    Args:
        update: Callback query update whose message is edited.
    """
    await replies.answer(update)
    await replies.edit(update, "Menu", reply_markup=menus.main_keyboard())


async def show_notes(update: Update, context: CustomContext) -> None:
    """Show the daily notes and schedule their periodic refresh.

    The notes message is refreshed every 'updates' minutes and the
    notifications are rescheduled from the fetched notes.

    Args:
        update: Callback query update whose message shows the notes.
        context: Callback context with the accounts and the database.
    """
    await replies.answer(update)
    chat = chat_id(update)
    target = NotesTarget(
        chat_id=chat,
        message_id=_callback_message_id(update),
    )
    notes = await fetch_notes(context.bot_data.accounts[chat])
    user = await context.bot_data.db.get_user(chat)
    queue = _queue(context)
    schedule_notes_refresh(queue, target, user.updates)
    schedule_notifiers(queue, chat, notes, user)
    await replies.edit(
        update,
        format_notes(notes, _zone(context)),
        reply_markup=menus.notes_keyboard(),
    )


async def show_diary_months(update: Update, context: CustomContext) -> None:
    """Show the keyboard to pick one of the latest diary months.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context holding the application configuration.
    """
    await replies.answer(update)
    month = datetime.now(_zone(context)).month
    await replies.edit(
        update,
        "Traveler's Diary",
        reply_markup=menus.diary_months_keyboard(month),
    )


async def show_diary(
    update: Update,
    context: CustomContext,
    month: int,
) -> None:
    """Show the primogem diary of a month.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context with the accounts of the bot.
        month: Month number of the diary, from 1 to 12.
    """
    await replies.answer(update)
    account = context.bot_data.accounts[chat_id(update)]
    diary = await fetch_diary(account, month)
    await replies.edit(
        update,
        format_diary(diary, month),
        reply_markup=menus.diary_keyboard(),
    )


async def show_abyss_seasons(update: Update) -> None:
    """Show the keyboard to pick the current or previous abyss season.

    Args:
        update: Callback query update whose message is edited.
    """
    await replies.answer(update)
    await replies.edit(
        update,
        "Abyss Seasons",
        reply_markup=menus.abyss_seasons_keyboard(),
    )


async def show_abyss_floors(update: Update, *, previous: bool) -> None:
    """Show the keyboard to pick the floor of an abyss season.

    Args:
        update: Callback query update whose message is edited.
        previous: Whether the previous season is selected.
    """
    await replies.answer(update)
    season = "previous" if previous else "current"
    await replies.edit(
        update,
        f"Abyss Floors ({season})",
        reply_markup=menus.abyss_floors_keyboard(previous=previous),
    )


async def show_abyss(
    update: Update,
    context: CustomContext,
    *,
    previous: bool,
    floor: str,
) -> None:
    """Show the abyss report of a season and floor.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context with the accounts of the bot.
        previous: Whether the previous season is selected.
        floor: Floor number as text, or 'all' for every tracked floor.
    """
    await replies.answer(update)
    account = context.bot_data.accounts[chat_id(update)]
    abyss = await fetch_abyss(account, previous=previous)
    floor_number = None if floor == "all" else int(floor)
    await replies.edit(
        update,
        format_abyss(abyss, previous=previous, floor=floor_number),
        reply_markup=menus.abyss_keyboard(previous=previous, floor=floor),
    )


async def _render_notifications(
    update: Update,
    context: CustomContext,
) -> None:
    """Edit the message into the notifications menu without answering.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context with the database of the bot.
    """
    user = await context.bot_data.db.get_user(chat_id(update))
    await replies.edit(
        update,
        "Notifications",
        reply_markup=menus.notifications_keyboard(user),
    )


async def show_notifications(update: Update, context: CustomContext) -> None:
    """Show the notifications menu with the current flags.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context with the database of the bot.
    """
    await replies.answer(update)
    await _render_notifications(update, context)


async def toggle_notification(
    update: Update,
    context: CustomContext,
    alert: Alert,
) -> None:
    """Flip a notification flag and show the notifications menu.

    When the flag is enabled and the alert depends on the daily notes,
    the notifications are rescheduled from freshly fetched notes. Check-in
    and Mimo alerts do not need the notes, so they are never fetched.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context with the accounts and the database.
        alert: Notification kind to toggle.
    """
    await replies.answer(update)
    chat = chat_id(update)
    db = context.bot_data.db
    enabled = await db.toggle_alert(chat, alert)
    if enabled and alert not in _NON_NOTES_ALERTS:
        notes = await fetch_notes(context.bot_data.accounts[chat])
        user = await db.get_user(chat)
        schedule_notifiers(_queue(context), chat, notes, user)
    await _render_notifications(update, context)
