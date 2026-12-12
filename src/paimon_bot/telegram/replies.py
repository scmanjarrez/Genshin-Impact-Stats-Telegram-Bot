"""Helpers to send, edit and acknowledge Telegram messages.

Wraps python-telegram-bot calls with the HTML parse mode and the link
preview settings used across the bot. Errors are logged, never printed.
"""

import logging
from collections.abc import Awaitable

from telegram import (
    Bot,
    InlineKeyboardMarkup,
    LinkPreviewOptions,
    Message,
    Update,
)
from telegram.constants import ParseMode
from telegram.error import BadRequest, TelegramError

logger = logging.getLogger(__name__)

_NO_PREVIEW = LinkPreviewOptions(is_disabled=True)


async def send(
    update: Update,
    text: str,
    *,
    quote: bool = True,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> None:
    """Reply to the incoming message with an HTML formatted text.

    Sends the text without a web page preview.

    Args:
        update: The update carrying the message to reply to.
        text: The HTML formatted text to send.
        quote: Whether the reply quotes the original message.
        reply_markup: Optional inline keyboard attached to the reply.

    Raises:
        ValueError: If the update has no message.
    """
    if update.message is None:
        msg = "Update has no message to reply to."
        raise ValueError(msg)
    await update.message.reply_html(
        text,
        do_quote=quote,
        reply_markup=reply_markup,
        link_preview_options=_NO_PREVIEW,
    )


async def send_to_chat(update: Update, text: str) -> None:
    """Send an HTML formatted text to the chat of a callback query.

    Args:
        update: The callback query update whose chat receives the text.
        text: The HTML formatted text to send.

    Raises:
        ValueError: If the update has no callback query or no message.
    """
    query = update.callback_query
    if query is None or query.message is None:
        msg = "Update has no callback query message."
        raise ValueError(msg)
    await query.message.chat.send_message(
        text,
        parse_mode=ParseMode.HTML,
    )


async def send_bot(
    bot: Bot,
    chat_id: int,
    text: str,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message:
    """Send an HTML formatted text to a chat using the bot directly.

    Args:
        bot: The bot instance used to send the text.
        chat_id: Identifier of the destination chat.
        text: The HTML formatted text to send.
        reply_markup: Optional inline keyboard attached to the message.

    Returns:
        The message sent to the chat.
    """
    return await bot.send_message(
        chat_id=chat_id,
        text=text,
        parse_mode=ParseMode.HTML,
        reply_markup=reply_markup,
        link_preview_options=_NO_PREVIEW,
    )


async def edit(
    update: Update,
    text: str,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> None:
    """Edit the message of a callback query with an HTML formatted text.

    Ignores the error raised when the new content equals the current one.
    Other Telegram errors are logged as warnings.

    Args:
        update: The callback query update whose message is edited.
        text: The new HTML formatted text.
        reply_markup: Optional inline keyboard for the edited message.

    Raises:
        ValueError: If the update has no callback query.
    """
    query = update.callback_query
    if query is None:
        msg = "Update has no callback query to edit."
        raise ValueError(msg)
    await _safe_edit(
        query.edit_message_text(
            text=text,
            parse_mode=ParseMode.HTML,
            reply_markup=reply_markup,
            link_preview_options=_NO_PREVIEW,
        )
    )


async def edit_message(
    bot: Bot,
    chat_id: int,
    message_id: int,
    text: str,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> None:
    """Edit a message identified by chat and message identifiers.

    Ignores the error raised when the new content equals the current one.
    Other Telegram errors are logged as warnings.

    Args:
        bot: The bot instance used to edit the message.
        chat_id: Identifier of the chat holding the message.
        message_id: Identifier of the message to edit.
        text: The new HTML formatted text.
        reply_markup: Optional inline keyboard for the edited message.
    """
    await _safe_edit(
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=message_id,
            text=text,
            parse_mode=ParseMode.HTML,
            reply_markup=reply_markup,
            link_preview_options=_NO_PREVIEW,
        )
    )


async def _safe_edit(edit_call: Awaitable[object]) -> None:
    """Await an edit call, tolerating unchanged content and API errors.

    Args:
        edit_call: The pending Telegram edit request to await.
    """
    try:
        await edit_call
    except BadRequest as err:
        if str(err).startswith("Message is not modified"):
            return
        logger.warning("Failed to edit message: %s", err, exc_info=True)


async def answer(update: Update, text: str | None = None) -> None:
    """Acknowledge a callback query, optionally showing a short text.

    Does nothing when the update carries no callback query.

    Args:
        update: The update whose callback query is acknowledged.
        text: Optional short text shown to the user.
    """
    query = update.callback_query
    if query is None:
        return
    try:
        await query.answer(text)
    except TelegramError:
        logger.warning("Failed to answer callback query.", exc_info=True)
