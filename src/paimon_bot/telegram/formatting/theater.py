"""Format Imaginarium Theater statistics as Telegram HTML.

Builds the Telegram HTML summary of an Imaginarium Theater season: the
best act reached, medals, the supporting characters and every act played.
"""

import html
from collections.abc import Sequence

from genshin.models import (
    Act,
    ImgTheater,
    ImgTheaterData,
    TheaterCharaType,
)

MAX_LENGTH = 4000
"""Safe upper bound for the length of the Telegram message."""

ELLIPSIS = "…"
NOT_AVAILABLE = "No Imaginarium Theater data for this season."


def format_theater(theater: ImgTheater, *, previous: bool) -> str:
    """Format an Imaginarium Theater season as Telegram HTML.

    Shows the season summary, the supporting characters and a summary of
    every act. Returns an explicit message when the theater is not
    unlocked or has no data for the season. The result is truncated to
    stay within the Telegram message limit.

    Args:
        theater: Imaginarium Theater record of the account.
        previous: Whether the data belongs to the previous season.

    Returns:
        HTML text with the Imaginarium Theater summary.
    """
    season = "Previous" if previous else "Current"
    header = f"⚜ <b>{season} Season</b> ⚜\n\n"
    data = _select_data(theater, previous=previous)
    if data is None:
        return _truncate(f"{header}{NOT_AVAILABLE}")
    body = (
        _format_summary(data)
        + _format_supporting(data)
        + _format_acts(data.acts)
    )
    return _truncate(header + body)


def _select_data(
    theater: ImgTheater,
    *,
    previous: bool,
) -> ImgTheaterData | None:
    """Select the season data of the theater record.

    Args:
        theater: Imaginarium Theater record of the account.
        previous: Whether the data belongs to the previous season.

    Returns:
        The season data, or None if the theater is locked or the season
        has no data.
    """
    if not theater.unlocked:
        return None
    index = 1 if previous else 0
    if index >= len(theater.datas):
        return None
    data = theater.datas[index]
    if not data.has_data:
        return None
    return data


def _format_summary(data: ImgTheaterData) -> str:
    """Format the summary of the season statistics.

    Args:
        data: Imaginarium Theater season data.

    Returns:
        HTML text with the season summary block.
    """
    stats = data.stats
    total = len(data.acts)
    passed = sum(1 for act in data.acts if act.medal_obtained)
    ratio = passed / total * 100 if total else 0.0
    difficulty = stats.difficulty.name.replace("_", " ").title()
    start = data.schedule.start_datetime.strftime("%Y-%m-%d")
    end = data.schedule.end_datetime.strftime("%Y-%m-%d")
    return (
        "<b>Summary</b>:\n"
        f"    - <b>Difficulty:</b> <code>{difficulty}</code>\n"
        f"    - <b>Deepest act:</b> <code>{stats.best_record}</code>\n"
        f"    - <b>Medals:</b> <code>{stats.medal_num}</code>\n"
        f"    - <b>Acts with medal:</b> "
        f"<code>{passed}/{total} ({ratio:.0f}%)</code>\n"
        f"    - <b>Fantasia Flowers used:</b> "
        f"<code>{stats.fantasia_flowers_used}</code>\n"
        f"    - <b>Audience support triggers:</b> "
        f"<code>{stats.audience_support_trigger_num}</code>\n"
        f"    - <b>Player assists:</b> "
        f"<code>{stats.player_assists}</code>\n"
        f"    - <b>Period:</b> <code>{start} - {end}</code>\n\n"
    )


def _format_supporting(data: ImgTheaterData) -> str:
    """Format the supporting characters used across the acts.

    Args:
        data: Imaginarium Theater season data.

    Returns:
        HTML text listing each supporting character once.
    """
    names = _supporting_names(data.acts)
    if not names:
        return "<b>Supporting characters</b>: none\n\n"
    lines = "".join(f"    » <code>{name}</code>\n" for name in names)
    return f"<b>Supporting characters</b>:\n{lines}\n"


def _supporting_names(acts: Sequence[Act]) -> list[str]:
    """Collect the unique names of the supporting characters.

    Args:
        acts: Acts of the Imaginarium Theater season.

    Returns:
        Escaped supporting character names, in first-appearance order.
    """
    names = [
        html.escape(char.name)
        for act in acts
        for char in act.characters
        if char.type == TheaterCharaType.SUPPORT
    ]
    return list(dict.fromkeys(names))


def _format_acts(acts: Sequence[Act]) -> str:
    """Format the summary of every act played.

    Args:
        acts: Acts of the Imaginarium Theater season.

    Returns:
        HTML text with one entry per act, or an empty string if none.
    """
    if not acts:
        return ""
    lines = "\n".join(_format_act(act) for act in acts)
    return f"<b>Acts</b>:\n{lines}\n"


def _format_act(act: Act) -> str:
    """Format a single act with its medal state and characters.

    Args:
        act: Act of the Imaginarium Theater season.

    Returns:
        HTML text describing the act.
    """
    medal = "medal" if act.medal_obtained else "no medal"
    label = f"Act {act.round_id}"
    if act.is_arcana:
        suffix = "" if act.arcana_number is None else f" #{act.arcana_number}"
        label = f"{label} (Arcana{suffix})"
    title = f"    - <b>{label}</b>: <i>{medal}</i>"
    if not act.characters:
        return title
    names = ", ".join(html.escape(char.name) for char in act.characters)
    return f"{title}\n        » <code>{names}</code>"


def _truncate(text: str) -> str:
    """Truncate the text to the message limit at a line boundary.

    Args:
        text: HTML text to limit.

    Returns:
        The text itself, or a shortened copy ending with an ellipsis.
    """
    if len(text) <= MAX_LENGTH:
        return text
    cut = text[: MAX_LENGTH - len(ELLIPSIS) - 1]
    line_end = cut.rfind("\n")
    if line_end > 0:
        cut = cut[:line_end]
    return f"{cut}\n{ELLIPSIS}"
