"""Route the inline keyboard callbacks to the menu views."""

import logging
from typing import Final

from genshin import GenshinException
from telegram import Update

from paimon_bot.domain.preferences import Alert
from paimon_bot.telegram import replies
from paimon_bot.telegram.callback_data import (
    Action,
    CallbackData,
    parse_callback,
)
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.handlers.guards import allowed_only
from paimon_bot.telegram.views import menus

logger = logging.getLogger(__name__)

INVALID_BUTTON_MESSAGE = "This button is no longer valid."
GENSHIN_ERROR_MESSAGE = "Could not reach HoYoLAB. Try again later."
PREVIOUS_SEASON = "previous"
_ALERTS: Final[dict[Action, Alert]] = {
    Action.TOGGLE_RESIN: Alert.RESIN,
    Action.TOGGLE_TEAPOT: Alert.TEAPOT,
    Action.TOGGLE_PARAMETRIC: Alert.PARAMETRIC,
    Action.TOGGLE_EXPEDITION: Alert.EXPEDITION,
}
"""Notification flag toggled by each notification button."""


def _month(args: tuple[str, ...]) -> int:
    """Return the diary month carried by the callback arguments.

    Args:
        args: Callback arguments holding exactly one month number.

    Returns:
        The month number of the diary.

    Raises:
        ValueError: If the arguments do not hold one integer.
    """
    if len(args) != 1:
        msg = f"Diary callback expects one month, got {args!r}."
        raise ValueError(msg)
    return int(args[0])


def _is_previous(args: tuple[str, ...]) -> bool:
    """Return whether the callback arguments select the previous season.

    Args:
        args: Callback arguments, empty or holding the previous marker.

    Returns:
        True when the previous season is selected, False otherwise.

    Raises:
        ValueError: If the arguments are neither empty nor the marker.
    """
    if not args:
        return False
    if args == (PREVIOUS_SEASON,):
        return True
    msg = f"Unexpected abyss season arguments: {args!r}."
    raise ValueError(msg)


def _abyss_target(args: tuple[str, ...]) -> tuple[bool, str]:
    """Return the season and floor carried by an abyss callback.

    Args:
        args: Callback arguments as '[previous] floor'.

    Returns:
        A pair with the previous flag and the floor label.

    Raises:
        ValueError: If the arguments do not match the expected layout.
    """
    match args:
        case (floor,):
            return False, floor
        case (season, floor) if season == PREVIOUS_SEASON:
            return True, floor
        case _:
            msg = f"Unexpected abyss arguments: {args!r}."
            raise ValueError(msg)


async def _dispatch(
    update: Update,
    context: CustomContext,
    callback: CallbackData,
) -> None:
    """Call the view that matches the action of the callback.

    Args:
        update: Callback query update carrying the pressed button.
        context: Callback context with the bot data.
        callback: Parsed callback payload of the pressed button.
    """
    args = callback.args
    match callback.action:
        case Action.MAIN_MENU:
            await menus.show_main_menu(update)
        case Action.NOTES_MENU:
            await menus.show_notes(update, context)
        case Action.DIARY_MONTH_MENU:
            await menus.show_diary_months(update, context)
        case Action.DIARY_MENU:
            await menus.show_diary(update, context, _month(args))
        case Action.ABYSS_SEASONS_MENU:
            await menus.show_abyss_seasons(update)
        case Action.ABYSS_FLOORS_MENU:
            await menus.show_abyss_floors(
                update,
                previous=_is_previous(args),
            )
        case Action.ABYSS_MENU:
            previous, floor = _abyss_target(args)
            await menus.show_abyss(
                update,
                context,
                previous=previous,
                floor=floor,
            )
        case Action.NOTIFICATIONS_MENU:
            await menus.show_notifications(update, context)
        case (
            Action.TOGGLE_RESIN
            | Action.TOGGLE_TEAPOT
            | Action.TOGGLE_PARAMETRIC
            | Action.TOGGLE_EXPEDITION
        ):
            alert = _ALERTS[callback.action]
            await menus.toggle_notification(update, context, alert)


@allowed_only
async def handle_button(update: Update, context: CustomContext) -> None:
    """Dispatch an inline keyboard callback to its menu view.

    Callbacks without valid data are acknowledged with a short notice.
    Genshin errors raised by the views are logged and reported.

    Args:
        update: Callback query update carrying the pressed button.
        context: Callback context with the bot data.
    """
    query = update.callback_query
    if query is None or query.data is None:
        logger.warning("Callback update without data.")
        await replies.answer(update, INVALID_BUTTON_MESSAGE)
        return

    try:
        callback = parse_callback(query.data)
        await _dispatch(update, context, callback)
    except ValueError:
        logger.warning("Invalid callback data.", exc_info=True)
        await replies.answer(update, INVALID_BUTTON_MESSAGE)
    except GenshinException:
        logger.warning("Genshin request failed.", exc_info=True)
        await replies.answer(update, GENSHIN_ERROR_MESSAGE)
