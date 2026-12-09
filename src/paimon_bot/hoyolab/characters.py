"""Fetch character roster and details for Genshin Impact accounts."""

from collections.abc import Sequence

import genshin

from paimon_bot.hoyolab.accounts import GenshinAccount


async def fetch_characters(
    account: GenshinAccount,
) -> Sequence[genshin.models.Character]:
    """Fetch the owned characters of a Genshin account.

    Args:
        account: Genshin account whose in-game UID is queried.

    Returns:
        The list of characters owned by the account.
    """
    return await account.client.get_genshin_characters(account.game_uid)


async def fetch_character_detail(
    account: GenshinAccount,
    character_id: int,
) -> genshin.models.GenshinDetailCharacters:
    """Fetch the detailed record of one character of a Genshin account.

    Args:
        account: Genshin account whose in-game UID is queried.
        character_id: Identifier of the character to fetch.

    Returns:
        The detailed characters model containing the requested character.
    """
    return await account.client.get_genshin_detailed_characters(
        account.game_uid,
        characters=[character_id],
    )
