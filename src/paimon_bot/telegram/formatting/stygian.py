"""Format Stygian Onslaught challenges as Telegram HTML."""

from collections.abc import Sequence
from html import escape

from genshin.models import HardChallenge, HardChallengeData

MAX_LENGTH = 4096
ELLIPSIS = "…"
EMPTY_TEXT = "No Stygian Onslaught data for the current season."
DATE_FORMAT = "%Y/%m/%d"


def format_stygian(challenges: Sequence[HardChallenge]) -> str:
    """Format Stygian Onslaught challenges as Telegram HTML.

    Shows, for each season, its name and period, followed by the single
    and multi player maximum difficulty, best time and boss summary.
    The text is truncated so it always fits in a Telegram message.

    Args:
        challenges: Stygian Onslaught challenges of the current season.

    Returns:
        HTML text with the Stygian Onslaught summary, or a notice when
        there are no challenges.
    """
    if not challenges:
        return EMPTY_TEXT
    lines: list[str] = []
    for challenge in challenges:
        lines.extend(_format_season(challenge))
    return _fit(lines)


def _format_season(challenge: HardChallenge) -> list[str]:
    """Format the header and both modes of one Stygian season.

    Args:
        challenge: Stygian Onslaught data of one season.

    Returns:
        HTML lines describing the season.
    """
    season = challenge.season
    start = season.start_at.strftime(DATE_FORMAT)
    end = season.end_at.strftime(DATE_FORMAT)
    lines = [
        f"<b>{escape(season.name)}</b>",
        f"<b>Period:</b> <code>{start} - {end}</code>",
    ]
    lines.extend(_format_mode("Single player", challenge.single_player))
    lines.extend(_format_mode("Multi player", challenge.multi_player))
    return lines


def _format_mode(label: str, data: HardChallengeData) -> list[str]:
    """Format the record and bosses of one player mode.

    Args:
        label: Display name of the player mode.
        data: Stygian Onslaught data of the player mode.

    Returns:
        HTML lines for the mode, or an empty list if it has no data.
    """
    if not data.has_data:
        return []
    lines = [f"<b>{label}</b>:"]
    best = data.best_record
    if best is not None:
        difficulty = f"<code>{best.difficulty}</code>"
        lines.append(f"    - <b>Max difficulty:</b> {difficulty}")
        best_time = _format_seconds(best.time_used)
        lines.append(f"    - <b>Best time:</b> <code>{best_time}</code>")
    lines.append("    - <b>Bosses:</b>")
    for challenge in data.challenges:
        boss = escape(challenge.enemy.name)
        time_used = _format_seconds(challenge.time_used)
        lines.append(f"        » <code>{boss}</code> ({time_used})")
    return lines


def _format_seconds(seconds: int) -> str:
    """Format a duration in seconds as minutes and seconds.

    Args:
        seconds: Duration in seconds.

    Returns:
        The duration as 'M:SS'.
    """
    minutes, rest = divmod(seconds, 60)
    return f"{minutes}:{rest:02d}"


def _fit(lines: Sequence[str]) -> str:
    """Join HTML lines, dropping trailing lines beyond the message limit.

    Each line is self-contained HTML, so cutting between lines keeps the
    tags balanced. An ellipsis marks the cut.

    Args:
        lines: Self-contained HTML lines.

    Returns:
        The joined text, shorter than the Telegram message limit.
    """
    text = "\n".join(lines)
    if len(text) < MAX_LENGTH:
        return text
    kept: list[str] = []
    size = 0
    for line in lines:
        separator = 1 if kept else 0
        # Reserve room for the newline and ellipsis that close the text.
        if size + separator + len(line) + 2 > MAX_LENGTH - 1:
            break
        kept.append(line)
        size += separator + len(line)
    return "\n".join([*kept, ELLIPSIS])
