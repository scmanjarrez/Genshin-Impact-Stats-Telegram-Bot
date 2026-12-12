"""Async repository for user settings stored in the database."""

from typing import Final

from sqlalchemy import Connection, inspect, select, text, update
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import InstrumentedAttribute

from paimon_bot.db.models import Base, User
from paimon_bot.domain.limits import DEFAULT_AUTODELETE_HOURS
from paimon_bot.domain.preferences import Alert, Preference

_PREFERENCE_COLUMNS: Final[dict[Preference, InstrumentedAttribute[int]]] = {
    Preference.RESIN: User.resin,
    Preference.TEAPOT: User.teapot,
    Preference.UPDATES: User.updates,
}
_ALERT_COLUMNS: Final[dict[Alert, InstrumentedAttribute[bool]]] = {
    Alert.RESIN: User.resin_warn,
    Alert.TEAPOT: User.teapot_warn,
    Alert.PARAMETRIC: User.parametric_warn,
    Alert.EXPEDITION: User.expedition_warn,
    Alert.CHECKIN: User.checkin_warn,
    Alert.MIMO: User.mimo_warn,
}
_MIGRATED_USER_COLUMNS: Final[tuple[tuple[str, str], ...]] = (
    ("checkin_warn", "BOOLEAN NOT NULL DEFAULT 1"),
    ("mimo_warn", "BOOLEAN NOT NULL DEFAULT 1"),
    (
        "autodelete_hours",
        f"INTEGER NOT NULL DEFAULT {DEFAULT_AUTODELETE_HOURS}",
    ),
)


class UserNotFoundError(LookupError):
    """Raised when a requested user does not exist in the database.

    The message holds the Telegram identifier that was not found.
    """


class PaimonDatabase:
    """Repository that reads and writes user records.

    The engine is created from a SQLAlchemy async URL. Sessions do not
    expire objects on commit, so returned users stay usable.
    """

    def __init__(self, url: str) -> None:
        """Create the engine and session factory for a database URL.

        Args:
            url: SQLAlchemy async database URL, such as a
                sqlite+aiosqlite URL pointing to a file.
        """
        self._engine: AsyncEngine = create_async_engine(url)
        self._sessions: async_sessionmaker[AsyncSession] = async_sessionmaker(
            self._engine, expire_on_commit=False
        )

    async def create_all(self) -> None:
        """Create the database schema if it does not exist yet.

        Creates every table declared on the shared metadata and adds
        any column missing from an existing 'users' table.
        """
        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            await conn.run_sync(_add_missing_columns)

    async def ensure_user(self, user_id: int) -> User:
        """Return the user, creating it with default settings if missing.

        Args:
            user_id: Telegram identifier of the user.

        Returns:
            The persisted user record.
        """
        async with self._sessions() as session, session.begin():
            user = await session.get(User, user_id)
            if user is None:
                user = User(user_id=user_id)
                session.add(user)
                await session.flush()
            return user

    async def get_user(self, user_id: int) -> User:
        """Return the user with the given identifier.

        Args:
            user_id: Telegram identifier of the user.

        Returns:
            The persisted user record.

        Raises:
            UserNotFoundError: If the user does not exist.
        """
        async with self._sessions() as session:
            return await _require(session, user_id)

    async def set_preference(
        self,
        user_id: int,
        pref: Preference,
        value: int,
    ) -> None:
        """Store a numeric preference for the user.

        Args:
            user_id: Telegram identifier of the user.
            pref: Preference to update.
            value: New value of the preference.

        Raises:
            UserNotFoundError: If the user does not exist.
        """
        column = _PREFERENCE_COLUMNS[pref]
        async with self._sessions() as session, session.begin():
            await _require(session, user_id)
            await session.execute(
                update(User)
                .where(User.user_id == user_id)
                .values({column: value}),
            )

    async def toggle_alert(self, user_id: int, kind: Alert) -> bool:
        """Flip the state of an alert for the user.

        Args:
            user_id: Telegram identifier of the user.
            kind: Alert to toggle.

        Returns:
            The new state of the alert.

        Raises:
            UserNotFoundError: If the user does not exist.
        """
        column = _ALERT_COLUMNS[kind]
        async with self._sessions() as session, session.begin():
            current = await session.scalar(
                select(column).where(User.user_id == user_id),
            )
            if current is None:
                raise UserNotFoundError(user_id)
            new_state = not current
            await session.execute(
                update(User)
                .where(User.user_id == user_id)
                .values({column: new_state}),
            )
            return new_state

    async def set_teapot_max(self, user_id: int, value: int) -> None:
        """Store the maximum teapot currency capacity of the user.

        Args:
            user_id: Telegram identifier of the user.
            value: New maximum teapot currency capacity.

        Raises:
            UserNotFoundError: If the user does not exist.
        """
        async with self._sessions() as session, session.begin():
            await _require(session, user_id)
            await session.execute(
                update(User)
                .where(User.user_id == user_id)
                .values({User.teapot_max: value}),
            )

    async def set_autodelete_hours(self, user_id: int, hours: int) -> None:
        """Store the auto-deletion delay of the user's notifications.

        Args:
            user_id: Telegram identifier of the user.
            hours: New delay in hours; 0 disables auto-deletion.

        Raises:
            UserNotFoundError: If the user does not exist.
        """
        async with self._sessions() as session, session.begin():
            await _require(session, user_id)
            await session.execute(
                update(User)
                .where(User.user_id == user_id)
                .values({User.autodelete_hours: hours}),
            )

    async def set_cookie_token(self, user_id: int, token: str) -> None:
        """Store the HoYoLAB cookie token of the user.

        Args:
            user_id: Telegram identifier of the user.
            token: Cookie token to store.

        Raises:
            UserNotFoundError: If the user does not exist.
        """
        async with self._sessions() as session, session.begin():
            await _require(session, user_id)
            await session.execute(
                update(User)
                .where(User.user_id == user_id)
                .values({User.cookie_token: token}),
            )

    async def close(self) -> None:
        """Dispose the engine and release its pooled connections."""
        await self._engine.dispose()


def _add_missing_columns(conn: Connection) -> None:
    """Add columns introduced after a database was first created.

    Runs an idempotent ALTER TABLE for each migrated user column that is
    absent from the existing 'users' table. Column names come from a
    fixed constant tuple, never from user input.

    Args:
        conn: Synchronous connection bound to the database.
    """
    existing = {col["name"] for col in inspect(conn).get_columns("users")}
    for name, ddl in _MIGRATED_USER_COLUMNS:
        if name not in existing:
            conn.execute(text(f"ALTER TABLE users ADD COLUMN {name} {ddl}"))


async def _require(session: AsyncSession, user_id: int) -> User:
    """Load a user or fail when it does not exist.

    Args:
        session: Session used to query the database.
        user_id: Telegram identifier of the user.

    Returns:
        The persisted user record.

    Raises:
        UserNotFoundError: If the user does not exist.
    """
    user = await session.get(User, user_id)
    if user is None:
        raise UserNotFoundError(user_id)
    return user
