"""Statistical Analysis Visualizer.

Provides static methods for generating financial market charts including
time-series, heatmaps, and scatter plots for market analysis.
"""

import matplotlib.dates as mdates
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.figure import Figure

from ..models.models import Conflict


class Visualizer:
    """Generates Matplotlib/Seaborn figures for financial analysis.

    Supported types: Time-Series, Heatmaps, Scatter, and Box plots....
    """

    @staticmethod
    def plot_time_series(
        asset_series: pd.Series,
        conflict: Conflict,
        column_name: str,
    ) -> Figure:
        """Plots a time series chart highlighting the impact of a conflict.

        Args:
            asset_series: The financial data series to be plotted.
            conflict: A Conflict object containing the event's start date and name.
            column_name: The label for the asset being visualized.

        Returns:
            A Matplotlib Figure object containing the rendered time-series chart.
        """
        fig = Figure(figsize=(10, 6))
        ax1 = fig.add_subplot(111)
        median_before = asset_series[: conflict.start_date].median()
        median_after = asset_series[conflict.start_date :].median()
        change = ((median_after - median_before) / median_before) * 100
        ax1.text(
            x=mdates.date2num(conflict.parsed_date),
            y=asset_series.max(),
            s=f"The median price shifted by {change:.2f}%\
             after the conflict began.",
            ha="center",
            bbox={
                "facecolor": "white",
                "edgecolor": "black",
                "pad": 0.9,
            },
        )
        ax1.plot(
            asset_series,
            color="white",
            linestyle="--",
            label=column_name,
        )
        ax1.axhline(
            median_before,
            color="black",
            linestyle="--",
            label="Median_Before_War",
        )
        ax1.axhline(
            median_after,
            color="gray",
            linestyle="solid",
            label="Median_After_War",
        )
        ax1.fill_between(
            asset_series.index,
            asset_series,
            where=(asset_series.index <= conflict.start_date),
            interpolate=True,
            color="green",
            alpha=0.4,
        )
        ax1.fill_between(
            asset_series.index,
            asset_series,
            where=(asset_series.index > conflict.start_date),
            interpolate=True,
            color="red",
            alpha=0.6,
            label=conflict.name,
        )

        ax1.axvline(
            mdates.date2num(conflict.parsed_date),
            color="blue",
            linestyle="--",
            label="War",
        )
        ax1.legend()
        ax1.set_title(f"{column_name:s} by Time")
        ax1.set_xlabel("Time")
        ax1.set_ylabel(f"{column_name:s}")
        fig.tight_layout(pad=1.0)
        fig.autofmt_xdate()

        return fig

    @staticmethod
    def plot_correlation(*asset_series: pd.Series) -> Figure:
        """Plots a correlation matrix chart Highlights the relationship between stocks.

        Args:
            asset_series: The financial data series to be plotted.

        Returns:
            A Matplotlib Figure object containing the rendered heatmap chart.
        """
        dataframe = pd.concat(asset_series, axis=1)
        returns = dataframe.pct_change().dropna()
        corr_matrix = returns.corr()
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))

        fig = Figure(figsize=(10, 6))
        ax = fig.add_subplot(111)
        sns.heatmap(
            corr_matrix,
            mask=mask,
            vmin=-1,
            vmax=1,
            center=0,
            annot=True,
            cmap="coolwarm",
            fmt=".2f",
            linewidths=0.5,
            ax=ax,
        )

        ax.set_title("Correlation Matrix")

        ax.tick_params(axis="x", labelrotation=45)
        ax.tick_params(axis="y", labelrotation=0)

        fig.tight_layout(pad=1.0)

        return fig

    @staticmethod
    def plot_scatter(
        asset_series_one: pd.Series,
        asset_series_two: pd.Series,
        column_name_one: str,
        column_name_two: str,
    ) -> Figure:
        """Plots a scatter chart Highlights the relationship between two stocks.

        Args:
            asset_series_one: The first financial data series to be plotted.
            asset_series_two: The second  financial data series to be plotted.
            column_name_one: Name of  financial data series.
            column_name_two: Name of  financial data series.

        Returns:
            A Matplotlib Figure object containing the rendered reg-plot chart.

        """
        df_returns = (
            pd.concat(
                [
                    asset_series_one,
                    asset_series_two,
                ],
                axis=1,
            )
            .pct_change()
            .dropna()
        )
        df_returns.columns = [
            column_name_one,
            column_name_two,
        ]
        correlation = df_returns[column_name_one].corr(df_returns[column_name_two])

        fig = Figure(figsize=(10, 6))
        ax = fig.add_subplot(111)
        sns.regplot(
            x=column_name_one,
            y=column_name_two,
            data=df_returns,
            scatter_kws={
                "alpha": 0.5,
                "s": 30,
                "color": "blue",
            },
            line_kws={"color": "red", "lw": 2},
            ax=ax,
        )

        ax.set_title(
            f"Scatter Plot: {column_name_one} vs {column_name_two} \
            Returns\n(Correlation: {correlation:.4f})"
        )
        ax.set_xlabel(f"{column_name_one} Daily Returns")
        ax.set_ylabel(f"{column_name_two} Daily Returns")

        ax.grid(True, linestyle="--", alpha=0.6)
        fig.tight_layout(pad=1.0)

        return fig

    @staticmethod
    def plot_volume_price(
        asset_series_close: pd.Series,
        asset_series_volume: pd.Series,
        column_name_one: str,
    ) -> Figure:
        """Plots a volume_price chart Highlights.

        the relationship between stocks volume and price.

        Args:
            asset_series_close: The price of  financial data series to be plotted.
            asset_series_volume: The volume of  financial data series to be plotted.
            column_name_one: Name Of stock.

        Returns:
            A Matplotlib Figure object containing the rendered plot chart.
        """
        fig = Figure(figsize=(10, 6))
        ax1 = fig.add_subplot(111)

        color_price = "#1f77b4"
        diff = asset_series_close.diff().fillna(0)
        colors = np.where(diff >= 0, "green", "red")
        ax1.set_xlabel("Date", fontsize=12)
        ax1.set_ylabel(
            "Price ($)",
            color=color_price,
            fontsize=12,
        )
        ax1.plot(
            asset_series_close.index,
            asset_series_close,
            color=color_price,
            linewidth=2,
            label=f"{column_name_one} Price",
            zorder=2,
        )
        ax1.tick_params(axis="y", labelcolor=color_price)
        ax1.grid(True, alpha=0.2, linestyle="--")

        ax2 = ax1.twinx()
        ax2.set_ylabel("Volume", color="gray", fontsize=12)

        ax2.bar(
            asset_series_volume.index,
            asset_series_volume,
            color=colors,
            alpha=0.3,
            label="Volume",
            zorder=1,
        )

        ax2.set_ylim(0, asset_series_volume.max() * 4)
        ax2.tick_params(axis="y", labelcolor="gray")

        ax1.set_title(
            f"{column_name_one} Price Trend vs Trading Volume",
            fontsize=15,
            pad=20,
        )
        fig.autofmt_xdate()

        fig.tight_layout(pad=1.0)

        return fig

    @staticmethod
    def plot_box_comparison(*asset_series: pd.Series, normalize=True) -> Figure:
        """Plots a boxplot chart Highlights the Box Plot Chart .

        Args:
            *asset_series:  financial data series to be plotted.
            normalize: True = > make all stock same size
        Returns:
            A Matplotlib Figure object containing the rendered  boxplot chart.
        """
        df = pd.concat(asset_series, axis=1)

        data_to_plot = df
        if normalize:
            data_to_plot = (data_to_plot - data_to_plot.min()) / (
                data_to_plot.max() - data_to_plot.min()
            )
            title = "Normalized Price Distribution (Comparison Mode)"
        else:
            title = "Raw Price Distribution (Original Scale)"

        fig = Figure(figsize=(10, 6))
        ax = fig.add_subplot(111)
        sns.boxplot(
            data=data_to_plot,
            ax=ax,
            palette="Set3",
            notch=True,
            linewidth=1.5,
        )

        ax.tick_params(axis="x", labelrotation=45)
        ax.set_title(title, fontsize=15, pad=20)
        ax.set_ylabel("Relative Value" if normalize else "Price ($)")
        ax.grid(axis="y", linestyle="--", alpha=0.4)

        fig.tight_layout(pad=1.0)

        return fig

    @staticmethod
    def plot_histogram(asset_series: pd.Series, column_name: str) -> Figure:
        """Plots a bar-style data visualization that represents .

         the frequency distribution of continuous numerical data.

        Args:
            asset_series: financial data series to be plotted.
            column_name: name of the column to be plotted.

        Returns:
            A Matplotlib Figure object containing the rendered hist plot chart.

        """
        daily_returns = asset_series.pct_change().dropna()

        fig = Figure(figsize=(10, 6))
        ax = fig.add_subplot(111)
        sns.histplot(
            daily_returns,
            bins=50,
            kde=True,
            color="green",
            edgecolor="black",
            alpha=0.6,
            ax=ax,
        )

        mean_val = daily_returns.mean()
        median_val = daily_returns.median()
        ax.axvline(
            mean_val,
            color="red",
            linestyle="--",
            label=f"Mean: {mean_val:.4f}",
        )
        ax.axvline(
            median_val,
            color="blue",
            linestyle="-",
            label=f"Median: {median_val:.4f}",
        )
        ax.set_title(
            f"Return Distribution: {column_name}",
            fontsize=15,
        )
        ax.set_xlabel("Daily Return")
        ax.set_ylabel("Frequency")
        ax.legend()
        ax.grid(axis="y", alpha=0.2)
        fig.tight_layout(pad=1.0)

        return fig
