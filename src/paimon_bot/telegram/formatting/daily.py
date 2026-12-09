"""Formatters for the Genshin daily check-in reward.

Builds the Telegram HTML summary of the check-in status and the outcome
of a claim attempt.
"""

from genshin.models import DailyRewardInfo

from paimon_bot.hoyolab.daily import DailyClaimResult


def format_checkin_status(info: DailyRewardInfo) -> str:
    """Return the HTML summary of the daily check-in status.

    Shows whether the check-in was done today, the number of rewards
    claimed this month and, only when positive, the missed rewards.

    Args:
        info: Daily reward status of the player.

    Returns:
        The HTML formatted text summarizing the check-in status.
    """
    status = "Signed in today" if info.signed_in else "Not signed in yet"
    text = (
        f"<b>Check-in:</b> <code>{status}</code>\n"
        f"<b>Claimed this month:</b> <code>{info.claimed_rewards}</code>"
    )
    missed = info.missed_rewards
    if missed > 0:
        text += f"\n<b>Missed rewards:</b> <code>{missed}</code>"
    return text


def format_claim_result(result: DailyClaimResult) -> str:
    """Return the HTML message for the outcome of a claim attempt.

    Args:
        result: Outcome of the daily check-in claim attempt.

    Returns:
        The HTML formatted text describing the claim outcome.
    """
    match result:
        case DailyClaimResult.CLAIMED:
            return "Daily check-in reward claimed."
        case DailyClaimResult.ALREADY_CLAIMED:
            return "Daily check-in reward already claimed today."
        case DailyClaimResult.FAILED:
            return "Could not claim the daily check-in reward."
