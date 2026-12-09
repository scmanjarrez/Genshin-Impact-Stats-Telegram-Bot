"""Pure builders for the inline keyboards of the bot menus.

Each function returns an InlineKeyboardMarkup with the same labels and
row layout as the legacy menus. Sending the messages is left to views.
"""

import calendar

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from paimon_bot.db.models import User
from paimon_bot.domain.limits import FLOORS
from paimon_bot.telegram.callback_data import Action, build_callback

from .common import build_button

DIARY_MONTHS_SHOWN = 3
"""Number of diary months offered, the current one included."""


def _back_to_menu() -> InlineKeyboardButton:
    """Build the button that returns to the main menu.

    Returns:
        The inline keyboard button.
    """
    return build_button("« Back to Menu", build_callback(Action.MAIN_MENU))


def _abyss_args(*, previous: bool) -> tuple[str, ...]:
    """Return the callback arguments that select the abyss season.

    Args:
        previous: Whether the previous season is selected.

    Returns:
        A tuple with 'previous' for the previous season, empty otherwise.
    """
    return ("previous",) if previous else ()


def notification_icon(*, enabled: bool) -> str:
    """Return the bell icon matching a notification flag.

    Args:
        enabled: Whether the notification is enabled.

    Returns:
        A bell icon when enabled, a muted bell icon otherwise.
    """
    return "🔔" if enabled else "🔕"


def main_keyboard() -> InlineKeyboardMarkup:
    """Build the main menu keyboard.

    Returns:
        The keyboard with one row per menu section.
    """
    return InlineKeyboardMarkup(
        [
            [
                build_button(
                    "🗒 Daily Notes 🗒",
                    build_callback(Action.NOTES_MENU),
                )
            ],
            [
                build_button(
                    "📖 Traveler's Diary 📖",
                    build_callback(Action.DIARY_MONTH_MENU),
                )
            ],
            [
                build_button(
                    "✨ Abyss ✨",
                    build_callback(Action.ABYSS_SEASONS_MENU),
                )
            ],
            [
                build_button(
                    "⚙️ Notifications ⚙️",
                    build_callback(Action.NOTIFICATIONS_MENU),
                )
            ],
        ]
    )


def notes_keyboard() -> InlineKeyboardMarkup:
    """Build the keyboard shown below the daily notes.

    Returns:
        The keyboard with an update button and a back button.
    """
    return InlineKeyboardMarkup(
        [
            [
                build_button(
                    "🔃 Update 🔃",
                    build_callback(Action.NOTES_MENU),
                )
            ],
            [_back_to_menu()],
        ]
    )


def diary_months_keyboard(month: int) -> InlineKeyboardMarkup:
    """Build the keyboard to pick one of the latest diary months.

    Months wrap around the year end, so January is followed by December.

    Args:
        month: The current month number, from 1 to 12.

    Returns:
        The keyboard with one button per month and a back button.
    """
    months = [
        ((month - 1 - offset) % 12) + 1 for offset in range(DIARY_MONTHS_SHOWN)
    ]
    return InlineKeyboardMarkup(
        [
            [
                build_button(
                    calendar.month_name[number],
                    build_callback(Action.DIARY_MENU, str(number)),
                )
                for number in months
            ],
            [_back_to_menu()],
        ]
    )


def diary_keyboard() -> InlineKeyboardMarkup:
    """Build the keyboard shown below a diary month.

    Returns:
        The keyboard with a back button to the months and to the menu.
    """
    return InlineKeyboardMarkup(
        [
            [
                build_button(
                    "« Back to Diary",
                    build_callback(Action.DIARY_MONTH_MENU),
                ),
                _back_to_menu(),
            ]
        ]
    )


def abyss_seasons_keyboard() -> InlineKeyboardMarkup:
    """Build the keyboard to pick the current or previous abyss season.

    Returns:
        The keyboard with season buttons and a back button.
    """
    return InlineKeyboardMarkup(
        [
            [
                build_button(
                    "Current",
                    build_callback(Action.ABYSS_FLOORS_MENU),
                ),
                build_button(
                    "Previous",
                    build_callback(Action.ABYSS_FLOORS_MENU, "previous"),
                ),
            ],
            [_back_to_menu()],
        ]
    )


def abyss_floors_keyboard(*, previous: bool) -> InlineKeyboardMarkup:
    """Build the keyboard to pick the abyss floor of a season.

    Args:
        previous: Whether the previous season is selected.

    Returns:
        The keyboard with an 'All' button, one button per floor and
        back buttons.
    """
    season = _abyss_args(previous=previous)
    return InlineKeyboardMarkup(
        [
            [
                build_button(
                    "All",
                    build_callback(Action.ABYSS_MENU, *season, "all"),
                )
            ],
            [
                build_button(
                    str(floor),
                    build_callback(Action.ABYSS_MENU, *season, str(floor)),
                )
                for floor in FLOORS
            ],
            [
                build_button(
                    "« Back to Seasons",
                    build_callback(Action.ABYSS_SEASONS_MENU),
                ),
                _back_to_menu(),
            ],
        ]
    )


def abyss_keyboard(*, previous: bool, floor: str) -> InlineKeyboardMarkup:
    """Build the keyboard shown below an abyss floor report.

    Args:
        previous: Whether the previous season is selected.
        floor: The floor label, or 'all' for every floor.

    Returns:
        The keyboard with an update button and back buttons.
    """
    season = _abyss_args(previous=previous)
    return InlineKeyboardMarkup(
        [
            [
                build_button(
                    "🔃 Update 🔃",
                    build_callback(Action.ABYSS_MENU, *season, floor),
                )
            ],
            [
                build_button(
                    "« Back to Floors",
                    build_callback(Action.ABYSS_FLOORS_MENU, *season),
                ),
                build_button(
                    "« Back to Seasons",
                    build_callback(Action.ABYSS_SEASONS_MENU),
                ),
                _back_to_menu(),
            ],
        ]
    )


def notifications_keyboard(user: User) -> InlineKeyboardMarkup:
    """Build the keyboard to toggle the notification flags of a user.

    Args:
        user: The user whose thresholds and flags are displayed.

    Returns:
        The keyboard with one toggle per alert and a back button.
    """
    return InlineKeyboardMarkup(
        [
            [
                build_button(
                    f"Resin ({user.resin}): "
                    f"{notification_icon(enabled=user.resin_warn)}",
                    build_callback(Action.TOGGLE_RESIN),
                )
            ],
            [
                build_button(
                    f"Teapot Currency ({user.teapot}): "
                    f"{notification_icon(enabled=user.teapot_warn)}",
                    build_callback(Action.TOGGLE_TEAPOT),
                )
            ],
            [
                build_button(
                    "Pt.Transformer: "
                    f"{notification_icon(enabled=user.parametric_warn)}",
                    build_callback(Action.TOGGLE_PARAMETRIC),
                )
            ],
            [
                build_button(
                    "Expeditions: "
                    f"{notification_icon(enabled=user.expedition_warn)}",
                    build_callback(Action.TOGGLE_EXPEDITION),
                )
            ],
            [_back_to_menu()],
        ]
    )
