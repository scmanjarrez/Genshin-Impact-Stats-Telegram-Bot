"""Fetch the Genshin Impact event calendar for accounts."""

import genshin

from paimon_bot.hoyolab.accounts import GenshinAccount


async def fetch_calendar(
    account: GenshinAccount,
) -> genshin.models.GenshinEventCalendar:
    """Fetch the Genshin event calendar of an account.

    Args:
        account: Genshin account whose in-game UID is queried.

    Returns:
        The Genshin event calendar model.
    """
    return await account.client.get_genshin_event_calendar(
        account.game_uid,
    )
