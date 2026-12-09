"""Format Spiral Abyss summaries as Telegram HTML."""

from collections.abc import Sequence

from genshin.models import (
    AbyssRankCharacter,
    Battle,
    CharacterRanks,
    Floor,
    SpiralAbyss,
)

from paimon_bot.domain.limits import FLOORS


def format_abyss(
    abyss: SpiralAbyss,
    *,
    previous: bool,
    floor: int | None,
) -> str:
    """Format a Spiral Abyss season as Telegram HTML.

    Shows the season summary, the character rankings and the chambers
    of the selected floor, or of every tracked floor when floor is None.

    Args:
        abyss: Spiral Abyss data of the season.
        previous: Whether the data belongs to the previous season.
        floor: Floor to display, or None to display all tracked floors.

    Returns:
        HTML text with the Spiral Abyss summary.
    """
    sea = "Previous" if previous else "Current"
    return (
        f"⚜ <b>{sea} Season</b> ⚜\n\n"
        f"<b>Summary</b>:\n"
        f"    - <b>Deepest Descent:</b> "
        f"<code>"
        f"{abyss.max_floor}"
        f"</code>\n"
        f"    - <b>Battles Fought:</b> "
        f"<code>"
        f"{abyss.total_battles} ({abyss.total_stars} ⭐️)"
        f"</code>\n\n"
        f"{format_stats(abyss.ranks)}"
        f"{format_floors(abyss.floors, floor)}"
    )


def _select_floors(
    floors: Sequence[Floor],
    floor: int | None,
) -> list[Floor]:
    """Select the floors to display.

    Args:
        floors: Floors of the Spiral Abyss season.
        floor: Requested floor, or None for all tracked floors.

    Returns:
        Floors matching the request, restricted to tracked floors.
    """
    if floor is not None and floor in FLOORS:
        return [fl for fl in floors if fl.floor == floor]
    return [fl for fl in floors if fl.floor in FLOORS]


def format_floors(floors: Sequence[Floor], floor: int | None) -> str:
    """Format the chambers of the selected floors as Telegram HTML.

    Args:
        floors: Floors of the Spiral Abyss season.
        floor: Floor to display, or None to display all tracked floors.

    Returns:
        HTML text with the floors, or an empty string if none match.
    """
    parsed = "\n".join(
        "".join(
            f"    - <b>{fl.floor} - {ch.chamber}</b>: "
            f"{ch.stars}/{ch.max_stars} ⭐️\n"
            f"{format_battle_chars(ch.battles)}\n"
            for ch in fl.chambers
        )
        for fl in _select_floors(floors, floor)
    )
    if not parsed:
        return ""
    return f"<b>Floors:</b>\n{parsed}"


def format_battle_chars(battles: Sequence[Battle]) -> str:
    """Format the characters used in each battle of a chamber half.

    Args:
        battles: Battles of a chamber.

    Returns:
        HTML text with one line of character names per battle.
    """
    lines: list[str] = []
    for battle in battles:
        names = ", ".join(char.name for char in battle.characters)
        lines.append(f"    » <code>{names}</code>")
    return "\n".join(lines)


def format_stats(stats: CharacterRanks) -> str:
    """Format the character rankings of a Spiral Abyss season.

    Args:
        stats: Character rankings of the season.

    Returns:
        HTML text with every ranking, or an empty string if all are empty.
    """
    rankings = (
        stats.most_played,
        stats.most_kills,
        stats.strongest_strike,
        stats.most_damage_taken,
        stats.most_bursts_used,
        stats.most_skills_used,
    )
    if not any(rankings):
        return ""
    return (
        f"<b>Stats</b>:\n"
        f"    - <b>Most played</b>:\n"
        f"{format_stat_chars(stats.most_played)}\n"
        f"    - <b>Most kills</b>:\n"
        f"{format_stat_chars(stats.most_kills)}\n"
        f"    - <b>Strongest strike</b>:\n"
        f"{format_stat_chars(stats.strongest_strike)}\n"
        f"    - <b>Most damage taken</b>:\n"
        f"{format_stat_chars(stats.most_damage_taken)}\n"
        f"    - <b>Most bursts used</b>:\n"
        f"{format_stat_chars(stats.most_bursts_used)}\n"
        f"    - <b>Most skills used</b>:\n"
        f"{format_stat_chars(stats.most_skills_used)}\n\n"
    )


def format_stat_chars(chars: Sequence[AbyssRankCharacter]) -> str:
    """Format the characters of one character ranking.

    Args:
        chars: Ranked characters with their values.

    Returns:
        HTML text with one line per character.
    """
    return "\n".join(
        f"    » <code>{ch.name} ({ch.value})</code>" for ch in chars
    )
