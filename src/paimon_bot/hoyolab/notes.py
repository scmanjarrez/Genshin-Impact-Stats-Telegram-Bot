"""Fetch real-time notes for Genshin Impact accounts."""

import genshin

from paimon_bot.hoyolab.accounts import GenshinAccount


async def fetch_notes(account: GenshinAccount) -> genshin.models.Notes:
    """Fetch the real-time notes of a Genshin Impact account.

    Args:
        account: Authenticated Genshin account to query.

    Returns:
        The real-time notes of the account's game UID.
    """
    return await account.client.get_genshin_notes(account.game_uid)
