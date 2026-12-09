"""Load and validate the application settings from the TOML file."""

import tomllib
from pathlib import Path
from typing import ClassVar, Final, Literal, Self
from zoneinfo import ZoneInfo

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    FilePath,
    SecretStr,
    field_validator,
    model_validator,
)

from paimon_bot.paths import FILES


def _to_kebab(name: str) -> str:
    """Convert a snake_case attribute name to a kebab-case TOML key.

    Args:
        name: The snake_case Python attribute name.

    Returns:
        The kebab-case key used in the TOML file.
    """
    return name.replace("_", "-")


_SECTION_CONFIG: Final[ConfigDict] = ConfigDict(
    frozen=True,
    alias_generator=_to_kebab,
    populate_by_name=True,
)
"""Shared Pydantic config for TOML sections with kebab-case aliases."""


class BotConfig(BaseModel):
    """Bot runtime configuration.

    Attributes:
        log_level: Logging verbosity.
        use_webhooks: Whether updates arrive through webhooks.
        webhook_url: Public URL registered as the Telegram webhook.
        webhook_listen: Local address the webhook server binds to.
        webhook_port: Local port the webhook server listens on.
        webhook_url_path: URL path served by the webhook server.
        webhook_secret_token: Optional secret token checked on webhooks.
        webhook_cert: Optional certificate file for self-signed setups.
        timezone: IANA timezone name used for scheduled jobs.
        daily_checkin: Whether the daily check-in job is enabled.
        daily_checkin_hour: Hour (0-23) of the daily check-in.
        daily_checkin_minute: Minute (0-59) of the daily check-in.
        mimo_auto: Whether the Traveling Mimo tasks are completed and
            claimed automatically.
    """

    model_config: ClassVar[ConfigDict] = _SECTION_CONFIG

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = (
        Field(description="Logging verbosity.")
    )
    use_webhooks: bool = Field(
        description="Whether updates arrive through webhooks.",
    )
    webhook_url: str = Field(
        default="",
        description="Public URL registered as the Telegram webhook.",
    )
    webhook_listen: str = Field(
        default="127.0.0.1",
        description="Local address the webhook server binds to.",
    )
    webhook_port: int = Field(
        default=8443,
        ge=1,
        le=65535,
        description="Local port the webhook server listens on.",
    )
    webhook_url_path: str = Field(
        default="",
        description="URL path served by the webhook server.",
    )
    webhook_secret_token: str | None = Field(
        default=None,
        description="Optional secret token checked on webhooks.",
    )
    webhook_cert: FilePath | None = Field(
        default=None,
        description="Optional certificate file for self-signed setups.",
    )
    timezone: str = Field(
        description="IANA timezone name used for scheduled jobs.",
    )
    daily_checkin: bool = Field(
        default=True,
        description="Whether the daily check-in job is enabled.",
    )
    daily_checkin_hour: int = Field(
        default=0,
        ge=0,
        le=23,
        description="Hour (0-23) of the daily check-in.",
    )
    daily_checkin_minute: int = Field(
        default=10,
        ge=0,
        le=59,
        description="Minute (0-59) of the daily check-in.",
    )
    mimo_auto: bool = Field(
        default=False,
        description=(
            "Whether the Traveling Mimo tasks are completed and claimed"
            " automatically."
        ),
    )

    @field_validator("timezone")
    @classmethod
    def _check_timezone(cls, value: str) -> str:
        """Ensure the timezone name is a valid IANA zone.

        Args:
            value: The timezone name read from the configuration.

        Returns:
            The unchanged timezone name when it is valid.

        Raises:
            ValueError: If the name is not a known zoneinfo zone.
        """
        try:
            _ = ZoneInfo(value)
        except (KeyError, ValueError) as err:
            msg = f"'{value}' is not a valid IANA timezone name"
            raise ValueError(msg) from err
        return value

    @model_validator(mode="after")
    def _check_webhook_url(self) -> Self:
        """Require a non-blank webhook URL when webhooks are enabled.

        Returns:
            The validated configuration instance.

        Raises:
            ValueError: If webhooks are enabled and the URL is blank.
        """
        if self.use_webhooks and not self.webhook_url.strip():
            msg = "webhook-url must be set when use-webhooks is enabled"
            raise ValueError(msg)
        return self


