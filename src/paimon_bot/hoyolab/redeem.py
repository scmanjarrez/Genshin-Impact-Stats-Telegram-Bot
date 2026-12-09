"""Redeem Genshin Impact gift codes, renewing cookies when needed."""

import dataclasses
import logging
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import TypeGuard

import genshin

from paimon_bot.hoyolab.accounts import (
    GenshinAccount,
    build_client,
)

logger = logging.getLogger(__name__)

REDEEMED_MESSAGE = "Code redeemed successfully."
INVALID_COOKIES_MESSAGE = "Invalid cookies. Check config file."
NO_STOKEN_MESSAGE = "Could not redeem cookie_token because stoken is empty."
RENEW_FAILED_MESSAGE = "Could not renew cookie_token using stoken."


class RedeemStatus(StrEnum):
    """Outcome categories of a gift code redemption attempt.

    Attributes:
        REDEEMED: The code was redeemed successfully.
        REJECTED: HoYoLAB rejected the code.
        INVALID_COOKIES: Cookies are invalid and could not be recovered.
        NO_STOKEN: Cookies are invalid and no season token is available.
        RENEW_FAILED: The cookie token could not be renewed from the stoken.
    """

    REDEEMED = "redeemed"
    REJECTED = "rejected"
    INVALID_COOKIES = "invalid_cookies"
    NO_STOKEN = "no_stoken"
    RENEW_FAILED = "renew_failed"


@dataclass(slots=True, frozen=True)
class RedeemResult:
    """Result of a gift code redemption attempt.

    Attributes:
        status: Outcome category of the attempt.
        message: Human-readable message describing the outcome.
        new_cookie_token: Renewed cookie token, if one was obtained.
    """

    status: RedeemStatus
    message: str
    new_cookie_token: str | None


async def fetch_renewed_cookie_token(account: GenshinAccount) -> str | None:
    """Obtain a fresh cookie token using the account season token.

    Dispatches to the v2 or v1 renewal flow depending on the login token.

    Args:
        account: Genshin account holding the ltuid and stoken to use.

    Returns:
        The renewed cookie token, or None if it could not be obtained.
    """
    if account.stoken is None:
        return None
    if account.ltoken.startswith("v2_"):
        return await _renew_v2(account, account.stoken)
    return await _renew_v1(account, account.stoken)


async def _renew_v1(account: GenshinAccount, stoken: str) -> str | None:
    """Renew the cookie token from a legacy season token.

    Args:
        account: Genshin account holding the ltuid to renew.
        stoken: Legacy season token of the account.

    Returns:
        The renewed cookie token, or None if it could not be obtained.
    """
    try:
        resp = await genshin.fetch_cookie_with_cookie(
            {
                "ltuid": str(account.ltuid),
                "account_id": str(account.ltuid),
                "stoken": stoken,
            },
            source="SToken",
            target="CookieAccountInfo",
        )
    except (genshin.errors.GenshinException, OSError):
        logger.warning("Could not renew cookie token using stoken.")
        return None
    data: object = resp.get("data")
    if not _is_mapping(data):
        return None
    token: object = data.get("cookie_token")
    if not isinstance(token, str):
        return None
    return token


async def _renew_v2(account: GenshinAccount, stoken: str) -> str | None:
    """Renew the cookie token from a v2 season token.

    Requires the login-mid ('ltmid_v2') value of the account.

    Args:
        account: Genshin account holding the ltuid and ltmid to renew.
        stoken: v2 season token of the account.

    Returns:
        The renewed cookie token, or None if it could not be obtained.
    """
    if account.ltmid is None:
        logger.warning("login-mid is required to renew v2 cookies.")
        return None
    try:
        result = await genshin.fetch_cookie_with_stoken_v2(
            {
                "stoken": stoken,
                "stuid": str(account.ltuid),
                "ltmid_v2": account.ltmid,
            },
            token_types=[4],
        )
    except (genshin.errors.GenshinException, OSError):
        logger.warning("Could not renew v2 cookie token using stoken.")
        return None
    token = result.get("cookie_token_v2")
    if not isinstance(token, str):
        return None
    return token


def _is_mapping(value: object) -> TypeGuard[Mapping[str, object]]:
    """Check whether a value is a dictionary.

    Args:
        value: Value to check.

    Returns:
        True if the value is a dictionary, False otherwise.
    """
    return isinstance(value, dict)


async def redeem_code(account: GenshinAccount, code: str) -> RedeemResult:
    """Redeem a gift code for a Genshin Impact account.

    If the cookies are invalid, the cookie token is renewed from the
    season token and the redemption is retried once.

    Args:
        account: Genshin account to redeem the code for.
        code: Gift code to redeem.

    Returns:
        The outcome of the redemption attempt.
    """
    try:
        await account.client.redeem_code(
            code,
            account.game_uid,
            game=genshin.Game.GENSHIN,
        )
    except genshin.errors.RedemptionException as err:
        return RedeemResult(RedeemStatus.REJECTED, err.msg, None)
    except genshin.errors.InvalidCookies:
        return await _redeem_with_renewed_cookie(account, code)
    return RedeemResult(RedeemStatus.REDEEMED, REDEEMED_MESSAGE, None)


async def _redeem_with_renewed_cookie(
    account: GenshinAccount,
    code: str,
) -> RedeemResult:
    """Renew the cookie token and retry the redemption once.

    Args:
        account: Genshin account with invalid cookies.
        code: Gift code to redeem.

    Returns:
        The outcome of the redemption attempt with the renewed cookie.
    """
    if account.stoken is None:
        return RedeemResult(RedeemStatus.NO_STOKEN, NO_STOKEN_MESSAGE, None)
    token = await fetch_renewed_cookie_token(account)
    if token is None:
        return RedeemResult(
            RedeemStatus.RENEW_FAILED, RENEW_FAILED_MESSAGE, None
        )
    renewed = dataclasses.replace(
        account,
        client=build_client(
            account.ltuid, account.ltoken, token, ltmid=account.ltmid
        ),
    )
    try:
        await renewed.client.redeem_code(
            code,
            renewed.game_uid,
            game=genshin.Game.GENSHIN,
        )
    except genshin.errors.RedemptionException as err:
        return RedeemResult(RedeemStatus.REJECTED, err.msg, token)
    except genshin.errors.InvalidCookies:
        return RedeemResult(
            RedeemStatus.INVALID_COOKIES,
            INVALID_COOKIES_MESSAGE,
            token,
        )
    return RedeemResult(RedeemStatus.REDEEMED, REDEEMED_MESSAGE, token)
