"""Fetch game announcements for Genshin Impact accounts."""

from collections.abc import Sequence

import genshin

from paimon_bot.hoyolab.accounts import GenshinAccount


async def fetch_announcements(
    account: GenshinAccount,
) -> Sequence[genshin.models.Announcement]:
    """Fetch the Genshin Impact announcements visible to an account.

    Args:
        account: Genshin account whose in-game UID is queried.

    Returns:
        The announcements returned by HoYoLAB for the account UID.
    """
    return await account.client.get_genshin_announcements(
        uid=account.game_uid,
    )
