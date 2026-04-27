"""Data Persistence and Caching Layer.
Ensures optimized data access for the UI and Visualizer.
"""  # noqa: D205

import sys
import tkinter as tk
from functools import cached_property

import pandas as pd

from ..services.datafetcher import (
    FinancialDataPipeline,
)
from ..utils.config import symbols_list
from ..utils.path_helper import resource_path

"""
Data Persistence and Caching Layer.
Ensures optimized data access for the UI and Visualizer.
"""


class DataLoader:
    """Handles CSV I/O and provides cached access to specific asset vectors.

    Uses @cached_property to prevent redundant disk reads.
    The data is loaded only once and then reused across the application.
    """

    def __init__(self):
        """Initialize the DataLoader (no immediate data loading)."""
        self.__data = None

    @cached_property
    def data(self) -> pd.DataFrame:
        """Load or update the master data CSV and return as a DataFrame.

        Runs the ETL pipeline if needed, then reads the CSV into memory.
        On failure, displays an error dialog and exits the application.

        Returns:
            pd.DataFrame with datetime index and asset price/volume columns.
        """
        success = FinancialDataPipeline(symbols=symbols_list).run()
        data_path = resource_path(
            "app/assets/data/data_Max.csv",
            write=True,
        )
        if not success:
            from tkinter import messagebox

            root = tk._default_root
            root.withdraw()
            messagebox.showerror(
                title="Error",
                message="Data pipeline failed to retrieve\
                 or update data. check your connection.",
            )
            if root:
                root.destroy()
            sys.exit(1)
        return pd.read_csv(
            data_path,
            parse_dates=["Date"],
            date_format="%Y-%m-%d",
            index_col="Date",
            engine="c",
        )

    def get_asset_data(self, column_name: str) -> pd.Series:
        """Retrieve a specific asset series by column name.

        The method accepts both plain ticker names (e.g., 'AAPL') and
        qualified names (e.g., 'AAPL_Close' or 'AAPL_Volume'). For plain
        tickers, it defaults to the '_Close' column.

        Args:
            column_name: Ticker symbol or full column name.

        Returns:
            pandas Series containing the requested price/volume data.

        Raises:
            ValueError: If the column (after transformation) does not exist
                        in the loaded DataFrame.
        """
        clean_name = column_name.strip()
        target_key = (
            clean_name
            if ("_Close" in clean_name) or ("_Volume" in clean_name)
            else f"{clean_name}_Close"
        )
        if target_key in self.data.columns:
            return self.data[target_key]
        raise ValueError(
            f"Column '{target_key}' not found. \
            : {self.data.columns.tolist()[:5]}..."
        )
