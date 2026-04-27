"""Main application window with navigation, theming, and status bar."""

import re
from datetime import datetime

import customtkinter as ctk

from ..utils.path_helper import resource_path


class BaseScreen(ctk.CTk):
    """Root window for the Alpha application.

    Manages frame switching, theme persistence, conflict date override,
    and status messages.
    """

    ctk.deactivate_automatic_dpi_awareness()
    try:
        _path = resource_path(
            "app/assets/themes/user_profile.text",
            write=True,
        )
        with open(_path, encoding="utf-8") as f:
            ctk.set_default_color_theme(str(f.read()))
    except FileNotFoundError:
        ctk.set_default_color_theme("green")
    ctk.set_appearance_mode("system")

    def __init__(self, app_controller):
        """Set up the main window, top bar, and container frame.

        Args:
            app_controller: Application controller (handles business logic).
        """
        super().__init__()
        self.iconbitmap(resource_path("app/assets/images/logo.ico"))
        self.conflict = []
        self.theme_popup = None
        self.app_controller = app_controller
        self.title("Alpha")
        self.geometry("700x700")
        self.text = None
        self.text_log_window = None
        self.resizable(True, True)
        self.global_font = ctk.CTkFont(
            family="Helvetica",
            size=14,
            weight="bold",
            slant="italic",
            underline=False,
            overstrike=False,
        )
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=0)
        self.grid_columnconfigure(0, weight=1)

        self.top_frame = ctk.CTkFrame(self, height=20, corner_radius=0)
        self.top_frame.grid(row=0, column=0, sticky="ew")
        self.top_frame.grid_propagate(False)
        self.container = ctk.CTkFrame(self)
        self.container.grid(row=1, column=0, sticky="nsew")
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        option = [
            "Instructional drawing interface",
            "Descriptive drawing interface",
            "Mathematical drawing interface",
        ]
        self.status_frame = ctk.CTkFrame(self, height=25, corner_radius=0)
        self.status_frame.grid(row=2, column=0, sticky="ew")
        self.status_frame.grid_propagate(False)

        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="Ready",
            font=self.global_font,
            anchor="w",
        )
        self.status_label.pack(side="left", padx=10, pady=2)

        self.option_menu = ctk.CTkOptionMenu(
            self.top_frame,
            values=option,
            dynamic_resizing=True,
            corner_radius=0,
            font=self.global_font,
            command=self.switch_frame,
        )
        self.option_menu.pack(padx=5, side="left", fill="y")
        self.show_log = ctk.CTkButton(
            self.top_frame,
            corner_radius=0,
            command=self.show_log,
            text="Show Log",
            font=self.global_font,
        )
        self.show_log.pack(padx=5, side="left", fill="y")
        self.frames = {}
        self.replace_theme = ctk.CTkButton(
            self.top_frame,
            corner_radius=0,
            command=self.change_theme,
            text="Change Theme",
            font=self.global_font,
        )
        self.replace_theme.pack(padx=5, side="left", fill="y")
        theme_color = [
            "autumn",
            "carrot",
            "coffee",
            "marsh",
            "midnight",
            "patina",
            "red",
            "rose",
            "violet",
            "breeze",
            "cherry",
            "lavender",
            "metal",
            "orange",
            "pink",
            "rime",
            "sky",
            "yellow",
        ]
        self.replace_theme_color_option_menu = ctk.CTkOptionMenu(
            self.top_frame,
            corner_radius=0,
            values=theme_color,
            font=self.global_font,
            command=self.set_color_theme,
        )
        self.replace_theme_color_option_menu.pack(padx=5, side="left", fill="y")
        self.change_war_date = ctk.CTkButton(
            self.top_frame,
            text="Change war date",
            corner_radius=0,
            font=self.global_font,
            command=self._change_war_date,
        )
        self.change_war_date.pack(padx=5, side="left", fill="y")
        self.after(
            0,
            lambda: self.state("zoomed") if self.winfo_exists() else None,
        )

    def _change_war_date(self):
        """Open a modal dialog to set a custom conflict date and name."""
        self.top_level_alert = ctk.CTkToplevel(self)
        self.top_level_alert.title("New Date")
        self.top_level_alert.geometry("400x200")
        self.top_level_alert.resizable(False, False)
        self.top_level_alert.grab_set()
        self.top_level_alert.transient(self)
        self.step = 1
        self.conflict_data = []
        self.label_war = ctk.CTkLabel(
            self.top_level_alert,
            text=(
                "Here you can change the date of the\n"
                "war and submit it in the format of the date.\n"
                "'Year-Month-day' digit only"
            ),
            font=self.global_font,
            justify="center",
        )
        self.label_war.pack(
            padx=5,
            pady=20,
            side="top",
        )

        self.my_enter = ctk.CTkEntry(
            self.top_level_alert,
            placeholder_text="2022-02-24",
            font=self.global_font,
            height=40,
            width=215,
            corner_radius=0,
        )
        self.my_enter.pack(pady=10)

        self.my_enter.focus()
        self.accept_button = ctk.CTkButton(
            self.top_level_alert,
            text="Accept",
            font=self.global_font,
            corner_radius=0,
            command=self.validation,
        )
        self.accept_button.pack(padx=5, pady=10, side="bottom")
        self.my_enter.bind(
            "<Return>",
            lambda event: self.validation(),
        )
        self.top_level_alert.update_idletasks()
        w = self.top_level_alert.winfo_width()
        h = self.top_level_alert.winfo_height()
        x = self.winfo_x() + (self.winfo_width() // 2) - (w // 2)
        y = self.winfo_y() + (self.winfo_height() // 2) - (h // 2)
        self.top_level_alert.geometry(f"+{x}+{y}")

    def validation(self):
        """Validate the two-step custom conflict input (date then name)."""
        text = self.my_enter.get().strip()
        if self.step == 1:
            if not re.match(r"^\d{4}-\d{2}-\d{2}$", text):
                self.label_war.configure(text="Wrong format! Please use YYYY-MM-DD")
                self.my_enter.delete(0, "end")
                self.my_enter.focus()
                return

            try:
                from datetime import datetime

                entered_date = datetime.strptime(text, "%Y-%m-%d").date()
            except ValueError:
                self.label_war.configure(text="Invalid date! Please enter a real date.")
                self.my_enter.delete(0, "end")
                self.my_enter.focus()
                return

            min_date = datetime(2015, 1, 1).date()
            max_date = datetime.now().date()
            if entered_date < min_date:
                self.label_war.configure(text=f"Date must be after {min_date}.")
                self.my_enter.delete(0, "end")
                self.my_enter.focus()
                return
            if entered_date > max_date:
                self.label_war.configure(text="Date cannot be in the future.")
                self.my_enter.delete(0, "end")
                self.my_enter.focus()
                return
            self.conflict_data.append(text)
            self.step = 2
            self.label_war.configure(
                text="Enter the conflict name (e.g., Russia-Ukraine):"
            )
            self.my_enter.delete(0, "end")
            self.my_enter.focus()
            return
        elif self.step == 2:
            if not text:
                self.label_war.configure(text="Name cannot be empty!")
                self.my_enter.focus()
                return
            if len(text) > 25:
                self.label_war.configure(text="Name too long! Max 25 characters.")
                self.my_enter.delete(0, "end")
                self.my_enter.focus()
                return

            self.conflict_data.append(text)

            try:
                self.app_controller.set_custom_conflict(
                    self.conflict_data[0],
                    self.conflict_data[1],
                )
            except AttributeError:
                pass
            self.top_level_alert.destroy()

    def set_status(self, text, is_error=False):
        """Update the status bar text; optionally mark as error (red)."""
        if hasattr(self, "status_label"):
            self.status_label.configure(text=text)
            if is_error:
                self.status_label.configure(text_color="red")
            else:
                self.status_label.configure(text_color=("black", "white"))

    def show_log(self):
        """Open a window displaying today's log entries."""
        date_str = datetime.now().strftime("%d-%B-%Y")
        logs = []
        try:
            log_path = resource_path("logs/my_app.log", write=True)

            with open(log_path, encoding="utf-8") as f:
                logs = [line for line in f if f"({date_str}" in line]
        except FileNotFoundError:
            logs = ["Log file not found."]
        filtered_text = "".join(logs) if logs else f"No Data {date_str}"
        new_window = ctk.CTkToplevel(self)
        new_window.title("Log")
        new_window.geometry("600x600")
        new_window.grab_set()
        new_window.resizable(True, True)
        text = ctk.CTkTextbox(new_window)
        text.configure(state="normal")
        text.delete("0.0", "end")
        text.insert("0.0", filtered_text)
        text.configure(state="disabled")
        text.pack(fill="both", expand="yes")
        new_window.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() // 2) - (new_window.winfo_width() // 2)
        y = (
            self.winfo_y()
            + (self.winfo_height() // 2)
            - (new_window.winfo_height() // 2)
        )
        new_window.geometry(f"+{x}+{y}")

    @staticmethod
    def change_theme():
        """Toggle between dark and light appearance modes."""
        current_mode = ctk.get_appearance_mode()
        if current_mode == "Dark":
            ctk.set_appearance_mode("Light")
        else:
            ctk.set_appearance_mode("Dark")

    def set_color_theme(self, theme_color):
        """Prompt user to confirm and persist a color theme (requires restart)."""
        top_level_alert = ctk.CTkToplevel(self)
        top_level_alert.title("Theme")
        top_level_alert.geometry("300x200")
        top_level_alert.resizable(False, False)
        top_level_alert.grab_set()
        top_level_alert.transient(self)
        self.theme_popup = top_level_alert
        label = ctk.CTkLabel(
            top_level_alert,
            text=f"Restart to execute the theme {theme_color}",
            font=self.global_font,
        )
        label.pack(
            padx=5,
            pady=20,
            side="top",
        )
        accept_button = ctk.CTkButton(
            top_level_alert,
            text="Accept Theme",
            font=self.global_font,
            command=self.accept_button_clicked,
            corner_radius=0,
        )

        accept_button.pack(
            padx=5,
            side="left",
        )
        deny_button = ctk.CTkButton(
            top_level_alert,
            text="Deny Theme",
            font=self.global_font,
            command=self.deny_button_clicked,
            corner_radius=0,
        )
        deny_button.pack(
            padx=5,
            side="right",
        )
        top_level_alert.update_idletasks()
        w = top_level_alert.winfo_width()
        h = top_level_alert.winfo_height()
        x = self.winfo_x() + (self.winfo_width() // 2) - (w // 2)
        y = self.winfo_y() + (self.winfo_height() // 2) - (h // 2)
        top_level_alert.geometry(f"+{x}+{y}")

    def accept_button_clicked(self):
        """Save the selected theme to user profile and close popup."""
        if hasattr(self, "theme_popup"):
            self.theme_popup.destroy()
        try:
            _path = resource_path(
                "app/assets/themes/user_profile.text",
                write=True,
            )
            theme_name = self.replace_theme_color_option_menu.get()
            with open(_path, "w", encoding="utf-8") as f:
                f.write(str(resource_path(f"app/assets/themes/{theme_name}.json")))

        except FileNotFoundError:
            raise RuntimeError("Theme file not found.")

    def deny_button_clicked(self):
        """Close the theme confirmation popup without saving."""
        if hasattr(self, "theme_popup"):
            self.theme_popup.destroy()

    def show_frame(self, frame_class, *args, **kwargs):
        """Show a frame, creating it if necessary."""
        if frame_class not in self.frames:
            frame = frame_class(
                self.container,
                self.app_controller,
                *args,
                **kwargs,
            )
            self.frames[frame_class] = frame
            frame.grid(
                row=0,
                column=0,
                pady=5,
                padx=5,
                sticky="nsew",
            )
        else:
            frame = self.frames[frame_class]
        frame.tkraise()

    def switch_frame(self, option):
        """Switch between the three main interface modes."""
        if option == "Instructional drawing interface":
            self.app_controller.show_home()
        elif option == "Descriptive drawing interface":
            self.app_controller.show_user_interface()
        elif option == "Mathematical drawing interface":
            self.app_controller.show_user_interface_two()
