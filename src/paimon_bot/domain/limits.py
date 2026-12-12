"""Game limits and reset settings used by the bot domain."""

from typing import Final

MAX_RESIN: Final[int] = 160
"""Maximum resin capacity of the player."""

RESIN_MINUTES: Final[int] = 8
"""Minutes needed to regenerate one unit of resin."""

TEAPOT_STEP: Final[int] = 30
"""Step that teapot currency thresholds must be a multiple of."""

FLOORS: Final[tuple[int, ...]] = (9, 10, 11, 12)
"""Spiral Abyss floors tracked by the bot."""

DAILY_RESET_TIMEZONE: Final[str] = "Asia/Shanghai"
"""IANA timezone of the daily game reset."""

CHARACTERS_PAGE_SIZE: Final[int] = 10
"""Number of characters shown per page."""

CALENDAR_PAGE_SIZE: Final[int] = 6
"""Number of calendar entries shown per page."""

ANNOUNCEMENTS_PAGE_SIZE: Final[int] = 8
"""Number of announcements shown per page."""

DEFAULT_AUTODELETE_HOURS: Final[int] = 6
"""Default hours before a notification is deleted; 0 disables."""

MAX_AUTODELETE_HOURS: Final[int] = 48
"""Telegram only lets bots delete messages younger than 48 hours."""
