import customtkinter as ctk

from config import (
    BACKGROUND, SURFACE, PRIMARY_COLOR, SECONDARY_COLOR, SUCCESS,
    WARNING, DANGER, TEXT_PRIMARY, TEXT_SECONDARY, BORDER,
)
from ui.theme import FONT_FAMILY
from services.vault_statistics import get_vault_statistics


class StatisticsPage(ctk.CTkFrame):
    """Read-only overview of vault usage and password health."""

    def __init__(self, parent, navigate=None):
        super().__init__(parent, fg_color=BACKGROUND, corner_radius=0)
        self.navigate = navigate
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._build_header()
        self.content = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=PRIMARY_COLOR,
            scrollbar_button_hover_color=SECONDARY_COLOR,
        )
        self.content.grid(row=1, column=0, sticky="nsew", padx=28, pady=(0, 24))
        self.content.grid_columnconfigure((0, 1), weight=1)
        self.refresh()

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=35, pady=(30, 18))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="Vault Statistics", font=(FONT_FAMILY, 29, "bold"),
                     text_color=TEXT_PRIMARY).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(header, text="A clear overview of your saved accounts and vault health.",
                     font=(FONT_FAMILY, 12), text_color=TEXT_SECONDARY).grid(
                         row=1, column=0, sticky="w", pady=(5, 0))
        ctk.CTkButton(header, text="↻  Refresh", width=110, height=36,
                      fg_color=SURFACE, hover_color=BORDER, border_width=1,
                      border_color=BORDER, text_color=TEXT_PRIMARY,
                      command=self.refresh).grid(row=0, column=1, rowspan=2, padx=(12, 0))

    def _card(self, parent, row, column, label, value, hint, color=TEXT_PRIMARY):
        card = ctk.CTkFrame(parent, fg_color=SURFACE, corner_radius=15,
                            border_width=1, border_color=BORDER)
        card.grid(row=row, column=column, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(card, text=label.upper(), font=(FONT_FAMILY, 10, "bold"),
                     text_color=TEXT_SECONDARY).pack(anchor="w", padx=18, pady=(16, 5))
        ctk.CTkLabel(card, text=str(value), font=(FONT_FAMILY, 28, "bold"),
                     text_color=color).pack(anchor="w", padx=18)
        ctk.CTkLabel(card, text=hint, font=(FONT_FAMILY, 10),
                     text_color=TEXT_SECONDARY).pack(anchor="w", padx=18, pady=(4, 16))
        return card

    def _section(self, text):
        ctk.CTkLabel(self.content, text=text, font=(FONT_FAMILY, 17, "bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w", padx=8, pady=(22, 8))

    def refresh(self):
        for widget in self.content.winfo_children():
            widget.destroy()
        try:
            data = get_vault_statistics()
            cards = ctk.CTkFrame(self.content, fg_color="transparent")
            cards.pack(fill="x")
            cards.grid_columnconfigure((0, 1), weight=1)
            self._card(cards, 0, 0, "Saved accounts", data["total_entries"], "Credentials stored in your vault", SECONDARY_COLOR)
            self._card(cards, 0, 1, "Categories", data["total_categories"], "Distinct account categories", PRIMARY_COLOR)
            health_value = "—" if data["total_entries"] == 0 else f'{data["health_percentage"]:.0f}%'
            health_hint = "Add credentials to calculate health" if data["total_entries"] == 0 else "Share of passwords rated strong"
            self._card(cards, 1, 0, "Vault health", health_value, health_hint, SUCCESS)
            self._card(cards, 1, 1, "Reused groups", data["reused_password_groups"], "Groups sharing a password", WARNING if data["reused_password_groups"] else SUCCESS)

            self._section("Password strength")
            strength_panel = ctk.CTkFrame(self.content, fg_color=SURFACE, corner_radius=15,
                                          border_width=1, border_color=BORDER)
            strength_panel.pack(fill="x", padx=8, pady=6)
            total = max(data["total_entries"], 1)
            for label, key, color in (("Strong", "strong_passwords", SUCCESS),
                                      ("Moderate", "moderate_passwords", WARNING),
                                      ("Weak", "weak_passwords", DANGER)):
                line = ctk.CTkFrame(strength_panel, fg_color="transparent")
                line.pack(fill="x", padx=18, pady=(14, 3))
                ctk.CTkLabel(line, text=label, text_color=TEXT_PRIMARY,
                             font=(FONT_FAMILY, 12, "bold")).pack(side="left")
                ctk.CTkLabel(line, text=str(data[key]), text_color=color,
                             font=(FONT_FAMILY, 12, "bold")).pack(side="right")
                bar = ctk.CTkProgressBar(strength_panel, progress_color=color,
                                         fg_color="#252552", height=8)
                bar.pack(fill="x", padx=18, pady=(0, 8))
                bar.set(data[key] / total)
            ctk.CTkLabel(strength_panel, text="Strength is estimated locally using VaultX's password checks.",
                         font=(FONT_FAMILY, 10), text_color=TEXT_SECONDARY).pack(
                             anchor="w", padx=18, pady=(4, 14))

            self._section("Category breakdown")
            panel = ctk.CTkFrame(self.content, fg_color=SURFACE, corner_radius=15,
                                 border_width=1, border_color=BORDER)
            panel.pack(fill="x", padx=8, pady=6)
            if not data["category_distribution"]:
                ctk.CTkLabel(panel, text="No categories yet. Add credentials to see your breakdown.",
                             text_color=TEXT_SECONDARY, font=(FONT_FAMILY, 12)).pack(
                                 anchor="w", padx=18, pady=18)
            else:
                max_count = max(item["count"] for item in data["category_distribution"])
                palette = (SECONDARY_COLOR, PRIMARY_COLOR, SUCCESS, WARNING, DANGER)
                for index, item in enumerate(data["category_distribution"]):
                    row = ctk.CTkFrame(panel, fg_color="transparent")
                    row.pack(fill="x", padx=18, pady=8)
                    ctk.CTkLabel(row, text=item["category"], text_color=TEXT_PRIMARY,
                                 font=(FONT_FAMILY, 12)).pack(side="left")
                    ctk.CTkLabel(row, text=str(item["count"]), text_color=SECONDARY_COLOR,
                                 font=(FONT_FAMILY, 12, "bold")).pack(side="right")
                    bar = ctk.CTkProgressBar(panel, height=7, fg_color="#252552",
                                             progress_color=palette[index % len(palette)])
                    bar.pack(fill="x", padx=18, pady=(0, 8))
                    bar.set(item["count"] / max_count if max_count else 0)
        except Exception as error:
            ctk.CTkLabel(self.content, text=f"Unable to load statistics.\n\n{error}",
                         text_color=DANGER, font=(FONT_FAMILY, 13)).pack(
                             anchor="w", padx=20, pady=30)
