"""Formatters for Genshin real-time notes.

Builds the Telegram HTML summary of resin, teapot currency, commissions,
weekly boss discounts, encounter points, the ongoing Archon Quest,
expeditions and the last update time.
"""

from collections.abc import Sequence
from datetime import timedelta
from zoneinfo import ZoneInfo

from genshin.models import (
    ArchonQuestProgress,
    ArchonQuestStatus,
    Expedition,
    Notes,
)

from .common import format_eta, format_timestamp


def format_notes(notes: Notes, tz: ZoneInfo) -> str:
    """Return the HTML summary of a real-time notes snapshot.

    Includes resin, teapot currency, parametric transformer, commissions,
    weekly boss discounts, stored encounter points, the Archon Quest,
    expeditions and the current local time. Remaining times are shown
    with their estimated finish date in the given timezone.

    Args:
        notes: Genshin notes snapshot of the player.
        tz: Timezone used for the estimated dates and the last updated
            timestamp.

    Returns:
        The HTML formatted text summarizing the notes.
    """
    claimed = "Claimed" if notes.claimed_commission_reward else "Unclaimed"
    resin_eta = format_eta(notes.remaining_resin_recovery_time, tz)
    realm_eta = format_eta(notes.remaining_realm_currency_recovery_time, tz)
    transformer = _format_transformer(
        notes.remaining_transformer_recovery_time,
        tz,
    )
    encounter = _format_encounter(notes, tz)
    archon_quest = _format_archon_quest(notes.archon_quest_progress)
    expeditions = format_expeditions(notes.expeditions, tz)
    return (
        f"<b>Resin:</b> "
        f"<code>"
        f"{notes.current_resin}/{notes.max_resin} "
        f"({resin_eta})"
        f"</code>\n"
        f"<b>Teapot Currency:</b> "
        f"<code>"
        f"{notes.current_realm_currency}/{notes.max_realm_currency} "
        f"({realm_eta})"
        f"</code>\n"
        f"<b>Parametric Transformer:</b> "
        f"<code>"
        f"{transformer}"
        f"</code>\n"
        f"<b>Commissions:</b> "
        f"<code>"
        f"{notes.completed_commissions}/{notes.max_commissions} "
        f"({claimed})"
        f"</code>\n"
        f"<b>Weekly Boss Discounts:</b> "
        f"<code>"
        f"{notes.remaining_resin_discounts}/{notes.max_resin_discounts}"
        f"</code>\n"
        f"{encounter}"
        f"{archon_quest}"
        f"<b>Expeditions ({len(notes.expeditions)}/"
        f"{notes.max_expeditions}):</b>\n"
        f"{expeditions}\n"
        f"<b>Last updated</b>: <code>{format_timestamp(tz)}</code>"
    )


def _format_transformer(delta: timedelta | None, tz: ZoneInfo) -> str:
    """Return the remaining time of the Parametric Transformer.

    The delta is converted to a plain timedelta through its total seconds,
    because TransformerTimedelta overrides the 'seconds' attribute.

    Args:
        delta: Remaining time until the transformer is ready, or None when
            the game did not provide it.
        tz: Timezone used to localize the estimated finish date.

    Returns:
        'Not obtained' when delta is None, otherwise the formatted ETA.
    """
    if delta is None:
        return "Not obtained"
    plain = timedelta(seconds=int(delta.total_seconds()))
    return format_eta(plain, tz)


def _format_encounter(notes: Notes, tz: ZoneInfo) -> str:
    """Return the HTML lines for stored encounter points, if visible.

    Adds the refresh countdown line only when the game provides it.

    Args:
        notes: Genshin notes snapshot of the player.
        tz: Timezone used to localize the refresh finish date.

    Returns:
        The HTML lines terminated by newlines, or an empty string when the
        encounter points are not visible.
    """
    if not notes.daily_task.attendance_visible:
        return ""
    points = f"{notes.daily_task.stored_attendance:.0f}"
    text = f"<b>Stored Encounter Points:</b> <code>{points}</code>\n"
    countdown = notes.daily_task.stored_attendance_refresh_countdown
    if countdown is not None:
        eta = format_eta(countdown, tz)
        text += f"<b>Encounter Points Refresh:</b> <code>{eta}</code>\n"
    return text


def _format_archon_quest(progress: ArchonQuestProgress) -> str:
    """Return the HTML line for the current Archon Quest, if any.

    Shows the chapter of the ongoing Archon Quest. When no quest is
    ongoing but the mainline is finished, shows 'Completed'. Otherwise
    the line is omitted.

    Args:
        progress: Archon Quest progress of the player.

    Returns:
        The HTML line terminated by a newline, or an empty string when
        the line must be omitted.
    """
    if not progress.archon_quest_unlocked:
        return ""
    ongoing = next(
        (
            quest
            for quest in progress.list
            if quest.status == ArchonQuestStatus.ONGOING
        ),
        None,
    )
    if ongoing is not None:
        status = f"{ongoing.chapter_num} - {ongoing.chapter_title}"
    elif progress.mainlines_finished:
        status = "Completed"
    else:
        return ""
    return f"<b>Archon Quest:</b> <code>{status}</code>\n"


def format_expeditions(
    expeditions: Sequence[Expedition],
    tz: ZoneInfo,
) -> str:
    """Return one HTML line per expedition, numbered from 1.

    Finished expeditions show 'Finished' instead of the remaining time,
    otherwise the remaining time and its estimated finish date are shown.

    Args:
        expeditions: Expeditions of the player, in display order.
        tz: Timezone used to localize the estimated finish dates.

    Returns:
        The concatenated HTML lines, one per expedition.
    """
    lines: list[str] = []
    for idx, expedition in enumerate(expeditions, 1):
        if expedition.finished:
            status = "Finished"
        else:
            status = format_eta(expedition.remaining_time, tz)
        lines.append(f"    - Character {idx} => <code>{status}</code>\n")
    return "".join(lines)
