"""Fetch profile statistics for Genshin Impact accounts."""

import genshin

from paimon_bot.hoyolab.accounts import GenshinAccount


async def fetch_profile(
    account: GenshinAccount,
) -> genshin.models.GenshinUserStats:
    """Fetch the profile statistics of a Genshin account.

    Args:
        account: Genshin account whose in-game UID is queried.

    Returns:
        The Genshin user statistics model for the account.
    """
    return await account.client.get_genshin_user(account.game_uid)
