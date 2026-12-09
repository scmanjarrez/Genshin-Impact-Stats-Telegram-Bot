"""Shared Telegram context types for handlers and bot setup."""

from dataclasses import dataclass

from telegram.ext import CallbackContext, ExtBot, JobQueue

from paimon_bot.db.repository import PaimonDatabase
from paimon_bot.hoyolab.accounts import GenshinAccount
from paimon_bot.settings import AppConfig


@dataclass(slots=True)
class BotData:
    """Shared data stored in the Telegram application.

    Attributes:
        db: Database access object.
        accounts: Genshin accounts keyed by Telegram chat identifier.
        config: Application configuration.
        job_queue: Job queue used to schedule notifications.
    """

    db: PaimonDatabase
    accounts: dict[int, GenshinAccount]
    config: AppConfig
    job_queue: JobQueue["CustomContext"]


class CustomContext(
    CallbackContext[
        ExtBot[None], dict[str, object], dict[str, object], BotData
    ]
):
    """Telegram callback context typed with the application data."""
