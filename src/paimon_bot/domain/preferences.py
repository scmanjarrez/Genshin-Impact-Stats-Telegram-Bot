"""Preference kinds and validation rules for user settings."""

from enum import StrEnum

from .limits import MAX_AUTODELETE_HOURS, MAX_RESIN, TEAPOT_STEP


class Preference(StrEnum):
    """User-configurable preference kinds."""

    RESIN = "resin"
    TEAPOT = "teapot"
    UPDATES = "updates"


class Alert(StrEnum):
    """Notification kinds a user can toggle."""

    RESIN = "resin"
    TEAPOT = "teapot"
    PARAMETRIC = "parametric"
    EXPEDITION = "expedition"
    CHECKIN = "checkin"
    MIMO = "mimo"


def validate_preference(
    pref: Preference,
    value: int,
    teapot_max: int,
) -> str | None:
    """Validate a preference value against its domain rules.

    Args:
        pref: The preference being set.
        value: The integer value proposed by the user.
        teapot_max: Maximum teapot currency capacity of the user.

    Returns:
        The error message if the value is invalid, otherwise None.
    """
    if pref is Preference.RESIN:
        if 0 < value < MAX_RESIN:
            return None
        return (
            "Resin notification threshold must be "
            f"greater than 0 and lower than {MAX_RESIN}."
        )
    if pref is Preference.TEAPOT:
        if 0 < value < teapot_max and value % TEAPOT_STEP == 0:
            return None
        return (
            "Teapot currency notification threshold must "
            f"be greater than 0, lower than {teapot_max} "
            f"and multiple of {TEAPOT_STEP}."
        )
    if value > 0:
        return None
    return "Updates interval must be greater than 0."


def validate_autodelete(hours: int) -> str | None:
    """Validate an auto-delete time window in hours.

    Args:
        hours: The number of hours proposed by the user.

    Returns:
        The error message if the value is invalid, otherwise None.
    """
    if 0 <= hours <= MAX_AUTODELETE_HOURS:
        return None
    return f"Hours must be between 0 and {MAX_AUTODELETE_HOURS}."


def autodelete_message(hours: int) -> str:
    """Build the confirmation message for an auto-delete setting.

    Args:
        hours: The auto-delete window in hours; 0 disables it.

    Returns:
        The human-readable confirmation message.
    """
    if hours == 0:
        return "Notifications will no longer be deleted automatically."
    return f"Notifications will be deleted after {hours} hour(s)."


def success_message(pref: Preference, value: int) -> str:
    """Build the confirmation message for an accepted preference.

    Args:
        pref: The preference that was updated.
        value: The value that was stored.

    Returns:
        The human-readable confirmation message.
    """
    if pref is Preference.RESIN:
        label = "Resin notification threshold"
    elif pref is Preference.TEAPOT:
        label = "Teapot currency notification threshold"
    else:
        label = "Updates interval"
    return f"{label} has been updated to {value}."
