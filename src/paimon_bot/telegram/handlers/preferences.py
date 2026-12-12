"""Handle the /set, /get and /autodeletenotification commands."""

from telegram import Update

from paimon_bot.domain.preferences import (
    Preference,
    autodelete_message,
    success_message,
    validate_autodelete,
    validate_preference,
)
from paimon_bot.telegram import identity, messages, replies
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.handlers.guards import allowed_only

INTEGER_ERROR_MESSAGE = "Argument must be an integer."
SET_ARGS_COUNT = 2


def _parse_preference(raw: str) -> Preference | None:
    """Convert the preference name typed by the user into its kind.

    Args:
        raw: Preference name received as command argument.

    Returns:
        The matching preference kind, or None if the name is unknown.
    """
    try:
        return Preference(raw)
    except ValueError:
        return None


@allowed_only
async def handle_set(update: Update, context: CustomContext) -> None:
    """Store a preference value sent as the command arguments.

    Replies with the usage hint when the arguments are missing or
    malformed, and with the validation error when the value is rejected.

    Args:
        update: Update holding the /set command.
        context: Callback context with the bot data and command arguments.
    """
    args = context.args
    if args is None or len(args) != SET_ARGS_COUNT:
        await replies.send(update, messages.SET_USAGE)
        return

    try:
        value = int(args[1])
    except ValueError:
        await replies.send(update, INTEGER_ERROR_MESSAGE)
        return

    pref = _parse_preference(args[0])
    if pref is None:
        return

    chat_id = identity.chat_id(update)
    db = context.bot_data.db
    user = await db.get_user(chat_id)
    error = validate_preference(pref, value, user.teapot_max)
    if error is not None:
        await replies.send(update, error)
        return

    await db.set_preference(chat_id, pref, value)
    await replies.send(update, success_message(pref, value))


@allowed_only
async def handle_get(update: Update, context: CustomContext) -> None:
    """Reply with the current value of the preference in the arguments.

    Args:
        update: Update holding the /get command.
        context: Callback context with the bot data and command arguments.
    """
    args = context.args
    if args is None or len(args) != 1:
        await replies.send(update, messages.GET_USAGE)
        return

    pref = _parse_preference(args[0])
    if pref is None:
        return

    chat_id = identity.chat_id(update)
    user = await context.bot_data.db.get_user(chat_id)
    match pref:
        case Preference.RESIN:
            text = f"Current resin notification threshold set to {user.resin}."
        case Preference.TEAPOT:
            text = (
                "Current teapot currency notification threshold "
                f"set to {user.teapot}."
            )
        case Preference.UPDATES:
            text = f"Current updates interval set to {user.updates}."
    await replies.send(update, text)


@allowed_only
async def handle_autodeletenotification(
    update: Update,
    context: CustomContext,
) -> None:
    """Store the hours after which notifications are auto-deleted.

    Replies with the usage hint when the argument is missing or extra, with
    the integer error when it is not a number, and with the validation error
    when the hours are out of range.

    Args:
        update: Update holding the /autodeletenotification command.
        context: Callback context with the bot data and command arguments.
    """
    args = context.args
    if args is None or len(args) != 1:
        await replies.send(update, messages.AUTODELETE_USAGE)
        return

    try:
        hours = int(args[0])
    except ValueError:
        await replies.send(update, INTEGER_ERROR_MESSAGE)
        return

    error = validate_autodelete(hours)
    if error is not None:
        await replies.send(update, error)
        return

    chat_id = identity.chat_id(update)
    await context.bot_data.db.set_autodelete_hours(chat_id, hours)
    await replies.send(update, autodelete_message(hours))
