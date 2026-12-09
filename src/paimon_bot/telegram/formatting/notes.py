"""Formatters for Genshin real-time notes.

Builds the Telegram HTML summary of resin, teapot currency, commissions,
weekly boss discounts, expeditions and the last update time.
"""

from collections.abc import Sequence
from zoneinfo import ZoneInfo

from genshin.models import Expedition, Notes

from .common import format_timestamp


def format_notes(notes: Notes, tz: ZoneInfo) -> str:
    """Return the HTML summary of a real-time notes snapshot.

    Includes resin, teapot currency, parametric transformer, commissions,
    weekly boss discounts, expeditions and the current local time.

    Args:
        notes: Genshin notes snapshot of the player.
        tz: Timezone used for the last updated timestamp.

    Returns:
        The HTML formatted text summarizing the notes.
    """
    claimed = "Claimed" if notes.claimed_commission_reward else "Unclaimed"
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
        f"<b>Expeditions:</b>\n"
        f"{format_expeditions(notes.expeditions)}\n"
        f"<b>Last updated</b>: <code>{format_timestamp(tz)}</code>"
    )


def format_expeditions(expeditions: Sequence[Expedition]) -> str:
    """Return one HTML line per expedition, numbered from 1.

    Finished expeditions show 'Finished' instead of the remaining time.

    Args:
        expeditions: Expeditions of the player, in display order.

    Returns:
        The concatenated HTML lines, one per expedition.
    """
    lines = [
        f"    - Character {idx} => "
        f"<code>"
        f"{'Finished' if expedition.finished else expedition.remaining_time}"
        f"</code>\n"
        for idx, expedition in enumerate(expeditions, 1)
    ]
    return "".join(lines)
