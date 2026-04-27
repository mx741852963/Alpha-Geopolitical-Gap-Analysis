"""Data is pulled, processed, and then converted into a CSV file by this file."""

import logging
import sys
import tkinter as tk
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

from ..utils.path_helper import resource_path

logger = logging.getLogger(__name__)


class FinancialDataPipeline:
    """ETL (Extract, Transform, Load) pipeline for market data.

    Downloads price/volume data from Yahoo Finance, merges with existing CSV,
    cleans missing values, and saves the result.
    """

    def __init__(
        self,
        symbols: list,
        filename: str = None,
        threshold: float = 40.0,
    ):
        """Initialize pipeline parameters.

        Args:
            symbols: List of ticker symbols to fetch.
            filename: Path to the output CSV (auto‑generated if None).
            threshold: Maximum allowed missing data percentage per column.
        """
        if filename is None:
            data_dir = resource_path("app/assets/data", write=True)
            self.filename = (data_dir / "data_Max.csv").resolve()
        self.filename = str(
            resource_path(
                "app/assets/data/data_Max.csv",
                write=True,
            ).resolve()
        )
        self.symbols = symbols
        self.threshold = threshold
        self.start_date = "2015-01-01"

    @staticmethod
    def flatten_columns(
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        """Flatten MultiIndex columns into single-level names.

        Args:
            df: DataFrame with MultiIndex columns (price, ticker).

        Returns:
            DataFrame with columns named like 'AAPL_Close', 'MSFT_Volume'.
        """
        df.columns = [f"{ticker}_{price}" for price, ticker in df.columns]
        logger.info("Columns Flattened")
        return df

    def verify_all_symbols(self, df: pd.DataFrame) -> bool:
        """Check that all requested symbols are present in the downloaded data.

        Args:
            df: DataFrame with MultiIndex columns (level 1 = ticker).

        Returns:
            True if all symbols are present, False otherwise (logs critical error).
        """
        downloaded = set(df.columns.get_level_values(1))
        requested = set(self.symbols)
        missing = requested - downloaded
        if missing:
            logger.critical(f"Critical Error: Missing symbols: {missing}")
            return False
        return True

    def run(self) -> bool:
        """Execute the full ETL pipeline.

        Returns:
            True if pipeline completed successfully, False otherwise.
            On critical errors, shows a message box and exits the application.
        """
        try:
            df_old = None
            start_fetch = self.start_date
            today = pd.Timestamp.now().normalize()
            if Path(self.filename).exists():
                logger.info("File exists. Loading existing data..")
                df_old = pd.read_csv(
                    self.filename,
                    index_col=0,
                    parse_dates=True,
                )
                if not df_old.empty:
                    last_date = pd.to_datetime(df_old.index[-1]).normalize()
                    if last_date >= today:
                        logger.warning(
                            "Data is already up-to-date. No new data to fetch."
                        )
                        return True
                    start_fetch = (last_date + pd.Timedelta(days=1)).strftime(
                        "%Y-%m-%d"
                    )
                    if pd.Timestamp(start_fetch) > today:
                        logger.warning(
                            "Next fetch date is in the future\
                            . Data is up-to-date."
                        )
                        return True
                else:
                    df_old = None  # File Empty
            logger.info(f"Fetching data from: {start_fetch}")
            df_new = yf.download(
                self.symbols,
                start=start_fetch,
                progress=False,
            )
            if df_new.empty:
                logger.warning("Downloaded data is empty. Terminating pipeline.")
                return False
            if not self.verify_all_symbols(df_new):
                logger.warning("Symbol verification failed. Terminating pipeline.")
                return False
            df_new = self.flatten_columns(df_new)
            if df_old is not None:
                df_combined = pd.concat([df_old, df_new])
                df_combined = df_combined[~df_combined.index.duplicated(keep="last")]
            else:
                df_combined = df_new
            df_combined = df_combined.astype(float)
            df_combined = df_combined.replace(0, np.nan)
            missing_ratio = df_combined.isna().mean() * 100
            cols_to_drop = missing_ratio[missing_ratio > self.threshold].index.tolist()
            df_filtered = df_combined.drop(columns=cols_to_drop)
            df_final = df_filtered.ffill().dropna()
            if df_final.empty:
                logger.error("Dataframe became empty after applying cleaning logic.")
                return False
            df_final.to_csv(self.filename, index=True)
            logger.info(f"CSV saved to: {self.filename}")
            logger.info("Pipeline completed successfully and file updated.")
            return True
        except Exception as e:
            root = tk._default_root
            if root:
                root.withdraw()
            from tkinter import messagebox

            messagebox.showerror(
                title="Error",
                message=str(e),
            )
            logger.critical(
                "Pipeline failed with exception: {e}",
                exc_info=True,
            )
            if root:
                root.destroy()
            sys.exit(1)
