"""Fetch primogem diary entries for Genshin Impact accounts."""

import genshin

from paimon_bot.hoyolab.accounts import GenshinAccount


async def fetch_diary(
    account: GenshinAccount,
    month: int,
) -> genshin.models.Diary:
    """Fetch the primogem diary of a Genshin Impact account for a month.

    Args:
        account: Authenticated Genshin account to query.
        month: Month number of the diary to fetch, from 1 to 12.

    Returns:
        The primogem diary of the account's game UID for the given month.
    """
    return await account.client.get_genshin_diary(
        account.game_uid,
        month=month,
    )
