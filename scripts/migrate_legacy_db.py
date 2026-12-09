"""Migrate the legacy Paimon database to the new schema."""

import argparse
import logging
import sqlite3
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from paimon_bot.db.models import Base, User

logger = logging.getLogger(__name__)

LEGACY_QUERY: Final = """
SELECT uid, resin_warn, resin, teapot_warn, teapot, teapot_max,
       parametric_warn, expedition_warn, updates
FROM users
"""


class MigrationError(Exception):
    """Raised when the migration cannot run safely."""


@dataclass(slots=True, frozen=True)
class MigrationArgs:
    """Command line arguments of the migration script.

    Attributes:
        source: Path of the legacy SQLite database (read only).
        target: Path of the new SQLite database to create.
        force: Whether an existing target database may be replaced.
    """

    source: Path
    target: Path
    force: bool


def parse_args(argv: Sequence[str] | None = None) -> MigrationArgs:
    """Parse the command line arguments of the migration script.

    Args:
        argv: Arguments to parse; defaults to the process arguments.

    Returns:
        The parsed migration arguments.
    """
    parser = argparse.ArgumentParser(
        description="Migrate the legacy Paimon database to the new schema.",
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=Path("paimon.db"),
        help="Legacy database path (read only). Default: paimon.db.",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=Path("data/paimon.db"),
        help="New database path to create. Default: data/paimon.db.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace the target database if it already exists.",
    )
    namespace = parser.parse_args(argv)
    return MigrationArgs(
        source=Path(namespace.source),
        target=Path(namespace.target),
        force=bool(namespace.force),
    )


def check_paths(args: MigrationArgs) -> tuple[Path, Path]:
    """Validate the source and target paths before migrating.

    Args:
        args: Parsed migration arguments.

    Returns:
        The resolved source and target paths.

    Raises:
        MigrationError: If source and target are the same file, or the
            target exists and force is not set.
    """
    source = args.source.resolve()
    target = args.target.resolve()
    if source == target:
        msg = "Source and target must be different files (no in-place)."
        raise MigrationError(msg)
    if target.exists() and not args.force:
        msg = "Target already exists. Use --force to replace it."
        raise MigrationError(msg)
    return source, target


def read_legacy_rows(source: Path) -> list[tuple[object, ...]]:
    """Read every row of the legacy users table in read-only mode.

    Args:
        source: Path of the legacy SQLite database.

    Returns:
        The raw rows in the order of LEGACY_QUERY columns.

    Raises:
        MigrationError: If the legacy database cannot be opened or read.
    """
    uri = f"{source.as_uri()}?mode=ro"
    try:
        with sqlite3.connect(uri, uri=True) as conn:
            rows: list[tuple[object, ...]] = conn.execute(
                LEGACY_QUERY
            ).fetchall()
    except sqlite3.Error as err:
        msg = "Cannot read the legacy database."
        raise MigrationError(msg) from err
    return rows


def to_user(row: tuple[object, ...]) -> User:
    """Convert one legacy row into a User model.

    Args:
        row: Raw legacy row in LEGACY_QUERY column order.

    Returns:
        The equivalent User model without a cookie token.

    Raises:
        TypeError: If a legacy integer column holds a non-integer value.
        ValueError: If the legacy uid is not numeric.
    """
    uid, resin_warn, resin, teapot_warn, teapot, teapot_max, par, exp, upd = (
        row
    )
    return User(
        user_id=int(str(uid)),
        resin_warn=resin_warn == 1,
        teapot_warn=teapot_warn == 1,
        parametric_warn=par == 1,
        expedition_warn=exp == 1,
        resin=_as_int(resin),
        teapot=_as_int(teapot),
        teapot_max=_as_int(teapot_max),
        updates=_as_int(upd),
        cookie_token=None,
    )


def _as_int(value: object) -> int:
    """Return a legacy integer column value as an int.

    Args:
        value: Raw value read from the legacy database.

    Returns:
        The value converted to int.

    Raises:
        TypeError: If the value is not an integer.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        msg = "Legacy integer column holds a non-integer value."
        raise TypeError(msg)
    return value


def build_users(rows: Sequence[tuple[object, ...]]) -> list[User]:
    """Convert legacy rows into User models, skipping invalid uids.

    Args:
        rows: Raw legacy rows in LEGACY_QUERY column order.

    Returns:
        The valid users, in source order.
    """
    users: list[User] = []
    for index, row in enumerate(rows, start=1):
        try:
            users.append(to_user(row))
        except (TypeError, ValueError):
            logger.warning("Skipping legacy row %d: invalid data.", index)
    return users


def migrate(args: MigrationArgs) -> int:
    """Copy the legacy users into a freshly created database.

    Args:
        args: Parsed migration arguments.

    Returns:
        The number of users written to the target database.

    Raises:
        MigrationError: If paths are invalid or the migration fails.
    """
    source, target = check_paths(args)
    rows = read_legacy_rows(source)
    users = build_users(rows)

    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        target.unlink()

    engine = create_engine(f"sqlite:///{target}")
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            session.add_all(users)
            session.commit()
    finally:
        engine.dispose()

    logger.info("Read %d legacy rows.", len(rows))
    logger.info("Migrated %d users.", len(users))
    return len(users)


def main(argv: Sequence[str] | None = None) -> None:
    """Run the legacy database migration from the command line.

    Args:
        argv: Arguments to parse; defaults to the process arguments.

    Raises:
        SystemExit: With the error message if the migration fails.
    """
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        migrate(parse_args(argv))
    except MigrationError as err:
        raise SystemExit(str(err)) from err


if __name__ == "__main__":
    main()
