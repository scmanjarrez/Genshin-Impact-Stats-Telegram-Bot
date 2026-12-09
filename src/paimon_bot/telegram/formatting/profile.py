"""Format Genshin profile statistics as Telegram HTML.

Builds the summary of account statistics, the explored regions and the
Serenitea Pot realms of a Genshin user profile.
"""

import html
from collections.abc import Sequence

from genshin.models import (
    Exploration,
    GenshinUserStats,
    Stats,
    Teapot,
)

MAX_LENGTH = 4096
ELLIPSIS = "…"


def format_profile(stats: GenshinUserStats) -> str:
    """Format a Genshin user profile as Telegram HTML.

    Shows the account summary, one line per explored region and the
    Serenitea Pot realms when available. The text is cut at line
    boundaries when it would exceed the Telegram message limit.

    Args:
        stats: Genshin user statistics of the account.

    Returns:
        HTML text with the profile summary, shorter than 4096 characters.
    """
    lines = [
        f"<b>Trainer:</b> {html.escape(stats.info.nickname)}",
        "",
        *_format_summary(stats.stats),
        *_format_explorations(stats.explorations),
        *_format_teapot(stats.teapot),
    ]
    return _fit(lines)


def _format_summary(stats: Stats) -> list[str]:
    """Format the account statistics block.

    Args:
        stats: Overall statistics of the account.

    Returns:
        Lines of the summary block.
    """
    oculi = sum(
        (
            stats.anemoculi,
            stats.geoculi,
            stats.dendroculi,
            stats.electroculi,
            stats.hydroculi,
            stats.pyroculi,
            stats.lunoculi,
            stats.cryoculi,
        )
    )
    chests = sum(
        (
            stats.common_chests,
            stats.exquisite_chests,
            stats.precious_chests,
            stats.luxurious_chests,
            stats.remarkable_chests,
        )
    )
    abyss = html.escape(stats.spiral_abyss)
    return [
        "<b>Summary</b>:",
        f"    - <b>Active Days:</b> <code>{stats.days_active}</code>",
        f"    - <b>Achievements:</b> <code>{stats.achievements}</code>",
        f"    - <b>Characters:</b> <code>{stats.characters}</code>",
        f"    - <b>Spiral Abyss:</b> <code>{abyss}</code>",
        f"    - <b>Oculi:</b> <code>{oculi}</code>",
        f"    - <b>Chests:</b> <code>{chests}</code>",
        f"    - <b>Waypoints:</b> <code>{stats.unlocked_waypoints}</code>",
        f"    - <b>Domains:</b> <code>{stats.unlocked_domains}</code>",
    ]


def _format_explorations(explorations: Sequence[Exploration]) -> list[str]:
    """Format the explored regions, one line per region.

    Args:
        explorations: Explored regions of the account.

    Returns:
        Lines of the exploration block, or an empty list if none.
    """
    if not explorations:
        return []
    rows = [
        f"    - <b>{html.escape(region.name)}:</b> "
        f"<code>{region.explored:.1f}%</code>"
        for region in explorations
    ]
    return ["", "<b>Exploration</b>:", *rows]


def _format_teapot(teapot: Teapot | None) -> list[str]:
    """Format the Serenitea Pot realms.

    Args:
        teapot: Serenitea Pot of the account, or None if not available.

    Returns:
        Lines of the teapot block, or an empty list if there are no realms.
    """
    if teapot is None or not teapot.realms:
        return []
    rows = [f"    - {html.escape(realm.name)}" for realm in teapot.realms]
    return [
        "",
        f"<b>Serenitea Pot</b> (level <code>{teapot.level}</code>):",
        *rows,
    ]


def _fit(lines: list[str]) -> str:
    """Join lines into HTML text shorter than the Telegram limit.

    Args:
        lines: Lines of the message.

    Returns:
        The joined text, cut at a line boundary with an ellipsis when
        it would exceed the limit.
    """
    text = "\n".join(lines)
    if len(text) < MAX_LENGTH:
        return text
    kept: list[str] = []
    size = 0
    for line in lines:
        added = len(line) + 1
        if size + added + len(ELLIPSIS) > MAX_LENGTH:
            break
        kept.append(line)
        size += added
    return "\n".join([*kept, ELLIPSIS])
