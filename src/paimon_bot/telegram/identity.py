"""Resolve the Telegram identity of an update."""

from telegram import Update


def chat_id(update: Update) -> int:
    """Return the chat identifier of the effective chat.

    Args:
        update: Update to inspect.

    Returns:
        The chat identifier of the effective chat.

    Raises:
        ValueError: If the update has no effective chat.
    """
    if update.effective_chat is None:
        msg = "Update has no effective chat."
        raise ValueError(msg)

    return update.effective_chat.id
