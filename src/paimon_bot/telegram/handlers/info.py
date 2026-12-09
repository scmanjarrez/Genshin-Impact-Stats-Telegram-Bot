"""Handlers for the informational commands."""

from telegram import Update

from paimon_bot.telegram import replies
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.handlers.guards import allowed_only
from paimon_bot.telegram.messages import HELP
from paimon_bot.telegram.views import menus


@allowed_only
async def handle_help(update: Update, _context: CustomContext) -> None:
    """Reply with the list of available commands.

    Args:
        update: The update carrying the /help command.
        _context: The callback context, unused by this handler.
    """
    await replies.send(update, HELP)


@allowed_only
async def handle_menu(update: Update, _context: CustomContext) -> None:
    """Send the main menu to the chat.

    Args:
        update: The update carrying the /menu command.
        _context: The callback context, unused by this handler.
    """
    await menus.send_main_menu(update)
