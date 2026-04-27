"""Terms of Use dialog with acceptance persistence."""

import customtkinter as ctk

from ..utils.path_helper import resource_path


class UserProfile(ctk.CTkToplevel):
    """Modal dialog for accepting terms of use.

    Stores acceptance flag in a local file. If already accepted, the dialog
    closes immediately without showing.
    """

    def __init__(self, master, controller):
        """Initialize the dialog and check for prior acceptance.

        Args:
            master: Parent Tkinter window.
            controller: Application controller (used to exit if denied).
        """
        super().__init__(master)
        self.controller = controller
        self.flag_validation = False
        try:
            flag_file = resource_path(
                "app/assets/themes/user_flag.text",
                write=True,
            )
            with open(flag_file, encoding="utf-8") as f:
                content = f.read().strip()
                if content == "accepted":
                    self.flag_validation = True
                    self.destroy()
                    return
        except FileNotFoundError:
            pass
        self.myFont = ctk.CTkFont(
            family="Arial",
            size=17,
            weight="bold",
            slant="roman",
            underline=False,
            overstrike=False,
        )
        self.title("Own Terms Of Use")
        self.geometry("800x350")
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()
        self.update_idletasks()
        self.text = "Alpha Project - Legal Disclaimer & License\
\n1. Purpose: This software is an academic\
 prototype for geopolitical and financial risk analysis.\
\n2. Financial Advice: The outputs, including\
 RSI, Volatility, and Drawdowns,\
\nare for educational purposes only.\
 They do NOT constitute financial advice or signals for trading.\
\n3. Data Integrity: Market data is sourced via YFinance API.\
\nThe developer is not responsible for data lags or inaccuracies.\
\n4. Liability: The developer (Eng Ahmad ) shall not be held liable for\
\nany financial losses incurred from the use of this tool.\
\nBy entering the access key, you acknowledge that you\
\nunderstand the risks of algorithmic financial analysis."
        self.myLabel = ctk.CTkLabel(
            self,
            text=self.text,
            font=self.myFont,
            text_color="red",
            justify="center",
            anchor="w",
        )
        self.myLabel.pack(pady=5)
        self.my_enter = ctk.CTkEntry(
            self,
            placeholder_text="I accept these terms",
            font=self.myFont,
            height=40,
            width=200,
            corner_radius=0,
        )
        self.my_enter.pack(pady=10)
        self.my_enter.bind(
            "<Return>",
            lambda event: self.submit(),
        )
        self.my_button = ctk.CTkButton(
            self,
            text="Submit",
            font=self.myFont,
            corner_radius=0,
            command=self.submit,
        )
        self.my_button.pack(pady=10)

        self.protocol(
            "WM_DELETE_WINDOW",
            self.on_window_close,
        )
        self.center_window(master)

    def center_window(self, parent):
        """Center the dialog relative to the parent window."""
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (w // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (h // 2)
        self.geometry(f"+{x}+{y}")

    def submit(self):
        """Validate the acceptance phrase and persist the flag."""
        password = self.my_enter.get()
        if password == "I accept these terms":
            self.flag_validation = True
            try:
                flag_file = resource_path(
                    "app/assets/themes/user_flag.text",
                    write=True,
                )
                with open(
                    flag_file,
                    "w",
                    encoding="utf-8",
                ) as f:
                    f.write("accepted")
            except Exception:
                pass
            self.destroy()

        else:
            self.my_enter.delete(0, "end")
            self.my_enter.focus()

    def on_window_close(self):
        """Close window and exit the program if flag_validation is False."""
        if not self.flag_validation:
            self.controller.on_exit()
        self.destroy()
