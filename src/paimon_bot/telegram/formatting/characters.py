"""Format Genshin character listings and details as Telegram HTML."""

import html
from collections.abc import Sequence
from typing import Final

from genshin.models import (
    Character,
    GenshinDetailCharacter,
    GenshinDetailCharacters,
)

from paimon_bot.domain.pagination import (
    clamp_page,
    page_count,
    page_slice,
)

MAX_MESSAGE_LENGTH: Final[int] = 4096
"""Maximum length of a Telegram text message."""

ELLIPSIS: Final[str] = "…"
"""Marker appended when lines are omitted to fit the message limit."""


def format_characters_page(
    characters: Sequence[Character],
    *,
    page: int,
    page_size: int,
) -> str:
    """Format one page of the character roster as Telegram HTML.

    Shows one line per character with its name, level, constellation,
    friendship and weapon, under a 'Page X/Y' header.

    Args:
        characters: Characters owned by the player.
        page: Requested zero-based page index.
        page_size: Maximum number of characters shown per page.

    Returns:
        HTML text with the requested page, or a notice when there are
        no characters.
    """
    if not characters:
        return "No characters found."
    current = clamp_page(page, len(characters), page_size)
    total = page_count(len(characters), page_size)
    lines = [f"<b>Characters</b> Page {current + 1}/{total}", ""]
    lines.extend(
        _format_character_line(char)
        for char in page_slice(characters, current, page_size)
    )
    return _join_lines(lines)


def _format_character_line(char: Character) -> str:
    """Format a single roster entry as one HTML line.

    Args:
        char: Character with its equipped weapon.

    Returns:
        HTML text with the character summary.
    """
    name = html.escape(char.name)
    weapon = html.escape(char.weapon.name)
    return (
        f"    - <b>{name}</b>: "
        f"Lv <code>{char.level}</code>, "
        f"C<code>{char.constellation}</code>, "
        f"Friendship <code>{char.friendship}</code>, "
        f"<code>{weapon}</code> R<code>{char.weapon.refinement}</code>"
    )


def format_character_detail(detail: GenshinDetailCharacters) -> str:
    """Format the detail of the first character as Telegram HTML.

    Shows the level, constellation, talents with their levels, weapon
    and equipped artifacts by piece and set.

    Args:
        detail: Detailed characters record containing the character.

    Returns:
        HTML text with the character detail, or a notice when the
        record has no characters.
    """
    if not detail.characters:
        return "No character data."
    char = detail.characters[0]
    return _join_lines(_detail_lines(char))


def _detail_lines(char: GenshinDetailCharacter) -> list[str]:
    """Build the HTML lines of a character detail.

    Args:
        char: Detailed character to describe.

    Returns:
        The lines of the detail, in display order.
    """
    name = html.escape(char.name)
    weapon = char.weapon
    weapon_name = html.escape(weapon.name)
    weapon_line = (
        f"<b>Weapon</b>: <code>{weapon_name}</code> "
        f"Lv <code>{weapon.level}</code> "
        f"R<code>{weapon.refinement}</code>"
    )
    lines = [
        f"<b>{name}</b>",
        f"Level: <code>{char.level}</code>",
        f"Constellation: <code>C{char.constellation}</code>",
        "",
        "<b>Talents</b>:",
    ]
    lines.extend(
        f"    - {html.escape(skill.name)}: <code>{skill.level}</code>"
        for skill in char.skills
    )
    lines.extend(["", weapon_line, "", "<b>Artifacts</b>:"])
    lines.extend(
        f"    - {html.escape(piece.pos_name)}: "
        f"<code>{html.escape(piece.name)}</code> "
        f"+<code>{piece.level}</code> "
        f"(<code>{html.escape(piece.set.name)}</code>)"
        for piece in char.artifacts
    )
    return lines


def _join_lines(lines: Sequence[str]) -> str:
    """Join lines into a message that fits the Telegram length limit.

    Whole lines are kept until the limit would be exceeded, then the
    remaining lines are replaced by an ellipsis so HTML tags are never
    cut in the middle.

    Args:
        lines: HTML lines to join.

    Returns:
        The joined text, shorter than MAX_MESSAGE_LENGTH characters.
    """
    text = "\n".join(lines)
    if len(text) < MAX_MESSAGE_LENGTH:
        return text
    kept: list[str] = []
    size = 0
    for line in lines:
        if size + len(line) + 1 + len(ELLIPSIS) >= MAX_MESSAGE_LENGTH:
            break
        kept.append(line)
        size += len(line) + 1
    kept.append(ELLIPSIS)
    return "\n".join(kept)
