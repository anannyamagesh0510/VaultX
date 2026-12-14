
import customtkinter as ctk

from config import (
    BACKGROUND,
    SURFACE,
    PRIMARY_COLOR,
    SECONDARY_COLOR,
    SUCCESS,
    WARNING,
    DANGER,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    BORDER,
)

from services.vault_statistics import (
    get_vault_statistics,
)

from security.session_manager import (
    is_session_unlocked,
)


# =========================================================
# VAULTX DASHBOARD THEME
# =========================================================

BG = "#0A0A1F"
CARD = "#16163A"
SIDEBAR = "#11112D"

VIOLET = "#7C3AED"
CYAN = "#22D3EE"
MINT = "#34D399"
AMBER = "#FBBF24"
PINK = "#FB3B6B"

WHITE = "#F8FAFC"
MUTED = "#A5B4FC"
BORDER_COLOR = "#30305A"


class Dashboard(ctk.CTkFrame):

    def __init__(self, parent, navigate=None):

        super().__init__(
            parent,
            fg_color=BG,
            corner_radius=0,
        )

        self.navigate = navigate
        self.statistics = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_content()

        self.refresh_dashboard()

    # =====================================================
    # HEADER
    # =====================================================

    def _build_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=30,
            pady=(25, 10),
        )

        header.grid_columnconfigure(0, weight=1)

        title_area = ctk.CTkFrame(
            header,
            fg_color="transparent",
        )

        title_area.grid(
            row=0,
            column=0,
            sticky="w",
        )

        ctk.CTkLabel(
            title_area,
            text="Good to see you!",
            font=("Segoe UI", 27, "bold"),
            text_color=WHITE,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_area,
            text="Here's what's happening inside your vault.",
            font=("Segoe UI", 12),
            text_color=MUTED,
        ).pack(
            anchor="w",
            pady=(5, 0),
        )

        right_area = ctk.CTkFrame(
            header,
            fg_color="transparent",
        )

        right_area.grid(
            row=0,
            column=1,
            sticky="e",
        )

        self.vault_status = ctk.CTkLabel(
            right_area,
            text="●  VAULT UNLOCKED",
            font=("Segoe UI", 11, "bold"),
            text_color=MINT,
        )

        self.vault_status.pack(
            pady=(0, 8),
        )

        ctk.CTkButton(
            right_area,
            text="↻  Refresh",
            width=105,
            height=34,
            fg_color=CARD,
            hover_color="#252553",
            border_width=1,
            border_color=BORDER_COLOR,
            text_color=CYAN,
            font=("Segoe UI", 11, "bold"),
            command=self.refresh_dashboard,
        ).pack()

    # =====================================================
    # MAIN CONTENT
    # =====================================================

    def _build_content(self):

        self.content = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=VIOLET,
            scrollbar_button_hover_color=CYAN,
        )

        self.content.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=30,
            pady=(5, 25),
        )

        self.content.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1,
        )

        self._build_stat_cards()
        self._build_health_section()
        self._build_lower_sections()

    # =====================================================
    # STATISTIC CARDS
    # =====================================================

    def _build_stat_cards(self):

        self.stat_section = ctk.CTkFrame(
            self.content,
            fg_color="transparent",
        )

        self.stat_section.grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="ew",
            pady=(5, 20),
        )

        self.stat_section.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1,
            uniform="stats",
        )

        self.stat_values = {}

        cards = [
            ("total_entries", "TOTAL PASSWORDS", "▣", CYAN),
            ("total_categories", "CATEGORIES", "▦", VIOLET),
            ("strong_passwords", "STRONG PASSWORDS", "✓", MINT),
            ("weak_passwords", "WEAK PASSWORDS", "!", PINK),
        ]

        for index, (key, label, symbol, color) in enumerate(cards):

            card = ctk.CTkFrame(
                self.stat_section,
                fg_color=CARD,
                corner_radius=15,
                border_width=1,
                border_color=BORDER_COLOR,
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=6,
                ipadx=5,
                ipady=12,
            )

            top = ctk.CTkFrame(
                card,
                fg_color="transparent",
            )

            top.pack(
                fill="x",
                padx=15,
                pady=(8, 5),
            )

            ctk.CTkLabel(
                top,
                text=symbol,
                font=("Segoe UI", 20, "bold"),
                text_color=color,
            ).pack(side="left")

            ctk.CTkLabel(
                card,
                text=label,
                font=("Segoe UI", 10, "bold"),
                text_color=MUTED,
            ).pack(
                anchor="w",
                padx=15,
                pady=(5, 0),
            )

            value_label = ctk.CTkLabel(
                card,
                text="0",
                font=("Segoe UI", 30, "bold"),
                text_color=WHITE,
            )

            value_label.pack(
                anchor="w",
                padx=15,
                pady=(5, 10),
            )

            self.stat_values[key] = value_label

    # =====================================================
    # VAULT HEALTH
    # =====================================================

    def _build_health_section(self):

        self.health_card = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=16,
            border_width=1,
            border_color=BORDER_COLOR,
        )

        self.health_card.grid(
            row=1,
            column=0,
            columnspan=4,
            sticky="ew",
            padx=6,
            pady=(0, 20),
        )

        self.health_card.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(
            self.health_card,
            fg_color="transparent",
        )

        header.pack(
            fill="x",
            padx=22,
            pady=(20, 10),
        )

        ctk.CTkLabel(
            header,
            text="Vault Security Health",
            font=("Segoe UI", 19, "bold"),
            text_color=WHITE,
        ).pack(side="left")

        self.health_percentage = ctk.CTkLabel(
            header,
            text="0%",
            font=("Segoe UI", 23, "bold"),
            text_color=MINT,
        )

        self.health_percentage.pack(side="right")

        self.health_bar = ctk.CTkProgressBar(
            self.health_card,
            height=13,
            corner_radius=10,
            fg_color="#29294C",
            progress_color=MINT,
        )

        self.health_bar.pack(
            fill="x",
            padx=22,
            pady=(5, 12),
        )

        self.health_bar.set(0)

        self.health_description = ctk.CTkLabel(
            self.health_card,
            text="Analyzing your passwords...",
            font=("Segoe UI", 12),
            text_color=MUTED,
        )

        self.health_description.pack(
            anchor="w",
            padx=22,
            pady=(0, 20),
        )

    # =====================================================
    # LOWER SECTIONS
    # =====================================================

    def _build_lower_sections(self):

        self.lower_section = ctk.CTkFrame(
            self.content,
            fg_color="transparent",
        )

        self.lower_section.grid(
            row=2,
            column=0,
            columnspan=4,
            sticky="nsew",
        )

        self.lower_section.grid_columnconfigure(
            (0, 1),
            weight=1,
            uniform="lower",
        )

        self._build_strength_card()
        self._build_category_card()

        self._build_quick_actions()

    # =====================================================
    # PASSWORD STRENGTH CARD
    # =====================================================

    def _build_strength_card(self):

        self.strength_card = ctk.CTkFrame(
            self.lower_section,
            fg_color=CARD,
            corner_radius=16,
            border_width=1,
            border_color=BORDER_COLOR,
        )

        self.strength_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(6, 10),
            pady=(0, 15),
        )

        ctk.CTkLabel(
            self.strength_card,
            text="Password Strength",
            font=("Segoe UI", 17, "bold"),
            text_color=WHITE,
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 15),
        )

        self.strength_rows = {}

        rows = [
            ("Strong", MINT, "strong_passwords"),
            ("Moderate", AMBER, "moderate_passwords"),
            ("Weak", PINK, "weak_passwords"),
        ]

        for label, color, key in rows:

            row = ctk.CTkFrame(
                self.strength_card,
                fg_color="transparent",
            )

            row.pack(
                fill="x",
                padx=20,
                pady=9,
            )

            ctk.CTkLabel(
                row,
                text=label,
                font=("Segoe UI", 12),
                text_color=MUTED,
            ).pack(side="left")

            value = ctk.CTkLabel(
                row,
                text="0",
                font=("Segoe UI", 13, "bold"),
                text_color=color,
            )

            value.pack(side="right")

            self.strength_rows[key] = value

        self.reused_label = ctk.CTkLabel(
            self.strength_card,
            text="Reused password groups: 0",
            font=("Segoe UI", 11),
            text_color=PINK,
        )

        self.reused_label.pack(
            anchor="w",
            padx=20,
            pady=(15, 20),
        )

    # =====================================================
    # CATEGORY CARD
    # =====================================================

    def _build_category_card(self):

        self.category_card = ctk.CTkFrame(
            self.lower_section,
            fg_color=CARD,
            corner_radius=16,
            border_width=1,
            border_color=BORDER_COLOR,
        )

        self.category_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(10, 6),
            pady=(0, 15),
        )

        ctk.CTkLabel(
            self.category_card,
            text="Category Breakdown",
            font=("Segoe UI", 17, "bold"),
            text_color=WHITE,
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 15),
        )

        self.category_container = ctk.CTkFrame(
            self.category_card,
            fg_color="transparent",
        )

        self.category_container.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 15),
        )

    # =====================================================
    # QUICK ACTIONS
    # =====================================================

    def _build_quick_actions(self):

        actions_card = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=16,
            border_width=1,
            border_color=BORDER_COLOR,
        )

        actions_card.grid(
            row=3,
            column=0,
            columnspan=4,
            sticky="ew",
            padx=6,
            pady=(0, 15),
        )

        ctk.CTkLabel(
            actions_card,
            text="Quick Actions",
            font=("Segoe UI", 17, "bold"),
            text_color=WHITE,
        ).pack(
            anchor="w",
            padx=20,
            pady=(18, 12),
        )

        button_area = ctk.CTkFrame(
            actions_card,
            fg_color="transparent",
        )

        button_area.pack(
            fill="x",
            padx=15,
            pady=(0, 18),
        )

        actions = [
            ("＋  Add Password", "passwords"),
            ("⚡  Password Generator", "generator"),
            ("◈  Security Health", "health"),
            ("▦  Statistics", "statistics"),
        ]

        for text, page in actions:

            ctk.CTkButton(
                button_area,
                text=text,
                height=40,
                corner_radius=9,
                fg_color="#22224A",
                hover_color="#34346B",
                border_width=1,
                border_color=BORDER_COLOR,
                text_color=CYAN,
                font=("Segoe UI", 11, "bold"),
                command=lambda p=page: self._navigate(p),
            ).pack(
                side="left",
                expand=True,
                fill="x",
                padx=5,
            )

    # =====================================================
    # CATEGORY DISPLAY
    # =====================================================

    def _update_categories(self, categories):

        for widget in self.category_container.winfo_children():
            widget.destroy()

        if not categories:

            ctk.CTkLabel(
                self.category_container,
                text="No categories yet.\nAdd your first password!",
                font=("Segoe UI", 12),
                text_color=MUTED,
                justify="left",
            ).pack(
                anchor="w",
                pady=10,
            )

            return

        colors = [
            CYAN,
            VIOLET,
            MINT,
            AMBER,
            PINK,
        ]

        for index, item in enumerate(categories[:6]):

            category = item["category"]
            count = item["count"]
            color = colors[index % len(colors)]

            row = ctk.CTkFrame(
                self.category_container,
                fg_color="transparent",
            )

            row.pack(
                fill="x",
                pady=5,
            )

            ctk.CTkLabel(
                row,
                text="●",
                text_color=color,
                font=("Segoe UI", 13),
            ).pack(side="left")

            ctk.CTkLabel(
                row,
                text=category,
                text_color=WHITE,
                font=("Segoe UI", 11),
            ).pack(
                side="left",
                padx=9,
            )

            ctk.CTkLabel(
                row,
                text=str(count),
                text_color=color,
                font=("Segoe UI", 12, "bold"),
            ).pack(side="right")

    # =====================================================
    # REFRESH DASHBOARD
    # =====================================================

    def refresh_dashboard(self):

        if not self.winfo_exists():
            return

        try:

            if not is_session_unlocked():

                self.vault_status.configure(
                    text="●  VAULT LOCKED",
                    text_color=PINK,
                )

                return

            self.vault_status.configure(
                text="●  VAULT UNLOCKED",
                text_color=MINT,
            )

            self.statistics = get_vault_statistics()

            stats = self.statistics

            # Top statistics

            for key, label in self.stat_values.items():

                label.configure(
                    text=str(stats.get(key, 0))
                )

            # Security health

            health = stats.get(
                "health_percentage",
                0,
            )

            health = max(
                0,
                min(100, float(health)),
            )

            total_entries = int(stats.get("total_entries", 0))
            if total_entries == 0:
                self.health_percentage.configure(text="—", text_color=CYAN)
                self.health_bar.set(0)
                self.health_bar.configure(progress_color=CYAN)
                self.health_description.configure(
                    text="Your vault is ready. Add your first credential to see its security health.",
                    text_color=MUTED,
                )
            else:
                self.health_percentage.configure(text=f"{health:.0f}%")
                self.health_bar.set(health / 100)

                if health >= 80:
                    health_color = MINT
                    health_text = "Excellent! Your vault is in good shape."

                elif health >= 50:
                    health_color = AMBER
                    health_text = "Your vault needs a little attention."

                else:
                    health_color = PINK
                    health_text = "Review your weak and reused passwords."

                self.health_percentage.configure(text_color=health_color)
                self.health_bar.configure(progress_color=health_color)
                self.health_description.configure(text=health_text, text_color=MUTED)

            # Password strength

            for key, label in self.strength_rows.items():

                label.configure(
                    text=str(stats.get(key, 0))
                )

            reused = stats.get(
                "reused_password_groups",
                0,
            )

            self.reused_label.configure(
                text=f"Reused password groups: {reused}"
            )

            # Categories

            self._update_categories(
                stats.get(
                    "category_distribution",
                    [],
                )
            )

        except Exception:

            self.health_description.configure(
                text="Unable to load vault statistics.",
                text_color=PINK,
            )

    # =====================================================
    # NAVIGATION
    # =====================================================

    def _navigate(self, page):

        if self.navigate:
            self.navigate(page)
