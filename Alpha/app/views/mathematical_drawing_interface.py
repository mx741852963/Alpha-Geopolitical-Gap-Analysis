"""Frame for advanced mathematical plots (RSI, drawdown, volatility, cum_returns)."""

import logging
from tkinter import filedialog

import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg,
)

logger = logging.getLogger(__name__)


class SecondInteractiveScreen(ctk.CTkFrame):
    """User interface for mathematical/technical indicator plots."""

    def __init__(
        self,
        parent,
        controller,
        on_draw_callback,
        plot_fig,
        all_columns,
    ):
        """Initialize the mathematical drawing interface.

        Args:
            parent: Parent Tkinter widget.
            controller: App controller (for status/error messages).
            on_draw_callback: Callback to generate the plot with user data.
            plot_fig: Current Matplotlib figure (can be None).
            all_columns: List of available symbol names.
        """
        super().__init__(parent)
        self.controller = controller
        self.plot_fig = plot_fig
        self.all_columns = all_columns
        self.on_draw_callback = on_draw_callback
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=4)
        self.grid_rowconfigure(0, weight=1)
        self.myFont = ctk.CTkFont(
            family="Helvetica",
            size=18,
            weight="bold",
            slant="italic",
            underline=False,
            overstrike=False,
        )
        self.plot_constraints = {
            "plot rsi": 1,
            "plot maximum drawdown": 1,
            "plot rolling volatility": 1,
            "plot cumulative returns": len(all_columns),
        }
        self.current_max_symbols = self.plot_constraints["plot rsi"]
        self.LeftSide = ctk.CTkFrame(self, corner_radius=0)
        self.LeftSide.grid(row=0, column=0, sticky="nsew")
        self.RightSide = ctk.CTkFrame(self, corner_radius=0)
        self.RightSide.grid(row=0, column=1, sticky="nsew")
        plot_names = list(self.plot_constraints.keys())
        self.option_menu = ctk.CTkOptionMenu(
            self.LeftSide,
            values=plot_names,
            dynamic_resizing=True,
            font=self.myFont,
            command=self.on_plot_change,
            corner_radius=0,
        )
        self.option_menu.pack(pady=5, anchor="nw", fill="both")
        self.my_label = ctk.CTkLabel(
            self.LeftSide,
            text=f"Max Allowed: {self.current_max_symbols}",
            font=self.myFont,
        )
        self.my_label.pack()
        self.Scroll = ctk.CTkScrollableFrame(
            self.LeftSide,
        )
        self.Scroll.pack(
            pady=5,
            anchor="nw",
            fill="both",
            expand=True,
        )
        self.checkboxes = {}

        for symbol in all_columns:
            self.var = ctk.IntVar()
            self.cb = ctk.CTkCheckBox(
                self.Scroll,
                text=symbol,
                variable=self.var,
                font=self.myFont,
                corner_radius=0,
                command=lambda s=symbol: self.validate_selection(s),
            )
            self.cb.pack(pady=5, anchor="w")
            self.checkboxes[symbol] = {
                "widget": self.cb,
                "var": self.var,
            }

        self.draw_botton = ctk.CTkButton(
            self.LeftSide,
            text="draw",
            font=self.myFont,
            command=self.user_input_analysis,
            corner_radius=0,
        )
        self.draw_botton.pack(pady=5, anchor="nw", fill="both")
        self.save_fig = ctk.CTkButton(
            self.LeftSide,
            text="Save_Fig",
            font=self.myFont,
            corner_radius=0,
            command=self.save_figure,
        )
        self.save_fig.pack(pady=5, anchor="nw", fill="both")

    def save_figure(self):
        """Save the current figure to a file."""
        if self.plot_fig is None:
            self.controller.show_error(
                "No Figure",
                "There is no plot to save.",
            )
            return
        selected_vars = [
            s for s, info in self.checkboxes.items() if info["var"].get() == 1
        ]
        file_path = filedialog.asksaveasfilename(
            initialfile=f"Alpha_{self.option_menu.get()} {selected_vars}.png",
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg"),
                ("All files", "*.*"),
            ],
        )
        if file_path:
            self.plot_fig.savefig(file_path)
            self.controller.set_status(f"Figure saved to {file_path}")
        else:
            self.controller.set_status("Save cancelled.")

    def on_plot_change(self, selected_plot):
        """Update max symbols and reset selection if needed."""
        self.current_max_symbols = self.plot_constraints[selected_plot]
        self.my_label.configure(text=f"Max Allowed: {self.current_max_symbols}")
        # Calculate the number of currently selected stock
        selected_vars = [
            s for s, info in self.checkboxes.items() if info["var"].get() == 1
        ]
        # Zero selections only if they exceed the new drawing limit
        if len(selected_vars) > self.current_max_symbols:
            for info in self.checkboxes.values():
                info["var"].set(0)
        self.controller.show_error(
            "Hint",
            f"Selections cleared due to {selected_plot} limits.",
        )
        self.controller.set_status(f"{selected_plot}")

        for (
            symbol,
            info,
        ) in self.checkboxes.items():
            info["widget"].pack(pady=5, anchor="w")
            info["widget"].configure(state="normal")

    def validate_selection(self, clicked_symbol):
        """Enforce max symbol limit."""
        selected_count = sum(item["var"].get() for item in self.checkboxes.values())

        if selected_count > self.current_max_symbols:
            self.checkboxes[clicked_symbol]["var"].set(0)
            self.controller.show_error(
                "Error",
                f"Maximum {self.current_max_symbols} symbols allowed for this plot.",
            )
            self.controller.set_status(
                f"Maximum {self.current_max_symbols} symbols allowed for this plot.",
                True,
            )

    def user_input_analysis(self):
        """Trigger the draw callback with selected plot type and symbols."""
        selected_symbols = [
            symbol for symbol, info in self.checkboxes.items() if info["var"].get() == 1
        ]
        selected_data = {
            "plot_type": self.option_menu.get(),
            "symbols": selected_symbols,
        }
        try:
            if not selected_data["symbols"]:
                self.controller.show_error(
                    "Error",
                    "The chart does not have an 'stock' selected by you..",
                )
                return False
            if (
                sum(item["var"].get() for item in self.checkboxes.values())
                == self.plot_constraints[self.option_menu.get()]
            ):
                self.on_draw_callback(selected_data)
            if (self.option_menu.get() == "plot cumulative returns") and selected_data[
                "symbols"
            ]:
                self.on_draw_callback(selected_data)
        except Exception:
            logger.exception("Error in user input analysis")

    def update_ui(self):
        """Display the current figure in the right panel."""
        for widget in self.RightSide.winfo_children():
            if isinstance(widget, FigureCanvasTkAgg):
                widget.get_tk_widget().destroy()
                plt.close(widget.figure)
            else:
                widget.destroy()
        if self.on_draw_callback and self.plot_fig:
            canvas = FigureCanvasTkAgg(
                self.plot_fig,
                master=self.RightSide,
            )
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", pady=10, padx=10)
