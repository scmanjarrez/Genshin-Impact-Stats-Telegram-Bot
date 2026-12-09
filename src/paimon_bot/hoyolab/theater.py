"""Fetch Imaginarium Theater statistics for Genshin Impact accounts."""

import genshin

from paimon_bot.hoyolab.accounts import GenshinAccount


async def fetch_theater(
    account: GenshinAccount,
) -> genshin.models.ImgTheater:
    """Fetch the Imaginarium Theater record of a Genshin account.

    The endpoint ignores the previous season flag and always returns
    both seasons in the datas attribute: index 0 is the current season
    and index 1 is the previous one.

    Args:
        account: Genshin account whose in-game UID is queried.

    Returns:
        The Imaginarium Theater model holding both seasons.
    """
    return await account.client.get_imaginarium_theater(
        account.game_uid,
        need_detail=True,
    )
