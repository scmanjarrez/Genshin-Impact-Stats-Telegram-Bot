"""Build the Telegram application and manage its lifecycle."""

import datetime as dt
import logging
from zoneinfo import ZoneInfo

import genshin
from telegram.ext import ApplicationBuilder, ContextTypes, JobQueue

from paimon_bot.db.repository import PaimonDatabase
from paimon_bot.domain.limits import DAILY_RESET_TIMEZONE
from paimon_bot.hoyolab.accounts import GenshinAccount, build_account
from paimon_bot.hoyolab.daily import DailyClaimResult, claim_daily_reward
from paimon_bot.hoyolab.notes import fetch_notes
from paimon_bot.settings import AppConfig
from paimon_bot.telegram.context import BotData, CustomContext
from paimon_bot.telegram.handler_registry import (
    CustomApplication,
    register_handlers,
)
from paimon_bot.telegram.jobs import JobKind, job_name

logger = logging.getLogger(__name__)

TEAPOT_REFRESH_DELAY: int = 1
"""Seconds after startup before the teapot capacities are refreshed."""

DAILY_CLAIM_DELAY: int = 1
"""Seconds after startup before the first daily check-in claim."""


async def refresh_teapot_max(context: CustomContext) -> None:
    """Store the current teapot capacity of every configured account.

    Failed accounts are logged and skipped so the rest still refresh.

    Args:
        context: Telegram callback context of the scheduled job.
    """
    db = context.bot_data.db
    for chat_id, account in context.bot_data.accounts.items():
        try:
            notes = await fetch_notes(account)
        except genshin.GenshinException as err:
            logger.warning(
                "Teapot refresh failed for chat %s: %s",
                chat_id,
                type(err).__name__,
            )
            continue
        await db.set_teapot_max(chat_id, notes.max_realm_currency)


async def claim_daily(context: CustomContext) -> None:
    """Claim the daily check-in reward of every configured account.

    Args:
        context: Telegram callback context of the scheduled job.
    """
    for chat_id, account in context.bot_data.accounts.items():
        result = await claim_daily_reward(account)
        _log_daily_result(chat_id, result)


def _log_daily_result(chat_id: int, result: DailyClaimResult) -> None:
    """Record the outcome of a daily claim without any secret value.

    Args:
        chat_id: Telegram identifier of the account owner.
        result: Outcome of the claim attempt.
    """
    if result is DailyClaimResult.CLAIMED:
        logger.info("Daily reward claimed for chat %s", chat_id)
    elif result is DailyClaimResult.FAILED:
        logger.warning("Daily reward not claimed for chat %s", chat_id)


async def _load_accounts(
    db: PaimonDatabase,
    config: AppConfig,
) -> dict[int, GenshinAccount]:
    """Build the authenticated accounts, storing their users first.

    Args:
        db: Database holding the users and their cookie tokens.
        config: Application configuration with the account entries.

    Returns:
        The Genshin accounts keyed by Telegram chat identifier.
    """
    accounts: dict[int, GenshinAccount] = {}
    for chat_id, acc_cfg in config.genshin_accounts.items():
        user = await db.ensure_user(chat_id)
        accounts[chat_id] = build_account(acc_cfg, user.cookie_token)
    return accounts


def _schedule_jobs(queue: JobQueue[CustomContext], config: AppConfig) -> None:
    """Schedule the startup refresh and the daily check-in jobs.

    Args:
        queue: Job queue of the Telegram application.
        config: Application configuration with the check-in settings.
    """
    _ = queue.run_once(refresh_teapot_max, TEAPOT_REFRESH_DELAY)
    if not config.bot_settings.daily_checkin:
        return
    _ = queue.run_once(claim_daily, DAILY_CLAIM_DELAY)
    checkin_time = dt.time(
        hour=config.bot_settings.daily_checkin_hour,
        minute=config.bot_settings.daily_checkin_minute,
        tzinfo=ZoneInfo(DAILY_RESET_TIMEZONE),
    )
    _ = queue.run_daily(
        claim_daily,
        time=checkin_time,
        name=job_name(JobKind.DAILY_CHECKIN, 0),
    )


async def post_init(application: CustomApplication, config: AppConfig) -> None:
    """Create the database tables, load the accounts and schedule the jobs.

    Args:
        application: Telegram application being initialized.
        config: Application configuration.

    Raises:
        RuntimeError: If the application has no job queue.
    """
    queue = application.job_queue
    if queue is None:
        msg = "Telegram application has no job queue; install job-queue."
        raise RuntimeError(msg)

    db_path = config.paths_settings.database_path
    db_path.parent.mkdir(parents=True, exist_ok=True)
    bot_data = application.bot_data
    await bot_data.db.create_all()
    bot_data.accounts.update(await _load_accounts(bot_data.db, config))
    _schedule_jobs(queue, config)
    logger.info(
        "Bot initialised: %d account(s) loaded",
        len(bot_data.accounts),
    )


async def post_shutdown(application: CustomApplication) -> None:
    """Close the database connection when the application stops.

    Args:
        application: Telegram application being shut down.
    """
    await application.bot_data.db.close()


def build_application(config: AppConfig) -> CustomApplication:
    """Build the Telegram application with handlers and lifecycle hooks.

    Args:
        config: Application configuration holding the Telegram token.

    Returns:
        The configured Telegram application, ready to run.
    """

    async def _post_init(application: CustomApplication) -> None:
        await post_init(application, config)

    db = PaimonDatabase(
        f"sqlite+aiosqlite:///{config.paths_settings.database_path}"
    )
    job_queue: JobQueue[CustomContext] = JobQueue()

    class _BoundBotData(BotData):
        """Bot data bound to the database, config and job queue."""

        def __init__(self) -> None:
            """Create the shared bot data with the bound dependencies."""
            super().__init__(
                db=db,
                accounts={},
                config=config,
                job_queue=job_queue,
            )

    context_types: ContextTypes[
        CustomContext,
        dict[str, object],
        dict[str, object],
        BotData,
    ] = ContextTypes(context=CustomContext, bot_data=_BoundBotData)
    application: CustomApplication = (
        ApplicationBuilder()
        .token(config.telegram_settings.token.get_secret_value())
        .context_types(context_types)
        .job_queue(job_queue)
        .build()
    )
    application.post_init = _post_init
    application.post_shutdown = post_shutdown
    register_handlers(application)
    return application


def run_application(
    application: CustomApplication,
    config: AppConfig,
) -> None:
    """Run the application with webhooks or long polling.

    Args:
        application: Telegram application built by build_application.
        config: Application configuration with the webhook settings.
    """
    bot = config.bot_settings
    if not bot.use_webhooks:
        logger.info("Starting bot (polling)")
        application.run_polling()
        return

    url_path = bot.webhook_url_path or (
        config.telegram_settings.token.get_secret_value()
    )
    logger.info(
        "Starting bot (webhook on %s:%d)",
        bot.webhook_listen,
        bot.webhook_port,
    )
    application.run_webhook(
        listen=bot.webhook_listen,
        port=bot.webhook_port,
        url_path=url_path,
        cert=bot.webhook_cert,
        webhook_url=f"{bot.webhook_url.rstrip('/')}/{url_path}",
        secret_token=bot.webhook_secret_token,
    )
