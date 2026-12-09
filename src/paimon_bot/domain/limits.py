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
