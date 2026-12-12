"""Register the command and callback handlers on the application."""

from typing import Final

from telegram import BotCommand
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ExtBot,
    JobQueue,
    filters,
)

from paimon_bot.telegram.context import BotData, CustomContext
from paimon_bot.telegram.handlers.callbacks import handle_button
from paimon_bot.telegram.handlers.daily import handle_checkin
from paimon_bot.telegram.handlers.info import handle_help, handle_menu
from paimon_bot.telegram.handlers.preferences import (
    handle_autodeletenotification,
    handle_get,
    handle_set,
)
from paimon_bot.telegram.handlers.redeem import handle_redeem

COMMANDS: Final[tuple[BotCommand, ...]] = (
    BotCommand("help", "List of commands."),
    BotCommand("menu", "Interact with me using UI."),
    BotCommand("redeem", "Redeem the gift code."),
    BotCommand(
        "checkin", "Claim the daily check-in reward and show its status"
    ),
    BotCommand("set", "Set resin/teapot/updates values."),
    BotCommand("get", "Get resin/teapot/updates values."),
    BotCommand(
        "autodeletenotification",
        "Set hours before notifications are deleted (0 disables).",
    ),
)
"""Bot commands published in the Telegram command menu."""

type CustomApplication = Application[
    ExtBot[None],
    CustomContext,
    dict[str, object],
    dict[str, object],
    BotData,
    JobQueue[CustomContext],
]


def register_handlers(application: CustomApplication) -> None:
    """Add the command and callback handlers to the application.

    Commands ignore edited messages, as the legacy bot did. The auto-delete
    notification command is registered alongside the preference commands.

    Args:
        application: The application that dispatches the updates.
    """
    not_edited = ~filters.UpdateType.EDITED_MESSAGE
    application.add_handler(
        CommandHandler("start", handle_help, filters=not_edited)
    )
    application.add_handler(
        CommandHandler("help", handle_help, filters=not_edited)
    )
    application.add_handler(
        CommandHandler("menu", handle_menu, filters=not_edited)
    )
    application.add_handler(
        CommandHandler("redeem", handle_redeem, filters=not_edited)
    )
    application.add_handler(
        CommandHandler("checkin", handle_checkin, filters=not_edited)
    )
    application.add_handler(
        CommandHandler("set", handle_set, filters=not_edited)
    )
    application.add_handler(
        CommandHandler("get", handle_get, filters=not_edited)
    )
    application.add_handler(
        CommandHandler(
            "autodeletenotification",
            handle_autodeletenotification,
            filters=not_edited,
        )
    )
    application.add_handler(CallbackQueryHandler(handle_button))
