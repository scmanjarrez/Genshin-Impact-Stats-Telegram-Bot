"""Formatters for Genshin real-time notes.

Builds the Telegram HTML summary of resin, teapot currency, commissions,
weekly boss discounts, encounter points, the ongoing Archon Quest,
expeditions and the last update time.
"""

from collections.abc import Sequence
from zoneinfo import ZoneInfo

from genshin.models import (
    ArchonQuestProgress,
    ArchonQuestStatus,
    Expedition,
    Notes,
)

from .common import format_timestamp


def format_notes(notes: Notes, tz: ZoneInfo) -> str:
    """Return the HTML summary of a real-time notes snapshot.

    Includes resin, teapot currency, parametric transformer, commissions,
    weekly boss discounts, stored encounter points, the Archon Quest,
    expeditions and the current local time.

    Args:
        notes: Genshin notes snapshot of the player.
        tz: Timezone used for the last updated timestamp.

    Returns:
        The HTML formatted text summarizing the notes.
    """
    claimed = "Claimed" if notes.claimed_commission_reward else "Unclaimed"
    points = f"{notes.daily_task.stored_attendance:.0f}"
    encounter = (
        f"<b>Stored Encounter Points:</b> <code>{points}</code>\n"
        if notes.daily_task.attendance_visible
        else ""
    )
    archon_quest = _format_archon_quest(notes.archon_quest_progress)
    return (
        f"<b>Resin:</b> "
        f"<code>"
        f"{notes.current_resin}/{notes.max_resin} "
        f"({notes.remaining_resin_recovery_time})"
        f"</code>\n"
        f"<b>Teapot Currency:</b> "
        f"<code>"
        f"{notes.current_realm_currency}/{notes.max_realm_currency} "
        f"({notes.remaining_realm_currency_recovery_time})"
        f"</code>\n"
        f"<b>Parametric Transformer:</b> "
        f"<code>"
        f"{notes.remaining_transformer_recovery_time}"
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
        f"<b>Expeditions:</b>\n"
        f"{format_expeditions(notes.expeditions)}\n"
        f"<b>Last updated</b>: <code>{format_timestamp(tz)}</code>"
    )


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


def format_expeditions(expeditions: Sequence[Expedition]) -> str:
    """Return one HTML line per expedition, numbered from 1.

    Finished expeditions show 'Finished' instead of the remaining time.

    Args:
        expeditions: Expeditions of the player, in display order.

    Returns:
        The concatenated HTML lines, one per expedition.
    """
    lines: list[str] = []
    for idx, expedition in enumerate(expeditions, 1):
        status = (
            "Finished" if expedition.finished else expedition.remaining_time
        )
        lines.append(f"    - Character {idx} => <code>{status}</code>\n")
    return "".join(lines)
