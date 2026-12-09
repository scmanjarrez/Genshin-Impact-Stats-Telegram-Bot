"""Pure builders for the inline keyboards of the paginated and refresh views.

Each function returns an InlineKeyboardMarkup with a refresh or page
navigation row followed by a back button. Sending the messages is left
to views.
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


def back_keyboard() -> InlineKeyboardMarkup:
    """Build the keyboard with only a back button to the main menu.

    Returns:
        The keyboard with a single row holding the back button.
    """
    return InlineKeyboardMarkup([[_back_to_menu()]])


def refresh_keyboard(action: Action) -> InlineKeyboardMarkup:
    """Build the keyboard with a refresh button and a back button.

    Args:
        action: The action re-run when the refresh button is pressed.

    Returns:
        The keyboard with a refresh row and a back row.
    """
    return InlineKeyboardMarkup(
        [
            [build_button("🔄 Refresh", build_callback(action))],
            [_back_to_menu()],
        ]
    )


def paged_keyboard(
    action: Action,
    page: int,
    total_pages: int,
) -> InlineKeyboardMarkup:
    """Build the keyboard to move between the pages of a list view.

    Pages start at 0. The previous button is omitted on the first page
    and the next button is omitted on the last page. The navigation row
    is left out when neither button applies.

    Args:
        action: The action that renders the paginated view.
        page: The zero-based index of the page being shown.
        total_pages: The number of pages available.

    Returns:
        The keyboard with an optional navigation row and a back row.
    """
    navigation: list[InlineKeyboardButton] = []
    if page > 0:
        navigation.append(
            build_button(
                "\N{SINGLE LEFT-POINTING ANGLE QUOTATION MARK} Prev",
                build_callback(action, str(page - 1)),
            ),
        )
    if page < total_pages - 1:
        navigation.append(
            build_button(
                "Next \N{SINGLE RIGHT-POINTING ANGLE QUOTATION MARK}",
                build_callback(action, str(page + 1)),
            ),
        )

    rows: list[list[InlineKeyboardButton]] = []
    if navigation:
        rows.append(navigation)
    rows.append([_back_to_menu()])
    return InlineKeyboardMarkup(rows)
