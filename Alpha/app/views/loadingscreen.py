"""Splash screen with loading animation while the application starts."""

import customtkinter as ctk
from PIL import Image

from ..utils.path_helper import resource_path

ctk.deactivate_automatic_dpi_awareness()
ctk.set_appearance_mode("System")


class LoadingScreen(ctk.CTk):
    """Splash screen with loading animation while the application starts."""

    def __init__(self):
        """Create the loading window with a logo and animated progress bar."""
        super().__init__()
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.config(bg="#000000")  # any color not used in the image
        self.attributes("-transparentcolor", "#000000")
        image_path = resource_path("app/assets/images/logo.jpg")

        ctk_img = ctk.CTkImage(
            light_image=Image.open(image_path),
            dark_image=Image.open(image_path),
            size=Image.open(image_path).size,
        )
        self.label = ctk.CTkLabel(
            self,
            image=ctk_img,
            text="",
            bg_color="#000000",
        )
        self.label.pack()
        self.progressbar = ctk.CTkProgressBar(
            self,
            corner_radius=0,
            mode="indeterminate",
            width=Image.open(image_path).size[0],
            height=20,
            indeterminate_speed=2,
        )
        self.progressbar.pack()
        self.progressbar.start()
        img_height, img_width = Image.open(image_path).size
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w // 2) - (img_width // 2)
        y = (screen_h // 2) - (img_height // 2)
        self.geometry(f"{img_width}x{img_height}+{x}+{y}")
