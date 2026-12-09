"""Pure time arithmetic over Genshin notes and warning thresholds."""

from datetime import timedelta

from genshin.models import Notes

from .limits import MAX_RESIN, RESIN_MINUTES


def teapot_seconds(notes: Notes) -> int:
    """Return the seconds until the realm currency reaches its cap.

    Args:
        notes: Genshin notes snapshot of the player.

    Returns:
        Whole seconds of realm currency recovery time remaining.
    """
    return int(notes.remaining_realm_currency_recovery_time.total_seconds())


def longest_expedition(notes: Notes) -> timedelta:
    """Return the longest remaining expedition time.

    Args:
        notes: Genshin notes snapshot of the player.

    Returns:
        The maximum remaining expedition time, or a zero timedelta when
        there are no expeditions.
    """
    return max(
        (expedition.remaining_time for expedition in notes.expeditions),
        default=timedelta(0),
    )


def resin_warn_seconds(threshold: int) -> int:
    """Return the seconds of resin recovery that precede a threshold.

    Args:
        threshold: Resin amount that triggers the warning.

    Returns:
        Seconds needed to regenerate resin from the threshold to the cap.
    """
    return (MAX_RESIN - threshold) * RESIN_MINUTES * 60


def teapot_warn_seconds(notes: Notes, threshold: int) -> int:
    """Return the seconds until the realm currency reaches a threshold.

    The estimate assumes a constant recovery rate derived from the
    current realm currency and its cap.

    Args:
        notes: Genshin notes snapshot of the player.
        threshold: Realm currency amount that triggers the warning.

    Returns:
        Estimated seconds until the threshold is reached, or 0 when the
        rate cannot be computed (currency at cap or no recovery time).
    """
    missing = notes.max_realm_currency - notes.current_realm_currency
    total = teapot_seconds(notes)
    if missing <= 0 or total <= 0:
        return 0
    coin_sec = missing / total
    return int((threshold - notes.current_realm_currency) // coin_sec)


def seconds_until_warning(remaining_seconds: int, warn_seconds: int) -> int:
    """Return the delay before a warning should fire.

    Args:
        remaining_seconds: Seconds until the event reaches its cap.
        warn_seconds: Seconds before the cap at which to warn.

    Returns:
        Seconds to wait before the warning. Falls back to
        'remaining_seconds' when the warning point is already past.
    """
    warn = remaining_seconds - warn_seconds
    if warn <= 0:
        warn = remaining_seconds
    return warn
