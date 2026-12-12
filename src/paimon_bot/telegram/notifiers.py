"""Scheduled warnings and periodic refresh of the notes message.

Schedules the one-shot warnings for resin, teapot currency, parametric
transformer and expeditions, and the periodic refresh of the notes
message. Job callbacks send the warnings and reschedule the next ones.
"""

import logging
from zoneinfo import ZoneInfo

from genshin.errors import GenshinException
from genshin.models import Notes
from telegram.ext import JobQueue

from paimon_bot.db.models import User
from paimon_bot.domain.notes import (
    longest_expedition,
    resin_warn_seconds,
    seconds_until_warning,
    teapot_seconds,
    teapot_warn_seconds,
)
from paimon_bot.hoyolab.notes import fetch_notes
from paimon_bot.telegram import replies
from paimon_bot.telegram.autodelete import send_notification
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.formatting.notes import format_notes
from paimon_bot.telegram.jobs import (
    JobKind,
    NotesTarget,
    has_job,
    job_name,
    remove_jobs,
)
from paimon_bot.telegram.markup.menus import notes_keyboard

logger = logging.getLogger(__name__)

SECONDS_PER_DAY = 24 * 60 * 60
"""Number of seconds in one day."""


def schedule_notifiers(
    queue: JobQueue[CustomContext],
    chat_id: int,
    notes: Notes,
    user: User,
) -> None:
    """Schedule the warnings derived from a notes snapshot.

    Resin, teapot currency and expedition warnings are replaced. The
    parametric warning is only scheduled when no such job exists yet.

    Args:
        queue: The job queue of the application.
        chat_id: Identifier of the chat receiving the warnings.
        notes: Genshin notes snapshot of the player.
        user: Stored thresholds and warning flags of the user.
    """
    _schedule_resin(queue, chat_id, notes, user)
    _schedule_teapot(queue, chat_id, notes, user)
    _schedule_parametric(queue, chat_id, notes, user)
    _schedule_expedition(queue, chat_id, notes, user)


def _reschedule(
    context: CustomContext,
    chat_id: int,
    notes: Notes,
    user: User,
) -> None:
    """Reschedule the warnings of a chat from the running job context.

    Args:
        context: Callback context of the running job.
        chat_id: Identifier of the chat receiving the warnings.
        notes: Genshin notes snapshot of the player.
        user: Stored thresholds and warning flags of the user.
    """
    schedule_notifiers(context.bot_data.job_queue, chat_id, notes, user)


def schedule_notes_refresh(
    queue: JobQueue[CustomContext],
    target: NotesTarget,
    minutes: int,
) -> None:
    """Schedule the periodic refresh of the notes message of a chat.

    Replaces any previous refresh job of the chat.

    Args:
        queue: The job queue of the application.
        target: Message that shows the notes and is refreshed.
        minutes: Interval between refreshes, in minutes.
    """
    name = job_name(JobKind.NOTES_REFRESH, target.chat_id)
    remove_jobs(queue, name)
    queue.run_repeating(
        refresh_notes,
        interval=minutes * 60,
        chat_id=target.chat_id,
        data=target,
        name=name,
    )


def _schedule_resin(
    queue: JobQueue[CustomContext],
    chat_id: int,
    notes: Notes,
    user: User,
) -> None:
    """Schedule the resin warning of a chat.

    Args:
        queue: The job queue of the application.
        chat_id: Identifier of the chat receiving the warning.
        notes: Genshin notes snapshot of the player.
        user: Stored thresholds and warning flags of the user.
    """
    name = job_name(JobKind.RESIN, chat_id)
    remove_jobs(queue, name)
    remaining = _resin_seconds(notes)
    if user.resin_warn and remaining > 0:
        delay = seconds_until_warning(
            remaining,
            resin_warn_seconds(user.resin),
        )
        queue.run_once(notify_resin, delay, chat_id=chat_id, name=name)


