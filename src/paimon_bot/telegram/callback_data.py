"""Typed callback data codec for Telegram inline keyboard buttons.

Serializes a button action and its arguments into a compact string
separated by colons, and parses that string back into a typed object.
This module is pure: it does not depend on the Telegram library.
"""

from dataclasses import dataclass
from enum import StrEnum

CALLBACK_SEPARATOR = ":"
CALLBACK_MAX_BYTES = 64


class Action(StrEnum):
    """Enumerate every inline button action of the bot.

    Each member value is the wire representation of one menu or toggle.
    Back buttons reuse the menu they return to, and update buttons reuse
    the menu they refresh.
    """

    MAIN_MENU = "main"
    NOTES_MENU = "notes"
    DIARY_MONTH_MENU = "diary_months"
    DIARY_MENU = "diary"
    ABYSS_SEASONS_MENU = "abyss_seasons"
    ABYSS_FLOORS_MENU = "abyss_floors"
    ABYSS_MENU = "abyss"
    NOTIFICATIONS_MENU = "notifications"
    TOGGLE_RESIN = "toggle_resin"
    TOGGLE_TEAPOT = "toggle_teapot"
    TOGGLE_PARAMETRIC = "toggle_parametric"
    TOGGLE_EXPEDITION = "toggle_expedition"
    TOGGLE_CHECKIN = "toggle_checkin"
    TOGGLE_MIMO = "toggle_mimo"
    PROFILE = "profile"
    CHARACTERS = "characters"
    CHARACTER = "character"
    THEATER_SEASONS = "theater_seasons"
    THEATER = "theater"
    STYGIAN = "stygian"
    CALENDAR = "calendar"
    ANNOUNCEMENTS = "announcements"
    CHECKIN = "checkin"


@dataclass(slots=True, frozen=True)
class CallbackData:
    """Parsed callback payload of an inline keyboard button.

    Attributes:
        action: The button action to perform.
        args: Positional arguments that refine the action.
    """

    action: Action
    args: tuple[str, ...] = ()


def build_callback(action: Action, *args: str) -> str:
    """Serialize an action and its arguments into callback data.

    Args:
        action: The button action.
        *args: Positional arguments appended after the action.

    Returns:
        The callback string, with fields separated by colons.

    Raises:
        ValueError: If an argument contains the separator or the result
            exceeds the Telegram limit of 64 bytes.
    """
    for arg in args:
        if CALLBACK_SEPARATOR in arg:
            msg = f"Callback argument must not contain {CALLBACK_SEPARATOR!r}"
            raise ValueError(msg)

    data = CALLBACK_SEPARATOR.join((action.value, *args))
    if len(data.encode()) > CALLBACK_MAX_BYTES:
        msg = f"Callback data exceeds {CALLBACK_MAX_BYTES} bytes: {data!r}"
        raise ValueError(msg)
    return data


def parse_callback(data: str) -> CallbackData:
    """Parse callback data produced by build_callback.

    Args:
        data: The raw callback string received from Telegram.

    Returns:
        The typed callback payload with its action and arguments.

    Raises:
        ValueError: If the action is unknown.
    """
    head, *args = data.split(CALLBACK_SEPARATOR)
    try:
        action = Action(head)
    except ValueError as err:
        msg = f"Unknown callback action: {head!r}"
        raise ValueError(msg) from err
    return CallbackData(action=action, args=tuple(args))
