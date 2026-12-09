"""Format game announcements as Telegram HTML.

Builds the paged listing of announcements with their titles, subtitles
and start dates. Free text from the game is escaped before rendering.
"""

import html
from collections.abc import Sequence

from genshin.models import Announcement

from paimon_bot.domain.pagination import (
    clamp_page,
    page_count,
    page_slice,
)

_MAX_LENGTH = 4095
_MAX_FIELD_LENGTH = 200
_ELLIPSIS = "…"
_EMPTY_TEXT = "<i>No announcements available.</i>"
_DATE_FORMAT = "%Y-%m-%d"


def format_announcements_page(
    items: Sequence[Announcement],
    *,
    page: int,
    page_size: int,
) -> str:
    """Format one page of game announcements as Telegram HTML.

    Each entry shows the escaped title, the escaped subtitle and the
    start date. The result never exceeds the Telegram message limit.

    Args:
        items: Announcements of the whole listing.
        page: Requested zero-based page index.
        page_size: Maximum number of announcements shown per page.

    Returns:
        HTML text with the requested page, or a placeholder if there are
        no announcements.
    """
    if not items:
        return _EMPTY_TEXT
    current = clamp_page(page, len(items), page_size)
    total = page_count(len(items), page_size)
    header = f"<b>Announcements</b> ({current + 1}/{total})"
    entries = [
        _format_entry(item) for item in page_slice(items, page, page_size)
    ]
    return _fit(header, entries)


def _format_entry(item: Announcement) -> str:
    """Format a single announcement entry.

    Args:
        item: Announcement to format.

    Returns:
        HTML text with the title, optional subtitle and start date.
    """
    title = html.escape(_clip(item.title, _MAX_FIELD_LENGTH))
    subtitle = html.escape(_clip(item.subtitle, _MAX_FIELD_LENGTH))
    date = item.start_time.strftime(_DATE_FORMAT)
    lines = [f"<b>{title}</b>"]
    if subtitle:
        lines.append(f"<i>{subtitle}</i>")
    lines.append(f"<code>{date}</code>")
    return "\n".join(lines)


def _fit(header: str, entries: Sequence[str]) -> str:
    """Join the header and entries without exceeding the length limit.

    Entries that do not fit are dropped and replaced by an ellipsis.

    Args:
        header: Header line of the page.
        entries: Formatted entries of the page, in display order.

    Returns:
        HTML text within the Telegram message limit.
    """
    text = header
    for entry in entries:
        candidate = f"{text}\n\n{entry}"
        if len(candidate) > _MAX_LENGTH:
            return f"{text}\n\n{_ELLIPSIS}"
        text = candidate
    return text


def _clip(text: str, limit: int) -> str:
    """Shorten plain text to a maximum length with an ellipsis.

    Args:
        text: Raw text to shorten. It must not be HTML-escaped yet.
        limit: Maximum number of characters, ellipsis included.

    Returns:
        The original text, or a shortened text ending in an ellipsis.
    """
    if len(text) <= limit:
        return text
    return f"{text[: limit - 1]}{_ELLIPSIS}"