def _schedule_teapot(
    queue: JobQueue[CustomContext],
    chat_id: int,
    notes: Notes,
    user: User,
) -> None:
    """Schedule the teapot currency warning of a chat.

    Args:
        queue: The job queue of the application.
        chat_id: Identifier of the chat receiving the warning.
        notes: Genshin notes snapshot of the player.
        user: Stored thresholds and warning flags of the user.
    """
    name = job_name(JobKind.TEAPOT, chat_id)
    remove_jobs(queue, name)
    if user.teapot_warn and teapot_seconds(notes) > 0:
        delay = _teapot_delay(notes, user.teapot)
        queue.run_once(notify_teapot, delay, chat_id=chat_id, name=name)


def _schedule_parametric(
    queue: JobQueue[CustomContext],
    chat_id: int,
    notes: Notes,
    user: User,
) -> None:
    """Schedule the parametric transformer warning of a chat.

    Does nothing when the warning is already scheduled.

    Args:
        queue: The job queue of the application.
        chat_id: Identifier of the chat receiving the warning.
        notes: Genshin notes snapshot of the player.
        user: Stored thresholds and warning flags of the user.
    """
    name = job_name(JobKind.PARAMETRIC, chat_id)
    if not user.parametric_warn or has_job(queue, name):
        return
    delay = _parametric_delay(notes)
    if delay is not None:
        queue.run_once(notify_parametric, delay, chat_id=chat_id, name=name)


def _schedule_expedition(
    queue: JobQueue[CustomContext],
    chat_id: int,
    notes: Notes,
    user: User,
) -> None:
    """Schedule the expedition warning of a chat.

    Args:
        queue: The job queue of the application.
        chat_id: Identifier of the chat receiving the warning.
        notes: Genshin notes snapshot of the player.
        user: Stored thresholds and warning flags of the user.
    """
    name = job_name(JobKind.EXPEDITION, chat_id)
    remove_jobs(queue, name)
    remaining = int(longest_expedition(notes).total_seconds())
    if user.expedition_warn and remaining > 0:
        queue.run_once(
            notify_expedition,
            remaining,
            chat_id=chat_id,
            name=name,
        )


def _resin_seconds(notes: Notes) -> int:
    """Return the whole seconds until the resin reaches its cap.

    Args:
        notes: Genshin notes snapshot of the player.

    Returns:
        Seconds of resin recovery time remaining.
    """
    return int(notes.remaining_resin_recovery_time.total_seconds())


def _teapot_delay(notes: Notes, threshold: int) -> int:
    """Return the seconds before the teapot warning should fire.

    The warning fires when the threshold is reached. If the currency is
    already past the threshold, it fires when the currency reaches the
    cap instead.

    Args:
        notes: Genshin notes snapshot of the player.
        threshold: Realm currency amount that triggers the warning.

    Returns:
        Seconds to wait before the teapot warning.
    """
    to_threshold = teapot_warn_seconds(notes, threshold)
    if to_threshold > 0:
        return to_threshold
    return teapot_seconds(notes)


def _parametric_delay(notes: Notes) -> int | None:
    """Return the seconds before the parametric warning should fire.

    Whole remaining days are rounded up to the next full day, as the
    legacy bot did.

    Args:
        notes: Genshin notes snapshot of the player.

    Returns:
        Seconds to wait, or None when there is nothing to schedule.
    """
    parametric = notes.remaining_transformer_recovery_time
    if parametric is None:
        return None
    if parametric.days:
        return (parametric.days + 1) * SECONDS_PER_DAY
    seconds = int(parametric.total_seconds())
    return seconds if seconds > 0 else None


def _job_chat_id(context: CustomContext) -> int | None:
    """Return the chat identifier of the running job.

    Args:
        context: Callback context of the running job.

    Returns:
        The chat identifier, or None when the job has none.
    """
    job = context.job
    if job is None or job.chat_id is None:
        logger.error("Scheduled job has no chat identifier.")
        return None
    return job.chat_id


