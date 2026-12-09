"""Fetch Imaginarium Theater statistics for Genshin Impact accounts."""

import genshin

from paimon_bot.hoyolab.accounts import GenshinAccount


async def fetch_theater(
    account: GenshinAccount,
    *,
    previous: bool,
) -> genshin.models.ImgTheater:
    """Fetch the Imaginarium Theater record of a Genshin account.

    Args:
        account: Genshin account whose in-game UID is queried.
        previous: Whether to fetch the previous season instead of the
            current one.

    Returns:
        The Imaginarium Theater model for the requested season.
    """
    return await account.client.get_imaginarium_theater(
        account.game_uid,
        previous=previous,
        need_detail=True,
    )
