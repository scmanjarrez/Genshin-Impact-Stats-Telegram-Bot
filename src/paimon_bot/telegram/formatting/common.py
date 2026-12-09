"""Shared formatters for timestamps and durations.

The functions in this module are pure apart from reading the current
time when formatting a timestamp.
"""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

_TIMESTAMP_FORMAT = "%Y/%m/%d %H:%M:%S"


def format_timestamp(tz: ZoneInfo) -> str:
    """Return the current time formatted for display.

    The time is read from the clock and localized to the given timezone.

    Args:
        tz: Timezone used to localize the current time.

    Returns:
        The current time as 'YYYY/MM/DD HH:MM:SS' in the given timezone.
    """
    return datetime.now(tz).strftime(_TIMESTAMP_FORMAT)


def format_timedelta(delta: timedelta) -> str:
    """Return a duration as text.

    The output is the default string representation of the timedelta,
    kept as is to match the legacy notes messages.

    Args:
        delta: The duration to format.

    Returns:
        The duration text, identical to str(delta).
    """
    return str(delta)
