"""Single source of truth for bot commands and their help text.

Defines the command specifications used to build the Telegram command
menu and the HTML help message. This module must not import handlers,
the handler registry or messages to avoid circular imports.
"""

import html
from dataclasses import dataclass
from typing import Final

from telegram import BotCommand


@dataclass(slots=True, frozen=True)
class CommandSpec:
    """Specification of a bot command.

    Attributes:
        name: Command name without the leading slash.
        description: Short text shown in the Telegram command menu.
        args: HTML hint describing the command arguments.
        details: Extra HTML text shown only in the help message.
    """

    name: str
    description: str
    args: str = ""
    details: str = ""


SPECS: Final[tuple[CommandSpec, ...]] = (
    CommandSpec("help", "List of commands."),
    CommandSpec("menu", "Interact with me using UI."),
    CommandSpec(
        "redeem",
        "Redeem the gift code.",
        args="<code>code</code>",
    ),
    CommandSpec(
        "checkin",
        "Claim the daily check-in reward and show its status",
    ),
    CommandSpec(
        "set",
        "Set resin/teapot/updates values.",
        args="<code>type</code> <code>value</code>",
        details=(
            "Default resin: 150. Default teapot: 2200. "
            "Default updates (minutes): 240"
        ),
    ),
    CommandSpec(
        "get",
        "Get resin/teapot/updates values.",
        args="<code>type</code>",
    ),
    CommandSpec(
        "autodeletenotification",
        "Set hours before notifications are deleted (0 disables).",
        args="<code>hours</code>",
        details="Default: 6, max: 48.",
    ),
)

COMMANDS: Final[tuple[BotCommand, ...]] = tuple(
    BotCommand(spec.name, spec.description) for spec in SPECS
)

HELP_HEADER: Final[str] = (
    "Hello Traveler, use the following commands to interact with me:\n\n"
)


def build_help() -> str:
    """Build the HTML help message from the command specifications.

    Each command is rendered as one line with its arguments and details.
    Descriptions are HTML escaped so the message stays valid for the
    HTML parse mode, while arguments and details are passed through as
    they are because they already contain HTML markup.

    Returns:
        The help message in HTML format.
    """
    lines: list[str] = []
    for spec in SPECS:
        args = f" {spec.args}" if spec.args else ""
        details = f" {spec.details}" if spec.details else ""
        description = html.escape(spec.description)
        lines.append(f"❔ /{spec.name}{args} - {description}{details}\n")
    return HELP_HEADER + "".join(lines)
