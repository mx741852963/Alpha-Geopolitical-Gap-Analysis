"""Instructional slideshow of pre‑defined plots with explanatory text."""

import logging
import tkinter as tk

import customtkinter as ctk
from matplotlib import pyplot as plt
from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg,
)

from ..utils.config import (
    APP_STATIC_INFO,
    PLOTS_DATA,
)

logger = logging.getLogger(__name__)


class HomeScreen(ctk.CTkFrame):
    """Instructional slideshow of pre‑defined plots with explanatory text."""

    def __init__(
        self,
        parent,
        controller,
        preloaded_plots=None,
    ):
        """Initialize the instructional interface.

        Args:
            parent: Parent Tkinter widget.
            controller: App controller.
            preloaded_plots: Dict mapping plot IDs to Matplotlib figures.
        """
        super().__init__(parent)
        self.plots = preloaded_plots
        self.controller = controller
        self.data = []
        for item in PLOTS_DATA:
            plot_key = item["id"]
            if plot_key in self.plots:
                self.data.append(
                    {
                        "title": item["title"],
                        "plot_func": self.plots[plot_key],
                    }
                )
        # custom Font
        self.myFont = ctk.CTkFont(
            family="Helvetica",
            size=16,
            weight="bold",
            slant="italic",
            underline=False,
            overstrike=False,
        )
        self.idx = 0
        # The interface is divided into zones according to the grid system
        self.grid_columnconfigure(0, weight=3)  # 30% for text
        self.grid_columnconfigure(1, weight=7)  # 70 % for fig
        self.grid_rowconfigure((0, 1), weight=1)
        self.grid_rowconfigure(2, weight=0)
        clean_text = APP_STATIC_INFO.strip()
        self.static_frame = ctk.CTkFrame(
            self,
            corner_radius=0,
        )
        self.static_frame.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=0,
            pady=5,
        )
        self.main_label = ctk.CTkTextbox(
            self.static_frame,
            font=self.myFont,
            corner_radius=0,
            fg_color="transparent",
            wrap=tk.WORD,
        )
        self.main_label.pack(
            expand=True,
            fill="both",
            padx=0,
            pady=0,
        )
        self.main_label.tag_config("center_text", justify="center")
        self.main_label.insert("0.0", clean_text, "center_text")
        self.main_label.configure(state="disabled")  # to prevent user text enter
        self.plot_frame = ctk.CTkFrame(self)
        self.plot_frame.grid(
            row=0,
            column=1,
            rowspan=2,
            sticky="nsew",
        )
        self.text_frame = ctk.CTkFrame(
            self,
            corner_radius=0,
        )
        self.text_frame.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=0,
            pady=0,
        )

        self.txt_label = ctk.CTkTextbox(
            self.text_frame,
            font=self.myFont,
            corner_radius=0,
            fg_color="transparent",
            wrap=tk.WORD,
        )
        self.txt_label.pack(
            expand=True,
            fill="both",
            pady=5,
            padx=5,
        )

        self.button_frame = ctk.CTkFrame(self, height=20)
        self.button_frame.grid(row=2, column=1, sticky="nsew")
        self.btn_next = ctk.CTkButton(
            self.button_frame,
            text="Next",
            command=self.move_next,
            corner_radius=0,
        )
        self.btn_next.pack(side="right", padx=5)

        self.btn_skip = ctk.CTkButton(
            self.button_frame,
            text="Skip",
            command=self.terminate_homescreen,
            corner_radius=0,
        )
        self.btn_skip.pack(side="right", padx=5)

        self.update_ui()

    def move_next(self):
        """Advance to the next plot in the slideshow (cyclic)."""
        self.idx = (self.idx + 1) % len(self.data)  # It is a loop between the drawings
        self.update_ui()

    def update_ui(self):
        """Update the displayed plot and its description text."""
        current_item = self.data[self.idx]
        clean_text = current_item["title"].strip()
        # Here we clear the text, unlock the entry,
        # enter the text, close the entry key
        self.txt_label.tag_config("center_text", justify="center")
        self.txt_label.configure(state="normal")
        self.txt_label.delete("0.0", "end")
        self.txt_label.insert("0.0", clean_text, "center_text")
        self.txt_label.configure(state="disabled")
        # Clean previous canvas
        for (
            widget
        ) in self.plot_frame.winfo_children():  # Memory Issue : To avoid memory leakage
            # widget.destroy()
            if isinstance(widget, FigureCanvasTkAgg):
                widget.get_tk_widget().destroy()
                plt.close(widget.figure)
            else:
                widget.destroy()
        current_fig = current_item["plot_func"]
        canvas = FigureCanvasTkAgg(current_fig, master=self.plot_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            pady=5,
            padx=5,
        )

    def terminate_homescreen(self):
        """Skip tutorial and switch to descriptive interface."""
        self.controller.show_user_interface()
        # self.controller.set_status("Loading plot...")
        self.controller.set_status("InteractiveScreen")
