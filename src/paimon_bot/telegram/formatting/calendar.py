"""Format the Genshin event calendar as Telegram HTML."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from html import escape

from genshin.models import Banner, Event, GenshinEventCalendar

from paimon_bot.domain.pagination import (
    clamp_page,
    page_count,
    page_slice,
)

MAX_TEXT_LENGTH = 4000
ELLIPSIS = "…"
DATE_FORMAT = "%Y-%m-%d %H:%M"


@dataclass(slots=True, frozen=True)
class CalendarEntry:
    """One flattened entry of the event calendar.

    Attributes:
        kind: Human-readable category of the entry.
        name: Raw name of the banner, event or challenge.
        end: End time of the entry, or None when unknown.
    """

    kind: str
    name: str
    end: datetime | None


def _from_banners(
    kind: str,
    banners: Sequence[Banner],
) -> list[CalendarEntry]:
    """Convert banners into calendar entries.

    Args:
        kind: Category label shared by all the banners.
        banners: Banners to convert.

    Returns:
        One calendar entry per banner.
    """
    return [
        CalendarEntry(kind=kind, name=banner.name, end=banner.end_time)
        for banner in banners
    ]


def _from_events(kind: str, events: Sequence[Event]) -> list[CalendarEntry]:
    """Convert events or challenges into calendar entries.

    Args:
        kind: Category label shared by all the events.
        events: Events or challenges to convert.

    Returns:
        One calendar entry per event.
    """
    return [
        CalendarEntry(kind=kind, name=event.name, end=event.end_time)
        for event in events
    ]


def _flatten(calendar: GenshinEventCalendar) -> list[CalendarEntry]:
    """Flatten banners, events and challenges into one list.

    Args:
        calendar: Genshin event calendar to flatten.

    Returns:
        Entries ordered as banners, events and challenges.
    """
    return [
        *_from_banners("Character Banner", calendar.character_banners),
        *_from_banners("Weapon Banner", calendar.weapon_banners),
        *_from_banners("Chronicled Banner", calendar.chronicled_banners),
        *_from_events("Event", calendar.events),
        *_from_events("Challenge", calendar.challenges),
    ]


def calendar_entry_count(calendar: GenshinEventCalendar) -> int:
    """Count the entries of the event calendar.

    Banners, events and challenges are all counted, as they are shown
    in the same paginated listing.

    Args:
        calendar: Genshin event calendar to count.

    Returns:
        The total number of flattened calendar entries.
    """
    return len(_flatten(calendar))


def _format_entry(entry: CalendarEntry) -> str:
    """Format a single calendar entry as Telegram HTML.

    Args:
        entry: Calendar entry to format.

    Returns:
        One HTML line with the kind, the escaped name and the end time.
    """
    until = ""
    if entry.end is not None:
        until = f" until <code>{entry.end.strftime(DATE_FORMAT)}</code>"
    return f"- <i>{entry.kind}</i>: <b>{escape(entry.name)}</b>{until}"


def format_calendar_page(
    calendar: GenshinEventCalendar,
    *,
    page: int,
    page_size: int,
) -> str:
    """Format one page of the event calendar as Telegram HTML.

    Banners, events and challenges are flattened into a single listing
    and paginated. The text is truncated with an ellipsis if it would
    exceed the Telegram message limit.

    Args:
        calendar: Genshin event calendar to display.
        page: Requested zero-based page index.
        page_size: Maximum number of entries shown per page.

    Returns:
        HTML text with the page header and its calendar entries.
    """
    entries = _flatten(calendar)
    total = page_count(len(entries), page_size)
    current = clamp_page(page, len(entries), page_size) + 1
    header = f"<b>Event Calendar</b>\n<b>Page {current}/{total}</b>\n\n"
    if not entries:
        return f"{header}No entries available."

    lines: list[str] = []
    size = len(header)
    for entry in page_slice(entries, page, page_size):
        line = _format_entry(entry)
        if size + len(line) + 1 > MAX_TEXT_LENGTH:
            lines.append(ELLIPSIS)
            break
        lines.append(line)
        size += len(line) + 1
    return header + "\n".join(lines)
