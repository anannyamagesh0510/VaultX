
import customtkinter as ctk
from pathlib import Path
from PIL import Image, ImageTk

from config import APP_NAME, BACKGROUND

from database.connection import init_database

from security.authentication import is_vault_initialized
from security.session_manager import (
    is_session_unlocked,
    lock_session,
    auto_lock_if_idle,
)

from ui.auth_page import AuthPage
from ui.sidebar import Sidebar
from ui.dashboard import Dashboard
from ui.passwords_page import PasswordsPage
from ui.generator_page import GeneratorPage
from ui.health_page import HealthPage
from ui.statistics_page import StatisticsPage
from ui.settings_page import SettingsPage


class VaultXApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title(f"{APP_NAME} | Secure Password Manager")
        self.geometry("1250x780")
        self.minsize(1050, 680)
        self.configure(fg_color=BACKGROUND)
        self._set_window_icon()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.sidebar = None
        self.content_area = None
        self.auth_page = None

        self.current_page = None
        self.current_view = None
        self.closing = False

        init_database()

        if is_session_unlocked():
            self.show_main_application()
        else:
            self.show_auth_page()

        self.after(5000, self._check_auto_lock)

        self.protocol(
            "WM_DELETE_WINDOW",
            self.on_close,
        )


    # =====================================================
    # WINDOW BRANDING
    # =====================================================

    def _set_window_icon(self):
        """Set the VaultX icon without making startup depend on it."""
        icon_path = Path(__file__).resolve().parent.parent / "assets" / "vaultx_icon.png"
        try:
            if icon_path.exists():
                icon_image = Image.open(icon_path).convert("RGBA").resize(
                    (64, 64), Image.Resampling.LANCZOS
                )
                self._window_icon = ImageTk.PhotoImage(icon_image)
                self.iconphoto(True, self._window_icon)
        except Exception as error:
            print(f"Window icon could not be loaded: {error}")

    # =====================================================
    # CLEAR WINDOW
    # =====================================================

    def _clear_window(self):

        for widget in self.winfo_children():
            widget.destroy()

        self.sidebar = None
        self.content_area = None
        self.auth_page = None

    # =====================================================
    # AUTHENTICATION
    # =====================================================

    def show_auth_page(self):

        self._clear_window()
        self.current_view = "auth"

        self.auth_page = AuthPage(
            parent=self,
            on_authenticated=self.show_main_application,
            vault_exists=is_vault_initialized(),
        )

        self.auth_page.pack(
            fill="both",
            expand=True,
        )

    # =====================================================
    # MAIN APPLICATION
    # =====================================================

    def show_main_application(self):

        if not is_session_unlocked():
            self.show_auth_page()
            return

        self._clear_window()
        self.current_view = "main"

        main_container = ctk.CTkFrame(
            self,
            fg_color=BACKGROUND,
            corner_radius=0,
        )

        main_container.pack(
            fill="both",
            expand=True,
        )

        main_container.grid_columnconfigure(1, weight=1)
        main_container.grid_rowconfigure(0, weight=1)

        # Content area

        self.content_area = ctk.CTkFrame(
            main_container,
            fg_color=BACKGROUND,
            corner_radius=0,
        )

        self.content_area.grid(
            row=0,
            column=1,
            sticky="nsew",
        )

        # Sidebar

        self.sidebar = Sidebar(
            main_container,
            navigate=self.show_page,
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        self.show_page("dashboard")

    # =====================================================
    # MOUNT PAGE
    # =====================================================

    def _mount_page(self, page_instance):

        if page_instance is None:
            raise RuntimeError(
                "The requested page did not return a page instance."
            )

        page_instance.pack(
            fill="both",
            expand=True,
        )

    # =====================================================
    # PAGE NAVIGATION
    # =====================================================

    def show_page(self, page):

        if self.current_view != "main":
            return

        if self.content_area is None:
            return

        for widget in self.content_area.winfo_children():
            widget.destroy()

        self.current_page = page

        if self.sidebar is not None:
            self.sidebar.select_page(
                page,
                navigate=False,
            )

        try:

            if page == "dashboard":

                page_instance = Dashboard(
                    self.content_area,
                    navigate=self.show_page,
                )

            elif page == "passwords":

                page_instance = PasswordsPage(
                    self.content_area,
                    navigate=self.show_page,
                )

            elif page == "generator":

                page_instance = GeneratorPage(
                    self.content_area,
                    navigate=self.show_page,
                )

            elif page == "health":

                page_instance = HealthPage(
                    self.content_area,
                    navigate=self.show_page,
                )

            elif page == "statistics":

                page_instance = StatisticsPage(
                    self.content_area,
                    navigate=self.show_page,
                )

            elif page == "settings":

                page_instance = SettingsPage(
                    self.content_area,
                    on_lock=self.lock_vault_now,
                    navigate=self.show_page,
                )

            else:

                self._show_placeholder(
                    "Page Not Found",
                    "The requested page is not available.",
                )
                return

            self._mount_page(page_instance)

        except Exception as error:

            print(
                f"Page loading error [{page}]: {error}"
            )

            self._show_placeholder(
                "Unable to load page",
                f"An error occurred while opening {page}.\n"
                "Check the PyCharm terminal for details.",
            )

    # =====================================================
    # PLACEHOLDER
    # =====================================================

    def _show_placeholder(self, title, description):

        container = ctk.CTkFrame(
            self.content_area,
            fg_color="transparent",
        )

        container.pack(
            fill="both",
            expand=True,
            padx=40,
            pady=40,
        )

        ctk.CTkLabel(
            container,
            text=title,
            font=("Segoe UI", 29, "bold"),
            text_color="#F8FAFC",
        ).pack(
            anchor="w",
            pady=(0, 10),
        )

        ctk.CTkLabel(
            container,
            text=description,
            font=("Segoe UI", 13),
            text_color="#A5B4FC",
            justify="left",
            wraplength=650,
        ).pack(anchor="w")

    # =====================================================
    # MANUAL LOCK
    # =====================================================

    def lock_vault_now(self):
        lock_session()
        self.show_auth_page()

    # =====================================================
    # AUTO LOCK
    # =====================================================

    def _check_auto_lock(self):

        if self.closing:
            return

        try:

            if self.current_view == "main":

                auto_lock_if_idle()

                if not is_session_unlocked():
                    self.show_auth_page()

        except Exception as error:
            print(f"Auto-lock check error: {error}")

        if not self.closing:
            self.after(
                5000,
                self._check_auto_lock,
            )

    # =====================================================
    # CLOSE APPLICATION
    # =====================================================

    def on_close(self):

        self.closing = True

        try:
            lock_session()
        except Exception as error:
            print(f"Session lock error: {error}")

        self.destroy()


# =========================================================
# ENTRY POINT
# =========================================================

def run_app():

    app = VaultXApp()
    app.mainloop()


if __name__ == "__main__":
    run_app()
