"""Helpers to build inline keyboard buttons for the bot menus.

Wraps the python-telegram-bot button constructor so that the menu
builders only deal with the display text and the serialized callback.
"""

from telegram import InlineKeyboardButton


def build_button(text: str, callback: str) -> InlineKeyboardButton:
    """Create an inline keyboard button with its callback data.

    Args:
        text: The label shown on the button.
        callback: The serialized callback data sent when pressed.

    Returns:
        The inline keyboard button.
    """
    return InlineKeyboardButton(text, callback_data=callback)
