"""Fixed text messages sent by the Telegram bot.

Holds the help text and the usage hints for commands that take arguments.
Texts are HTML formatted and sent with ParseMode.HTML.

Attributes:
    HELP: Help text built from the command specifications.
    REDEEM_USAGE: Hint shown when /redeem is called without a code.
    SET_USAGE: Hint shown when /set is called with wrong arguments.
    GET_USAGE: Hint shown when /get is called with wrong arguments.
    AUTODELETE_USAGE: Hint shown when /autodeletenotification is malformed.
"""

from typing import Final

from paimon_bot.telegram.commands import build_help

HELP: Final[str] = build_help()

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
