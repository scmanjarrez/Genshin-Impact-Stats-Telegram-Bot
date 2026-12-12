"""Fixed text messages sent by the Telegram bot.

Holds the help text and the usage hints for commands that take arguments.
Texts are HTML formatted and sent with ParseMode.HTML.

Attributes:
    HELP: Help text listing every available command.
    REDEEM_USAGE: Hint shown when /redeem is called without a code.
    SET_USAGE: Hint shown when /set is called with wrong arguments.
    GET_USAGE: Hint shown when /get is called with wrong arguments.
    AUTODELETE_USAGE: Hint shown when /autodeletenotification is malformed.
"""

from typing import Final

HELP: Final[str] = (
    "Hello Traveler, use the following commands to interact with me:"
    "\n\n"
    "❔ /menu - Interact with me using UI."
    "\n"
    "❔ /redeem <code>code</code> - Redeem the gift code."
    "\n"
    "❔ /checkin - Claim the daily check-in reward and show its status."
    "\n"
    "❔ /set <code>type</code> <code>value</code> - Set "
    "<code>resin/teapot/updates</code> value. "
    "Default resin: 150. Default teapot: 2200. Default updates (minutes): 240"
    "\n"
    "❔ /get <code>type</code> - Get "
    "<code>resin/teapot/updates</code> current value."
    "\n"
    "❔ /autodeletenotification <code>hours</code> - Delete notifications "
    "automatically after the given hours (0 disables, max 48). "
    "Default: 6."
    "\n\n"
    "<b>Bot Usage</b>\n"
    "❔ /help - List of commands."
    "\n\n"
)

REDEEM_USAGE: Final[str] = (
    "Send the gift code to redeem, e.g. /redeem GENSHINGIFT"
)

SET_USAGE: Final[str] = (
    "Send the type and value to be set: "
    "resin, teapot or updates, e.g. /set resin 120, "
    "/set updates 720"
)

GET_USAGE: Final[str] = (
    "Send the type to retrieve: "
    "resin, teapot or updates, e.g. /get resin, "
    "/get updates"
)

AUTODELETE_USAGE: Final[str] = (
    "Send the hours after which notifications are deleted (0 disables), "
    "e.g. /autodeletenotification 6"
)
