"""Build authenticated HoYoLAB clients for Genshin Impact accounts."""

from dataclasses import dataclass

import genshin

from paimon_bot.settings import GenshinAccountConfig


@dataclass(slots=True, frozen=True)
class GenshinAccount:
    """Genshin Impact account bound to an authenticated HoYoLAB client.

    Attributes:
        client: Authenticated genshin client set to the Genshin game.
        game_uid: In-game UID of the account.
        ltuid: HoYoLAB login user identifier, needed for cookie renewal.
        stoken: Optional season token, needed for cookie renewal.
        ltoken: HoYoLAB login token, needed for cookie renewal.
    """

    client: genshin.Client
    game_uid: int
    ltuid: int
    stoken: str | None
    ltoken: str


def build_client(
    ltuid: int,
    ltoken: str,
    cookie_token: str,
) -> genshin.Client:
    """Create a genshin client authenticated with HoYoLAB cookies.

    Args:
        ltuid: HoYoLAB login user identifier.
        ltoken: HoYoLAB login token.
        cookie_token: HoYoLAB cookie token.

    Returns:
        A genshin client whose default game is Genshin Impact.
    """
    client = genshin.Client(
        {
            "ltoken": ltoken,
            "ltuid": ltuid,
            "account_id": ltuid,
            "cookie_token": cookie_token,
        },
    )
    client.default_game = genshin.Game.GENSHIN
    return client


def build_account(
    config: GenshinAccountConfig,
    cookie_token: str | None = None,
) -> GenshinAccount:
    """Create a Genshin account from its configuration entry.

    The cookie token stored in the database takes precedence over the one
    in the configuration file, since it may have been renewed at runtime.

    Args:
        config: Genshin account entry read from the configuration file.
        cookie_token: Optional cookie token stored in the database.

    Returns:
        The Genshin account with its authenticated HoYoLAB client.
    """
    ltoken = config.ltoken.get_secret_value()
    if cookie_token is None:
        cookie_token = config.cookie_token.get_secret_value()
    stoken = (
        None if config.stoken is None else config.stoken.get_secret_value()
    )
    return GenshinAccount(
        client=build_client(config.ltuid, ltoken, cookie_token),
        game_uid=config.uid,
        ltuid=config.ltuid,
        stoken=stoken,
        ltoken=ltoken,
    )
