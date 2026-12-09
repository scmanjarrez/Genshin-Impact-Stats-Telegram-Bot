"""Parse the command line, configure logging and run the Telegram bot."""

import argparse
import logging
from pathlib import Path
from typing import Final

from pydantic import ValidationError

from paimon_bot.paths import FILES
from paimon_bot.settings import load_config
from paimon_bot.telegram.application import (
    build_application,
    run_application,
)

logger = logging.getLogger(__name__)

NOISY_LOGGERS: Final[tuple[str, ...]] = (
    "httpx",
    "httpx2",
    "httpcore",
    "telegram.ext.ExtBot",
    "telegram.Bot",
    "apscheduler",
)
"""Loggers silenced to WARNING.

Telegram API URLs embed the bot token, so HTTP client, bot and
scheduler logs must stay quiet. The 'telegram' logger itself stays at
INFO to show lifecycle messages such as 'Application started'.
"""


class _Arguments(argparse.Namespace):
    """Command-line arguments of the bot.

    Attributes:
        config: Optional path to the TOML configuration file.
    """

    config: Path | None


def _parse_args() -> _Arguments:
    """Parse the command-line arguments of the bot.

    Returns:
        The parsed command-line arguments.
    """
    parser = argparse.ArgumentParser(
        prog="paimon-bot",
        description="Run the Paimon Telegram bot.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        metavar="PATH",
        help="TOML configuration file (default: config/config.toml)",
    )
    return parser.parse_args(namespace=_Arguments())


def _log_config_errors(err: ValidationError) -> None:
    """Log each configuration validation error without sensitive values.

    Only the location and message of each error are logged, because the
    inputs may hold secrets such as the Telegram token.

    Args:
        err: The validation error raised while loading the configuration.
    """
    for error in err.errors():
        location = ".".join(str(part) for part in error["loc"])
        logger.error(
            "Invalid configuration at '%s': %s",
            location,
            error["msg"],
        )


def main() -> None:
    """Run the Telegram bot with the TOML configuration.

    Configures logging, loads and validates the configuration and then
    runs the Telegram application with polling or webhooks, depending on
    the 'use-webhooks' setting. A missing or invalid configuration is
    logged as an error and the bot does not start.
    """
    args = _parse_args()

    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO,
    )
    logging.getLogger("telegram").setLevel(logging.INFO)
    for name in NOISY_LOGGERS:
        logging.getLogger(name).setLevel(logging.WARNING)

    config_path = FILES.configuration if args.config is None else args.config
    if not config_path.is_file():
        logger.error("File %s not found.", config_path)
        return

    try:
        config = load_config(config_path)
    except ValidationError as err:
        _log_config_errors(err)
        return

    logging.getLogger().setLevel(config.bot_settings.log_level)

    application = build_application(config)
    run_application(application, config)
