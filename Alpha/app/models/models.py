"""Domain models for the Alpha project.

Contains dataclasses for managing financial assets and conflict events.
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Conflict:
    """Data model representing a geopolitical event.

    Attributes:
        name (str): Title of the conflict.
        start_date (str): Beginning of the conflict (YYYY-MM-DD).
        description (str): Detailed context of the event.
    """

    name: str
    start_date: str
    description: str = ""

    @property
    def parsed_date(self) -> datetime:
        """Convert the start_date string to a datetime object."""
        return datetime.strptime(self.start_date, "%Y-%m-%d")


@dataclass
class Asset:
    """Data model representing a financial asset.

    Attributes:
        ticker: Stock symbol (e.g., 'AAPL').
        name: Full company or commodity name.
        sector: Industry sector (e.g., 'Technology', 'Energy').
    """

    ticker: str
    name: str
    sector: str
