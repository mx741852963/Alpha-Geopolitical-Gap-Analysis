"""Handles accounting operations before the financial mathematical drawing."""

import pandas as pd


class MathEngine:
    """Financial mathematics utilities for return, risk, and momentum calculations.

    All methods are static and operate on pandas Series of asset prices.
    """

    @staticmethod
    def cumulative_returns(
        asset_series: pd.Series,
    ) -> pd.Series:
        """Compute cumulative percentage returns from a price series.

        Args:
            asset_series: Daily closing prices (or any regularly spaced prices).

        Returns:
            Cumulative return as a percentage, starting from 0% on the first day.
            For example, a value of 15.0 means +15% cumulative return.
        """
        daily_returns = asset_series.pct_change().fillna(0)
        cum_returns = (1 + daily_returns).cumprod() - 1
        return cum_returns * 100

    @staticmethod
    def rolling_volatility(asset_series: pd.Series, window: int = 21) -> pd.Series:
        """Compute rolling annualized volatility (as percentage).

        Args:
            asset_series: Daily price series.
            window: Rolling window size in days. Default 21 (≈1 trading month).

        Returns:
            Rolling standard deviation of daily returns, multiplied by 100.
        """
        daily_returns = asset_series.pct_change().fillna(0)
        rolling_vol = daily_returns.rolling(window=window).std()
        return rolling_vol * 100

    @staticmethod
    def maximum_drawdown(
        asset_series: pd.Series,
    ) -> pd.Series:
        """Compute the running maximum drawdown as a percentage.

        Args:
            asset_series: Daily price series.

        Returns:
            Percentage decline from the previous peak at each point.
            A value of -20 means the asset has fallen 20% below its historic peak.
        """
        rolling_max = asset_series.cummax()
        drawdown = (asset_series - rolling_max) / rolling_max
        return drawdown * 100

    @staticmethod
    def r_s_i(asset_series: pd.Series, window: int = 14) -> pd.Series:
        """Compute the Relative Strength Index (RSI) momentum indicator.

        Args:
            asset_series: Daily price series.
            window: Number of periods for averaging gains/losses. Default 14.

        Returns:
            RSI values between 0 and 100. Values above 70 indicate overbought,
            below 30 indicate oversold.
        """
        delta = asset_series.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        rsi = rsi.fillna(100)
        return rsi
