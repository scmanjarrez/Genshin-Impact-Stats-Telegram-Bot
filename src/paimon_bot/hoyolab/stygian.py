"""Fetch Stygian Onslaught statistics for Genshin Impact accounts."""

import genshin

from paimon_bot.hoyolab.accounts import GenshinAccount


async def fetch_stygian(
    account: GenshinAccount,
) -> list[genshin.models.HardChallenge]:
    """Fetch the Stygian Onslaught records of a Genshin account.

    Only the current season is available; previous seasons cannot be
    queried. Detailed data is requested by default.

    Args:
        account: Genshin account whose in-game UID is queried.

    Returns:
        The Stygian Onslaught challenges for the current season.
    """
    return await account.client.get_stygian_onslaught(account.game_uid)
