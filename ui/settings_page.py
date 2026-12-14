import customtkinter as ctk
from tkinter import messagebox

from config import (
    BACKGROUND, SURFACE, TEXT_PRIMARY, TEXT_SECONDARY, BORDER,
    PRIMARY_COLOR, SECONDARY_COLOR, SUCCESS, WARNING, DANGER,
)
from ui.theme import FONT_FAMILY
from services.preferences_service import (
    get_auto_lock_minutes, set_auto_lock_minutes,
)


class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, on_lock=None, navigate=None):
        super().__init__(parent, fg_color=BACKGROUND, corner_radius=0)
        self.on_lock = on_lock
        self.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=35, pady=(32, 20))
        ctk.CTkLabel(header, text="Settings", font=(FONT_FAMILY, 29, "bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w")
        ctk.CTkLabel(header, text="Personalise your local VaultX experience and session security.",
                     font=(FONT_FAMILY, 12), text_color=TEXT_SECONDARY).pack(anchor="w", pady=(5, 0))

        security = self._panel("SESSION SECURITY")
        ctk.CTkLabel(security, text="Automatic lock", font=(FONT_FAMILY, 16, "bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w", padx=22, pady=(2, 4))
        ctk.CTkLabel(security, text="Choose how long VaultX can remain inactive before locking your vault.",
                     font=(FONT_FAMILY, 11), text_color=TEXT_SECONDARY).pack(anchor="w", padx=22, pady=(0, 12))

        controls = ctk.CTkFrame(security, fg_color="transparent")
        controls.pack(fill="x", padx=22, pady=(0, 16))
        current_minutes = get_auto_lock_minutes()
        current_label = f"{current_minutes} minute" + ("s" if current_minutes != 1 else "")
        self.timeout_var = ctk.StringVar(value=current_label)
        self.timeout_menu = ctk.CTkOptionMenu(
            controls, values=["1 minute", "5 minutes", "10 minutes", "15 minutes", "30 minutes"],
            variable=self.timeout_var, width=160, height=36,
            fg_color=SURFACE, button_color=PRIMARY_COLOR,
            button_hover_color="#6530C7", text_color=TEXT_PRIMARY,
            command=self._save_timeout,
        )
        self.timeout_menu.pack(side="left")
        self.save_status = ctk.CTkLabel(controls, text="Saved automatically",
                                        font=(FONT_FAMILY, 10), text_color=SUCCESS)
        self.save_status.pack(side="left", padx=14)

        ctk.CTkButton(
            security, text="Lock Vault Now", height=42, width=180,
            fg_color=PRIMARY_COLOR, hover_color="#6530C7",
            text_color=TEXT_PRIMARY, font=(FONT_FAMILY, 12, "bold"),
            command=self._lock,
        ).pack(anchor="w", padx=22, pady=(0, 22))

        privacy = self._panel("PRIVACY & STORAGE")
        ctk.CTkLabel(privacy, text="Offline-first by design", font=(FONT_FAMILY, 16, "bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w", padx=22, pady=(2, 5))
        ctk.CTkLabel(privacy, text=(
            "Your encrypted vault is stored locally on this computer. VaultX does not configure cloud sync.\n"
            "Keep your database file and backups private; never upload them to a public repository."
        ), font=(FONT_FAMILY, 11), text_color=TEXT_SECONDARY,
            justify="left", wraplength=850).pack(anchor="w", padx=22, pady=(0, 20))

        about = self._panel("ABOUT VAULTX")
        ctk.CTkLabel(about, text="VaultX  •  Secure by design", font=(FONT_FAMILY, 16, "bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w", padx=22, pady=(2, 5))
        ctk.CTkLabel(about, text=(
            "An offline desktop password-manager learning project using local encryption.\n"
            "It has not undergone an independent security audit and should not be treated as audited security software."
        ), font=(FONT_FAMILY, 11), text_color=TEXT_SECONDARY,
            justify="left", wraplength=850).pack(anchor="w", padx=22, pady=(0, 20))

    def _panel(self, heading):
        panel = ctk.CTkFrame(self, fg_color=SURFACE, corner_radius=16,
                             border_width=1, border_color=BORDER)
        panel.pack(fill="x", padx=35, pady=9)
        ctk.CTkLabel(panel, text=heading, font=(FONT_FAMILY, 11, "bold"),
                     text_color=SECONDARY_COLOR).pack(anchor="w", padx=22, pady=(20, 12))
        return panel

    def _save_timeout(self, selected):
        try:
            minutes = int(selected.split()[0])
            set_auto_lock_minutes(minutes)
            self.save_status.configure(text="Saved automatically", text_color=SUCCESS)
        except (ValueError, RuntimeError) as error:
            self.save_status.configure(text="Could not save", text_color=DANGER)
            messagebox.showerror("Settings", str(error), parent=self)

    def _lock(self):
        if callable(self.on_lock):
            self.on_lock()
