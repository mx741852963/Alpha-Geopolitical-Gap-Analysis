"""Application controller coordinating data, views, and user interactions."""

import logging
import sys
import threading

import customtkinter as ctk
import matplotlib.pyplot as plt

from ..models.models import Conflict
from ..services.data_handler import DataLoader
from ..utils.advanced_visualizer import (
    AdvancedVisualizer,
)
from ..utils.config import symbols_list
from ..utils.math_engine import MathEngine
from ..utils.visuals import Visualizer
from ..views.basescreen import BaseScreen
from ..views.descriptive_drawing_interface import (
    InteractiveScreen,
)
from ..views.instructional_drawing_interface import (
    HomeScreen,
)
from ..views.loadingscreen import LoadingScreen
from ..views.mathematical_drawing_interface import (
    SecondInteractiveScreen,
)
from ..views.use_policy_interface import (
    UserProfile,
)

logger = logging.getLogger(__name__)


class AppController:
    """Central controller managing data loading, view switching, and plot generation."""

    def __init__(self):
        """Initialize controller with empty data cache and plot references."""
        self.data_ = DataLoader()
        self.shared_data = {}
        self.plot_fig = None
        self.final_figure = None
        self.loading_app = None
        self.root = None
        self.conflict = None

    def start(self):
        """Launch the loading screen and start data loading in a background thread."""
        self.loading_app = LoadingScreen()
        self.loading_app.protocol("WM_DELETE_WINDOW", self.on_exit)
        # I used this protocol to ensure the file fully close
        # self.loading_app.after(0, self.launch_data_thread)
        # This thread to avoid crash
        threading.Thread(
            target=self.heavy_loading_task,
            daemon=True,
        ).start()
        self.loading_app.mainloop()  # lunch loading screen (First interface)

    def terminate_loading(self):
        """Close the loading screen if it exists."""
        self.loading_app.quit()
        self.loading_app.destroy()

    def heavy_loading_task(self):
        """Load required asset data in the background, then switch to main UI."""
        logger.info("Start loading data")
        try:
            data = self.data_
            self.shared_data["wheat"] = data.get_asset_data("ZW=F_Close")
            self.shared_data["amd"] = data.get_asset_data("AMD_Close")
            self.shared_data["wheat_v"] = data.get_asset_data("ZW=F_Volume")
            self.shared_data["BZ=F_Close"] = data.get_asset_data("BZ=F_Close")
            self.shared_data["CC=F_Close"] = data.get_asset_data("CC=F_Close")
            self.shared_data["GC=F_Close"] = data.get_asset_data("GC=F_Close")
            self.shared_data["GOOGL_Close"] = data.get_asset_data("GOOGL_Close")
        except FileNotFoundError:
            print("File Not Found")
        self.loading_app.after(0, self.show_base)

    def show_base(self):
        """Create preloaded tutorial plots and launch the main window."""
        raw = self.shared_data
        ukraine_war = Conflict(
            name="Russian-Ukrainian War",
            start_date="2022-02-24",
        )
        processed_plots = {
            "plot_1": Visualizer.plot_volume_price(
                raw["wheat"],
                raw["wheat_v"],
                "Wheat",
            ),
            "plot_2": Visualizer.plot_time_series(
                raw["wheat"],
                ukraine_war,
                "ZW=F_Close",
            ),
            "plot_3": Visualizer.plot_histogram(raw["wheat"], "Wheat_Close"),
            "plot_4": Visualizer.plot_scatter(
                raw["amd"],
                raw["wheat"],
                "AMD_Close",
                "Wheat_Close",
            ),
            "plot_5": Visualizer.plot_box_comparison(raw["amd"], raw["wheat"]),
            "plot_6": Visualizer.plot_correlation(
                raw["BZ=F_Close"],
                raw["CC=F_Close"],
                raw["GC=F_Close"],
            ),
        }
        if self.loading_app:
            self.loading_app.withdraw()
            self.loading_app.quit()
            self.loading_app = None
        self.root = BaseScreen(self)
        self.root.protocol("WM_DELETE_WINDOW", self.on_exit)
        self.root.show_frame(
            HomeScreen,
            preloaded_plots=processed_plots,
        )
        self.root.after(
            100,
            lambda: UserProfile(self.root, self),
        )
        self.root.mainloop()

    def show_home(self):
        """Switch to the instructional (tutorial) interface."""
        self.root.show_frame(HomeScreen)

    def show_user_interface(self):
        """Switch to the descriptive drawing interface."""
        verified_col = []
        all_cols = self.data_.data.columns.tolist()
        for cole in all_cols:
            if cole.split("_", 1)[0] in symbols_list:
                if cole.split("_", 1)[0] not in verified_col:
                    verified_col.append(cole.split("_", 1)[0])

        self.root.show_frame(
            InteractiveScreen,
            self.on_draw_callback,
            self.plot_fig,
            verified_col,
            all_cols,
        )

    def show_user_interface_two(self):
        """Switch to the mathematical (advanced) drawing interface."""
        verified_col = []
        all_cols = self.data_.data.columns.tolist()
        for cole in all_cols:
            if cole.split("_", 1)[0] in symbols_list:
                if cole.split("_", 1)[0] not in verified_col:
                    verified_col.append(cole.split("_", 1)[0])
        self.root.show_frame(
            SecondInteractiveScreen,
            self.on_draw_callback_two,
            self.plot_fig,
            all_columns=verified_col,
        )

    def on_draw_callback_two(self, symbols_list):
        """Generate mathematical plots (RSI, drawdown, volatility, cumulative returns).

        Args:
            symbols_list: Dict with keys 'plot_type' and 'symbols' (list of tickers).
        """
        match symbols_list["plot_type"]:
            case "plot rsi":
                self.final_figure = AdvancedVisualizer.plot_rsi(
                    MathEngine.r_s_i(
                        self.data_.get_asset_data(symbols_list["symbols"][0])
                    ),
                    f"{symbols_list['symbols'][0]}",
                )
            case "plot maximum drawdown":
                self.final_figure = AdvancedVisualizer.plot_maximum_drawdown(
                    MathEngine.maximum_drawdown(
                        self.data_.get_asset_data(symbols_list["symbols"][0])
                    ),
                    f"{symbols_list['symbols'][0]}",
                )
            case "plot rolling volatility":
                self.final_figure = AdvancedVisualizer.plot_rolling_volatility(
                    MathEngine.rolling_volatility(
                        self.data_.get_asset_data(symbols_list["symbols"][0])
                    ),
                    f"{symbols_list['symbols'][0]}",
                )
            case "plot cumulative returns":
                comparison_data = {}
                selected_tickers = symbols_list["symbols"]
                for t in selected_tickers:
                    raw_data = self.data_.get_asset_data(t)
                    comparison_data[t] = MathEngine.cumulative_returns(raw_data)
                self.final_figure = AdvancedVisualizer.plot_cumulative_returns(
                    comparison_data
                )
        if self.root and SecondInteractiveScreen in self.root.frames:
            interactive_frame = self.root.frames[SecondInteractiveScreen]
            interactive_frame.plot_fig = self.final_figure
            interactive_frame.update_ui()

    def show_error(self, title="", message="Error/Hint"):
        """Display a modal error/information dialog.

        Args:
            title: Window title.
            message: Text to show (wraps automatically).
        """
        error_window = ctk.CTkToplevel(self.root)
        error_window.title(title)
        error_window.geometry("500x150")
        error_window.resizable(False, False)
        error_window.transient(self.root)
        error_window.grab_set()
        label = ctk.CTkLabel(
            error_window,
            text=message,
            font=("Helvetica", 14),
            wraplength=450,
            justify="center",
        )
        label.pack(pady=(30, 20))

        ok_button = ctk.CTkButton(
            error_window,
            text="OK",
            width=100,
            command=error_window.destroy,
        )
        ok_button.pack()
        error_window.update_idletasks()
        x = (
            self.root.winfo_x()
            + (self.root.winfo_width() // 2)
            - (error_window.winfo_width() // 2)
        )
        y = (
            self.root.winfo_y()
            + (self.root.winfo_height() // 2)
            - (error_window.winfo_height() // 2)
        )
        error_window.geometry(f"+{x}+{y}")
        logger.error(f"User error: {title} - {message}")

    def set_custom_conflict(self, conflict_data, conflict_str):
        """Create a custom conflict event with user‑provided date and name.

        Args:
            conflict_data: Start date in 'YYYY-MM-DD' format.
            conflict_str: Name of the conflict.

        Returns:
            Conflict: New Conflict instance.
        """
        self.conflict = Conflict(
            name=conflict_str,
            start_date=conflict_data,
        )
        return self.conflict

    def on_draw_callback(self, symbols_list):
        """Generate descriptive plots based on user selection.

        Args:
            symbols_list: Dict with keys 'plot_type' and 'symbols' (list of tickers).
        """
        match symbols_list["plot_type"]:
            case "Time Series (Line)":
                if self.conflict is not None:
                    chosen_conflict = self.conflict
                else:
                    chosen_conflict = Conflict(
                        name="Russian-Ukrainian War",
                        start_date="2022-02-24",
                    )

                self.plot_fig = Visualizer.plot_time_series(
                    self.data_.get_asset_data(symbols_list["symbols"][0]),
                    chosen_conflict,
                    f"{symbols_list['symbols'][0]}",
                )

            case "Volume-Price":
                self.plot_fig = Visualizer.plot_volume_price(
                    self.data_.get_asset_data(symbols_list["symbols"][0]),
                    self.data_.get_asset_data(symbols_list["symbols"][0] + "_Volume"),
                    symbols_list["symbols"][0],
                )
            case "Histogram":
                self.plot_fig = Visualizer.plot_histogram(
                    self.data_.get_asset_data(symbols_list["symbols"][0]),
                    symbols_list["symbols"][0],
                )
            case "Scatter Plot":
                self.plot_fig = Visualizer.plot_scatter(
                    self.data_.get_asset_data(symbols_list["symbols"][0]),
                    self.data_.get_asset_data(symbols_list["symbols"][1]),
                    symbols_list["symbols"][0],
                    symbols_list["symbols"][1],
                )
            case "Box Plot Comparison":
                assets_to_plot = [
                    self.data_.get_asset_data(s) for s in symbols_list["symbols"]
                ]
                self.plot_fig = Visualizer.plot_box_comparison(*assets_to_plot)
            case "Correlation Heatmap":
                assets_to_plot = [
                    self.data_.get_asset_data(s) for s in symbols_list["symbols"]
                ]
                self.plot_fig = Visualizer.plot_correlation(*assets_to_plot)
        if self.root and InteractiveScreen in self.root.frames:
            interactive_frame = self.root.frames[InteractiveScreen]
            interactive_frame.plot_fig = self.plot_fig
            interactive_frame.update_ui()

    def set_status(self, text, is_error=False):
        """Update the status bar message in the main window.

        Args:
            text: Message to display.
            is_error: If True, color the text red.
        """
        if self.root:
            self.root.set_status(text, is_error)

    def on_exit(self):
        """Clean up resources, close plots, and exit the application."""
        if self.root:
            plt.close("all")
            self.root.quit()
            self.root.destroy()
            logger.info("Exit")
        sys.exit(0)