async def _snapshot(
    context: CustomContext,
    chat_id: int,
) -> tuple[Notes, User] | None:
    """Fetch the notes of a chat together with its stored user.

    Args:
        context: Callback context with the accounts and database.
        chat_id: Identifier of the chat whose notes are fetched.

    Returns:
        The notes and the user, or None when the notes cannot be fetched.
    """
    account = context.bot_data.accounts[chat_id]
    user = await context.bot_data.db.get_user(chat_id)
    try:
        notes = await fetch_notes(account)
    except GenshinException:
        logger.warning("Failed to fetch notes for chat %d.", chat_id)
        return None
    return notes, user


async def notify_resin(context: CustomContext) -> None:
    """Warn that the resin reached its cap or the user threshold.

    Reschedules the warnings of the chat with the fresh notes.

    Args:
        context: Callback context of the scheduled job.
    """
    chat_id = _job_chat_id(context)
    if chat_id is None:
        return
    snapshot = await _snapshot(context, chat_id)
    if snapshot is None:
        return
    notes, user = snapshot
    seconds = _resin_seconds(notes)
    if seconds == 0:
        await send_notification(
            context,
            chat_id,
            "‼ Hey, your resin has reached the cap!",
        )
    elif seconds <= resin_warn_seconds(user.resin):
        await send_notification(
            context,
            chat_id,
            f"⚠️ Hey, your resin is over {user.resin}!",
        )
    _reschedule(context, chat_id, notes, user)


async def notify_teapot(context: CustomContext) -> None:
    """Warn that the teapot currency reached its cap or the threshold.

    Reschedules the warnings of the chat with the fresh notes.

    Args:
        context: Callback context of the scheduled job.
    """
    chat_id = _job_chat_id(context)
    if chat_id is None:
        return
    snapshot = await _snapshot(context, chat_id)
    if snapshot is None:
        return
    notes, user = snapshot
    if teapot_seconds(notes) == 0:
        await send_notification(
            context,
            chat_id,
            "‼ Hey, your teapot currency has reached the cap!",
        )
    elif teapot_warn_seconds(notes, user.teapot) <= 0:
        await send_notification(
            context,
            chat_id,
            "⚠️ Hey, your teapot currency is over "
            f"{notes.current_realm_currency}!",
        )
    _reschedule(context, chat_id, notes, user)


async def notify_parametric(context: CustomContext) -> None:
    """Warn that the parametric transformer is out of cooldown.

    Args:
        context: Callback context of the scheduled job.
    """
    chat_id = _job_chat_id(context)
    if chat_id is None:
        return
    await send_notification(
        context,
        chat_id,
        "‼ Hey, your parametric is out of cooldown!",
    )


async def notify_expedition(context: CustomContext) -> None:
    """Warn that all expeditions have finished.

    Args:
        context: Callback context of the scheduled job.
    """
    chat_id = _job_chat_id(context)
    if chat_id is None:
        return
    await send_notification(
        context,
        chat_id,
        "‼ Hey, all your expeditions have finished!",
    )


async def refresh_notes(context: CustomContext) -> None:
    """Refresh the notes message of a chat and reschedule its warnings.

    Args:
        context: Callback context of the periodic job, whose data is the
            NotesTarget to edit.
    """
    job = context.job
    if job is None or not isinstance(job.data, NotesTarget):
        logger.error("Notes refresh job has no notes target.")
        return
    target = job.data
    snapshot = await _snapshot(context, target.chat_id)
    if snapshot is None:
        return
    notes, user = snapshot
    tz = ZoneInfo(context.bot_data.config.bot_settings.timezone)
    await replies.edit_message(
        context.bot,
        target.chat_id,
        target.message_id,
        format_notes(notes, tz),
        notes_keyboard(),
    )
    _reschedule(context, target.chat_id, notes, user)
