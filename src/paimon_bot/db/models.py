"""SQLAlchemy models for the bot database."""

from sqlalchemy import BigInteger
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from paimon_bot.domain.limits import DEFAULT_AUTODELETE_HOURS


class Base(DeclarativeBase):
    """Declarative base shared by every ORM model of the bot.

    Holds the metadata used to create the database schema.
    """


class User(Base):
    """Notification settings and cookie token of a Telegram user.

    Attributes:
        user_id: Telegram identifier of the user (primary key).
        resin_warn: Whether resin notifications are enabled.
        teapot_warn: Whether teapot currency notifications are enabled.
        parametric_warn: Whether parametric transformer alerts are enabled.
        expedition_warn: Whether expedition alerts are enabled.
        checkin_warn: Whether the daily check-in notice is enabled.
        mimo_warn: Whether the Mimo job notice is enabled.
        autodelete_hours: Hours before a notification is deleted; 0
            disables auto-deletion.
        resin: Resin threshold that triggers a notification.
        teapot: Teapot currency threshold that triggers a notification.
        teapot_max: Maximum teapot currency capacity of the user.
        updates: Update interval setting of the user.
        cookie_token: HoYoLAB cookie token, if one was stored.
    """

    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=False,
    )
    resin_warn: Mapped[bool] = mapped_column(default=True)
    teapot_warn: Mapped[bool] = mapped_column(default=True)
    parametric_warn: Mapped[bool] = mapped_column(default=True)
    expedition_warn: Mapped[bool] = mapped_column(default=True)
    checkin_warn: Mapped[bool] = mapped_column(default=True)
    mimo_warn: Mapped[bool] = mapped_column(default=True)
    autodelete_hours: Mapped[int] = mapped_column(
        default=DEFAULT_AUTODELETE_HOURS,
    )
    resin: Mapped[int] = mapped_column(default=150)
    teapot: Mapped[int] = mapped_column(default=2200)
    teapot_max: Mapped[int] = mapped_column(default=0)
    updates: Mapped[int] = mapped_column(default=240)
    cookie_token: Mapped[str | None] = mapped_column(default=None)
