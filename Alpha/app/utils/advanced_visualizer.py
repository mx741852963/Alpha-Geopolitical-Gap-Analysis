"""Mathematical Statistical Analysis Visualizer.

Provides consistent ways to create technical charts (cumulative returns,
rolling volatility, maximum drawdown, RSI) based on financial statistics.
"""

import pandas as pd
from matplotlib.figure import Figure


class AdvancedVisualizer:
    """Generates Matplotlib figures for financial analysis.

    All methods are static and return ready-to-use Matplotlib Figure objects.
    Supported chart types: cumulative returns, rolling volatility,
    maximum drawdown, and Relative Strength Index (RSI).
    """

    @staticmethod
    def plot_cumulative_returns(
        series_dict: dict,
    ) -> Figure:
        """Plot multiple cumulative return series on a single line chart.

        Args:
            series_dict: Mapping from label (str) to pandas Series of cumulative
                         returns (as percentages). The Series index should be datetime.

        Returns:
            Matplotlib Figure object with the rendered chart. The figure includes
            a horizontal baseline at 0%, a legend, and a grid.
        """
        fig = Figure(figsize=(10, 6))
        ax = fig.add_subplot(111)

        for name, series in series_dict.items():
            ax.plot(
                series.index,
                series.values,
                label=name,
                linewidth=2,
            )

        ax.axhline(
            0,
            color="black",
            linestyle="--",
            linewidth=1.5,
            label="Baseline (0%)",
        )

        ax.set_title(
            "Cumulative Returns Comparison (%)",
            fontsize=14,
            weight="bold",
        )
        ax.set_ylabel("Cumulative Return (%)")
        ax.legend(loc="upper left")
        ax.grid(True, linestyle="--", alpha=0.5)

        fig.autofmt_xdate()
        fig.tight_layout(pad=1.0)
        return fig

    @staticmethod
    def plot_rolling_volatility(asset_series: pd.Series, column_name: str) -> Figure:
        """Plot rolling volatility (annualized standard deviation) over time.

        The chart displays volatility as a percentage, with a filled area
        under the line for visual emphasis.

        Args:
            asset_series: Daily price series (or any regularly spaced prices).
            column_name: Name of the asset (used in the chart title).

        Returns:
            Matplotlib Figure object with a purple line plot and filled area.
        """
        fig = Figure(figsize=(10, 6))
        ax = fig.add_subplot(111)

        ax.plot(
            asset_series.index,
            asset_series.values,
            color="purple",
            linewidth=2,
            label="Volatility",
        )

        ax.fill_between(
            asset_series.index,
            asset_series.values,
            color="purple",
            alpha=0.2,
        )

        ax.set_title(
            f"Rolling Volatility (Risk Indicator) - {column_name}",
            fontsize=14,
            weight="bold",
        )
        ax.set_ylabel("Standard Deviation (%)")
        ax.legend(loc="upper right")
        ax.grid(True, linestyle="--", alpha=0.5)

        fig.autofmt_xdate()
        fig.tight_layout(pad=1.0)
        return fig

    @staticmethod
    def plot_maximum_drawdown(asset_series: pd.Series, column_name: str) -> Figure:
        """Plot the maximum drawdown as a percentage decline from peak.

        The chart shows negative percentage drops (drawdowns) below zero,
        with a filled area highlighting the severity of capital loss.

        Args:
            asset_series: Daily price series.
            column_name: Name of the asset (used in the chart title).

        Returns:
            Matplotlib Figure object with a red line plot and filled area.
        """
        fig = Figure(figsize=(10, 6))
        ax = fig.add_subplot(111)

        ax.plot(
            asset_series.index,
            asset_series.values,
            color="red",
            linewidth=1.5,
            label="Drawdown",
        )

        ax.fill_between(
            asset_series.index,
            asset_series.values,
            0,
            color="red",
            alpha=0.3,
        )

        ax.set_title(
            f"Maximum Drawdown (Capital Loss) - {column_name}",
            fontsize=14,
            weight="bold",
        )
        ax.set_ylabel("Drawdown (%)")
        ax.legend(loc="lower right")
        ax.grid(True, linestyle="--", alpha=0.5)

        fig.autofmt_xdate()
        fig.tight_layout(pad=1.0)
        return fig

    @staticmethod
    def plot_rsi(asset_series: pd.Series, column_name: str) -> Figure:
        """Plot the Relative Strength Index (RSI) with overbought/oversold zones.

        The chart includes horizontal reference lines at 70 (overbought)
        and 30 (oversold), with colored bands highlighting extreme regions.

        Args:
            asset_series: RSI values (expected range 0–100), typically from
                          MathEngine.r_s_i().
            column_name: Name of the asset (used in the chart title).

        Returns:
            Matplotlib Figure object with RSI line, threshold lines, and
            shaded overbought/oversold areas.
        """
        fig = Figure(figsize=(10, 6))
        ax = fig.add_subplot(111)

        ax.plot(
            asset_series.index,
            asset_series.values,
            color="#1f77b4",
            linewidth=1.5,
            label="RSI (14)",
        )

        ax.axhline(
            70,
            color="red",
            linestyle="--",
            alpha=0.7,
            label="Overbought (70)",
        )
        ax.axhline(
            30,
            color="green",
            linestyle="--",
            alpha=0.7,
            label="Oversold (30)",
        )

        ax.fill_between(
            asset_series.index,
            asset_series.values,
            70,
            where=(asset_series.to_numpy() >= 70),
            color="red",
            alpha=0.3,
        )
        ax.fill_between(
            asset_series.index,
            asset_series.values,
            30,
            where=(asset_series.to_numpy() <= 30),
            color="green",
            alpha=0.3,
        )

        ax.set_ylim(0, 100)
        ax.set_title(
            f"Relative Strength Index - {column_name}",
            fontsize=14,
            weight="bold",
        )
        ax.set_ylabel("RSI Value")
        ax.legend(loc="upper left")
        ax.grid(True, linestyle="--", alpha=0.5)

        fig.autofmt_xdate()
        fig.tight_layout(pad=1.0)
        return fig
