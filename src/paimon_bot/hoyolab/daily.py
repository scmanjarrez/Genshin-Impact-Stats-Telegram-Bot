"""Claim the daily check-in reward for Genshin Impact accounts."""

import logging
from enum import StrEnum

import genshin

from paimon_bot.hoyolab.accounts import GenshinAccount

logger = logging.getLogger(__name__)


class DailyClaimResult(StrEnum):
    """Outcome of a daily check-in claim attempt.

    Attributes:
        CLAIMED: The reward was claimed during this attempt.
        ALREADY_CLAIMED: The reward had already been claimed today.
        FAILED: The claim could not be completed.
    """

    CLAIMED = "claimed"
    ALREADY_CLAIMED = "already_claimed"
    FAILED = "failed"


async def claim_daily_reward(account: GenshinAccount) -> DailyClaimResult:
    """Claim the daily check-in reward of a Genshin account.

    Errors are logged and reported through the returned result instead
    of being raised, so one failing account does not stop a batch run.

    Args:
        account: Genshin account to claim the daily reward for.

    Returns:
        The outcome of the claim attempt.
    """
    try:
        await account.client.claim_daily_reward(reward=False)
    except genshin.errors.AlreadyClaimed:
        logger.info(
            "Daily reward already claimed for UID %s",
            account.game_uid,
        )
        return DailyClaimResult.ALREADY_CLAIMED
    except genshin.errors.GenshinException as err:
        logger.warning(
            "Daily claim failed for UID %s: %s",
            account.game_uid,
            type(err).__name__,
        )
        return DailyClaimResult.FAILED
    return DailyClaimResult.CLAIMED