class TelegramConfig(BaseModel):
    """Telegram bot configuration.

    Attributes:
        token: Telegram bot API token.
    """

    model_config: ClassVar[ConfigDict] = _SECTION_CONFIG

    token: SecretStr = Field(description="Telegram bot API token.")


class PathsConfig(BaseModel):
    """Filesystem locations of the bot data files.

    Attributes:
        data_dir: Directory holding the cached and generated data files.
        database: Optional override of the SQLite database file.
    """

    model_config: ClassVar[ConfigDict] = _SECTION_CONFIG

    data_dir: Path = Field(
        default=Path("data"),
        description="Directory holding the cached and generated data files.",
    )
    database: Path | None = Field(
        default=None,
        description=(
            "Optional SQLite database file override. Defaults to"
            " '<data-dir>/paimon.db' when unset."
        ),
    )

    @property
    def database_path(self) -> Path:
        """Return the SQLite database file in use.

        Returns:
            The 'database' override when set, otherwise 'paimon.db' inside
            'data_dir'.
        """
        if self.database is not None:
            return self.database
        return self.data_dir / "paimon.db"


class GenshinAccountConfig(BaseModel):
    """Genshin Impact account linked to a Telegram chat.

    Attributes:
        alias: Human-readable name of the account.
        uid: In-game UID of the account.
        login_uid: HoYoLAB login user identifier, read from 'login-uid'.
        login_token: HoYoLAB login token, read from 'login-token'.
        cookie_token: HoYoLAB cookie token value.
        stoken: Optional season token used to renew the cookie token.
        login_mid: Optional HoYoLAB 'ltmid' cookie value, read from
            'login-mid'. Only used with v2 login tokens.
    """

    model_config: ClassVar[ConfigDict] = _SECTION_CONFIG

    alias: str = Field(description="Human-readable name of the account.")
    uid: int = Field(description="In-game UID of the account.")
    login_uid: int = Field(
        description="HoYoLAB login user identifier, read from 'login-uid'.",
    )
    login_token: SecretStr = Field(
        description="HoYoLAB login token, read from 'login-token'.",
    )
    cookie_token: SecretStr = Field(description="HoYoLAB cookie token value.")
    stoken: SecretStr | None = Field(
        default=None,
        description="Optional season token used to renew the cookie token.",
    )
    login_mid: SecretStr | None = Field(
        default=None,
        description=(
            "Optional HoYoLAB 'ltmid' cookie value, read from"
            " 'login-mid'. Only used with v2 login tokens."
        ),
    )


class AppConfig(BaseModel):
    """Complete application configuration.

    Sections are read from kebab-case TOML tables. The 'paths_settings'
    section is optional and falls back to its defaults.

    Attributes:
        bot_settings: Bot settings, read from 'bot-settings'.
        telegram_settings: Telegram settings, read from 'telegram-settings'.
        paths_settings: Data file locations, read from 'paths-settings'.
        genshin_accounts: Genshin accounts keyed by Telegram chat id.
    """

    model_config: ClassVar[ConfigDict] = _SECTION_CONFIG

    bot_settings: BotConfig = Field(
        description="Bot settings, read from 'bot-settings'.",
    )
    telegram_settings: TelegramConfig = Field(
        description="Telegram settings, read from 'telegram-settings'.",
    )
    paths_settings: PathsConfig = Field(
        default_factory=PathsConfig,
        description="Data file locations, read from 'paths-settings'.",
    )
    genshin_accounts: dict[int, GenshinAccountConfig] = Field(
        description="Genshin accounts keyed by Telegram chat id.",
    )


def load_config(path: Path = FILES.configuration) -> AppConfig:
    """Load and validate the application configuration from TOML.

    Args:
        path: TOML configuration file to read.

    Returns:
        The validated, immutable application configuration.

    Raises:
        OSError: If the configuration file cannot be read.
        ValidationError: If the TOML content does not match AppConfig.
    """
    with path.open("rb") as f:
        raw = tomllib.load(f)

    return AppConfig.model_validate(raw)
