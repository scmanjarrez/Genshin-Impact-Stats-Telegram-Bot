"""Define the filesystem paths used by the bot."""

from dataclasses import dataclass
from pathlib import Path
from typing import Final


@dataclass(frozen=True, slots=True)
class Files:
    """Paths to the bot's important files.

    Only the TOML configuration path lives here, because it is the one
    file that cannot be stored inside the TOML itself.

    Attributes:
        configuration: TOML configuration file.
    """

    configuration: Path = Path("config/config.toml")


FILES: Final[Files] = Files()
"""Singleton instance with the bot file paths."""
