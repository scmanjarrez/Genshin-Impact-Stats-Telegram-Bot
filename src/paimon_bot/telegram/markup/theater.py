"""Pure builders for the inline keyboards of the theater menus.

Each function returns an InlineKeyboardMarkup with the same labels and
row layout as the abyss menus. Sending the messages is left to views.
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from paimon_bot.telegram.callback_data import Action, build_callback

from .common import build_button


def _back_to_menu() -> InlineKeyboardButton:
    """Build the button that returns to the main menu.

    Returns:
        The inline keyboard button.
    """
    return build_button("« Back to Menu", build_callback(Action.MAIN_MENU))


def theater_seasons_keyboard() -> InlineKeyboardMarkup:
    """Build the keyboard to pick the current or previous theater season.

    Returns:
        The keyboard with season buttons and a back button.
    """
    return InlineKeyboardMarkup(
        [
            [
                build_button(
                    "Current",
                    build_callback(Action.THEATER),
                ),
                build_button(
                    "Previous",
                    build_callback(Action.THEATER, "previous"),
                ),
            ],
            [_back_to_menu()],
        ]
    )


def theater_keyboard() -> InlineKeyboardMarkup:
    """Build the keyboard shown below a theater report.

    Returns:
        The keyboard with a back button to the seasons and to the menu.
    """
    return InlineKeyboardMarkup(
        [
            [
                build_button(
                    "« Back to Seasons",
                    build_callback(Action.THEATER_SEASONS),
                ),
                _back_to_menu(),
            ]
        ]
    )
