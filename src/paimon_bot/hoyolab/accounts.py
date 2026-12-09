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
        ltmid: Optional HoYoLAB 'ltmid' cookie value for v2 tokens.
    """

    client: genshin.Client
    game_uid: int
    ltuid: int
    stoken: str | None
    ltoken: str
    ltmid: str | None = None


def _cookie_name(value: str, classic: str, v2: str) -> str:
    """Pick the cookie name that matches the format of a token.

    Args:
        value: Token value whose format is inspected.
        classic: Cookie name used by legacy tokens.
        v2: Cookie name used by tokens with the 'v2_' prefix.

    Returns:
        The v2 cookie name if the token starts with 'v2_', else the
        classic one.
    """
    return v2 if value.startswith("v2_") else classic


def build_client(
    ltuid: int,
    ltoken: str,
    cookie_token: str,
    ltmid: str | None = None,
) -> genshin.Client:
    """Create a genshin client authenticated with HoYoLAB cookies.

    Cookie names are chosen independently for each token pair based on
    the token prefix: 'v2_' tokens use the '*_v2' cookie names, while
    legacy tokens use the classic ones. The 'ltmid_v2' cookie is only
    added when an 'ltmid' value is given together with a v2 login token.

    Args:
        ltuid: HoYoLAB login user identifier.
        ltoken: HoYoLAB login token.
        cookie_token: HoYoLAB cookie token.
        ltmid: Optional HoYoLAB 'ltmid' cookie value.

    Returns:
        A genshin client whose default game is Genshin Impact.
    """
    cookies: dict[str, str | int] = {
        _cookie_name(ltoken, "ltoken", "ltoken_v2"): ltoken,
        _cookie_name(ltoken, "ltuid", "ltuid_v2"): ltuid,
        _cookie_name(cookie_token, "account_id", "account_id_v2"): ltuid,
        _cookie_name(
            cookie_token,
            "cookie_token",
            "cookie_token_v2",
        ): cookie_token,
    }
    if ltmid is not None and ltoken.startswith("v2_"):
        cookies["ltmid_v2"] = ltmid
    client = genshin.Client(cookies)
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
    ltoken = config.login_token.get_secret_value()
    if cookie_token is None:
        cookie_token = config.cookie_token.get_secret_value()
    stoken = (
        None if config.stoken is None else config.stoken.get_secret_value()
    )
    ltmid = (
        None
        if config.login_mid is None
        else config.login_mid.get_secret_value()
    )
    return GenshinAccount(
        client=build_client(config.login_uid, ltoken, cookie_token, ltmid),
        game_uid=config.uid,
        ltuid=config.login_uid,
        stoken=stoken,
        ltoken=ltoken,
        ltmid=ltmid,
    )
