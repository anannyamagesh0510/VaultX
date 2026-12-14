
import customtkinter as ctk
from pathlib import Path
from PIL import Image

from config import (
    SIDEBAR,
    PRIMARY_COLOR,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    BORDER,
    SECONDARY_COLOR,
)

from ui.theme import FONT_FAMILY


class Sidebar(ctk.CTkFrame):

    def __init__(self, parent, navigate):

        super().__init__(
            parent,
            width=230,
            fg_color=SIDEBAR,
            corner_radius=0,
            border_width=1,
            border_color=BORDER,
        )

        self.navigate = navigate
        self.active_page = None

        self.nav_buttons = {}

        self.pack_propagate(False)

        self.grid_propagate(False)

        self._build_ui()

    # =====================================================
    # BUILD SIDEBAR
    # =====================================================

    def _build_ui(self):

        # -------------------------------------------------
        # BRANDING
        # -------------------------------------------------

        logo_path = Path(__file__).resolve().parent.parent / "assets" / "vaultx_logo.png"
        self.logo_image = None

        if logo_path.exists():
            try:
                logo_source = Image.open(logo_path).convert("RGBA")
                self.logo_image = ctk.CTkImage(
                    light_image=logo_source,
                    dark_image=logo_source,
                    size=(38, 38),
                )
            except Exception as error:
                print(f"Sidebar logo could not be loaded: {error}")

        logo = ctk.CTkLabel(
            self,
            text="VaultX",
            image=self.logo_image,
            compound="left",
            font=(FONT_FAMILY, 27, "bold"),
            text_color=TEXT_PRIMARY,
            padx=0,
        )

        logo.pack(
            anchor="w",
            padx=22,
            pady=(25, 4),
        )

        subtitle = ctk.CTkLabel(
            self,
            text="YOUR DIGITAL LIFE, SECURED.",
            font=(FONT_FAMILY, 9, "bold"),
            text_color=TEXT_SECONDARY,
        )

        subtitle.pack(
            anchor="w",
            padx=26,
            pady=(0, 35),
        )

        # -------------------------------------------------
        # SECTION LABEL
        # -------------------------------------------------

        section_label = ctk.CTkLabel(
            self,
            text="WORKSPACE",
            font=(FONT_FAMILY, 10, "bold"),
            text_color=SECONDARY_COLOR,
        )

        section_label.pack(
            anchor="w",
            padx=25,
            pady=(0, 12),
        )

        # -------------------------------------------------
        # NAVIGATION ITEMS
        # -------------------------------------------------

        navigation_items = [
            ("◈   Dashboard", "dashboard"),
            ("▣   My Passwords", "passwords"),
            ("✧   Password Generator", "generator"),
            ("♡   Security Health", "health"),
            ("▤   Vault Statistics", "statistics"),
            ("⚙   Settings", "settings"),
        ]

        for label, page in navigation_items:

            button = ctk.CTkButton(
                self,
                text=label,
                anchor="w",
                height=46,
                corner_radius=10,
                fg_color="transparent",
                hover_color="#252552",
                text_color=TEXT_SECONDARY,
                font=(FONT_FAMILY, 13),
                command=lambda p=page: self.select_page(p),
            )

            button.pack(
                fill="x",
                padx=14,
                pady=4,
            )

            self.nav_buttons[page] = button

        # -------------------------------------------------
        # BOTTOM STATUS
        # -------------------------------------------------

        bottom_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        bottom_frame.pack(
            side="bottom",
            fill="x",
            padx=20,
            pady=24,
        )

        status_frame = ctk.CTkFrame(
            bottom_frame,
            fg_color="#191938",
            corner_radius=10,
            border_width=1,
            border_color=BORDER,
        )

        status_frame.pack(
            fill="x",
        )

        status_dot = ctk.CTkLabel(
            status_frame,
            text="●",
            font=(FONT_FAMILY, 12),
            text_color=SECONDARY_COLOR,
        )

        status_dot.pack(
            side="left",
            padx=(12, 7),
            pady=12,
        )

        status_text = ctk.CTkLabel(
            status_frame,
            text="OFFLINE VAULT",
            font=(FONT_FAMILY, 10, "bold"),
            text_color=TEXT_PRIMARY,
        )

        status_text.pack(
            side="left",
            pady=12,
        )

        footer = ctk.CTkLabel(
            bottom_frame,
            text="VaultX  •  Secure by design",
            font=(FONT_FAMILY, 9),
            text_color=TEXT_SECONDARY,
        )

        footer.pack(
            anchor="center",
            pady=(12, 0),
        )

    # =====================================================
    # SELECT PAGE
    # =====================================================

    def select_page(self, page, navigate=True):

        if page not in self.nav_buttons:
            return

        # Avoid unnecessary updates

        if self.active_page != page:

            for button in self.nav_buttons.values():

                button.configure(
                    fg_color="transparent",
                    text_color=TEXT_SECONDARY,
                )

            selected_button = self.nav_buttons[page]

            selected_button.configure(
                fg_color=PRIMARY_COLOR,
                text_color=TEXT_PRIMARY,
            )

            self.active_page = page

        # Navigate only when requested

        if navigate:
            self.navigate(page)
