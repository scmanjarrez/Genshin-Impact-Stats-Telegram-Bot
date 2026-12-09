"""Pure builders for the inline keyboards of the character listing.

The character list is paged and each character opens a detail view.
Sending the messages is left to views.
"""

from collections.abc import Sequence

from genshin.models import Character
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from paimon_bot.domain.pagination import clamp_page, page_count, page_slice
from paimon_bot.telegram.callback_data import Action, build_callback

from .common import build_button

CHARACTERS_PER_ROW = 2
"""Number of character buttons placed on each keyboard row."""


def _back_to_menu() -> InlineKeyboardButton:
    """Build the button that returns to the main menu.

    Returns:
        The inline keyboard button.
    """
    return build_button("« Back to Menu", build_callback(Action.MAIN_MENU))


def _navigation_row(page: int, last: int) -> list[InlineKeyboardButton]:
    """Build the previous and next page buttons that exist.

    Args:
        page: The zero-based page currently shown.
        last: The zero-based index of the last page.

    Returns:
        The buttons for the adjacent pages, empty when there is none.
    """
    row: list[InlineKeyboardButton] = []
    if page > 0:
        row.append(
            build_button(
                "« Prev",
                build_callback(Action.CHARACTERS, str(page - 1)),
            )
        )
    if page < last:
        row.append(
            build_button(
                "Next »",
                build_callback(Action.CHARACTERS, str(page + 1)),
            )
        )
    return row


def characters_keyboard(
    characters: Sequence[Character],
    page: int,
    page_size: int,
) -> InlineKeyboardMarkup:
    """Build the keyboard listing one page of characters.

    The requested page is clamped to the valid range, and the clamped
    page is embedded in each character callback so that returning to
    the list keeps the same page.

    Args:
        characters: Full sequence of characters of the account.
        page: Requested zero-based page index.
        page_size: Maximum number of characters shown per page.

    Returns:
        The keyboard with character buttons, navigation and a back
        button.
    """
    current = clamp_page(page, len(characters), page_size)
    last = page_count(len(characters), page_size) - 1
    buttons = [
        build_button(
            f"{char.name} (Lv.{char.level})",
            build_callback(Action.CHARACTER, str(char.id), str(current)),
        )
        for char in page_slice(characters, current, page_size)
    ]
    rows: list[list[InlineKeyboardButton]] = [
        buttons[start : start + CHARACTERS_PER_ROW]
        for start in range(0, len(buttons), CHARACTERS_PER_ROW)
    ]
    navigation = _navigation_row(current, last)
    if navigation:
        rows.append(navigation)
    rows.append([_back_to_menu()])
    return InlineKeyboardMarkup(rows)


def character_detail_keyboard(page: int) -> InlineKeyboardMarkup:
    """Build the keyboard shown below a character detail.

    Args:
        page: The zero-based list page the character was opened from.

    Returns:
        The keyboard with a back button to the list and to the menu.
    """
    return InlineKeyboardMarkup(
        [
            [
                build_button(
                    "« Back to list",
                    build_callback(Action.CHARACTERS, str(page)),
                ),
                _back_to_menu(),
            ]
        ]
    )
