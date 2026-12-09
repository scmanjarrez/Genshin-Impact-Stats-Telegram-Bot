"""Fetch Spiral Abyss statistics for Genshin Impact accounts."""

import genshin

from paimon_bot.hoyolab.accounts import GenshinAccount


async def fetch_abyss(
    account: GenshinAccount,
    *,
    previous: bool,
) -> genshin.models.SpiralAbyss:
    """Fetch the Spiral Abyss record of a Genshin account.

    Args:
        account: Genshin account whose in-game UID is queried.
        previous: Whether to fetch the previous season instead of the
            current one.

    Returns:
        The Spiral Abyss model for the requested season.
    """
    return await account.client.get_genshin_spiral_abyss(
        account.game_uid,
        previous=previous,
    )
