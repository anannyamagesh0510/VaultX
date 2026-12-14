
import customtkinter as ctk
from tkinter import messagebox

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

from services.vault_service import get_all_password_entries
from services.vault_health_service import get_reused_password_groups
from security.password_analyzer import analyze_password


class HealthPage(ctk.CTkFrame):

    def __init__(self, parent, navigate=None):
        super().__init__(
            parent,
            fg_color=BACKGROUND,
            corner_radius=0,
        )

        self.navigate = navigate

        self._build_ui()
        self.refresh_health()

    # =====================================================
    # MAIN UI
    # =====================================================

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        header = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=35,
            pady=(30, 15),
        )

        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Security Health",
            font=("Segoe UI", 29, "bold"),
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header,
            text="Understand the strength of your saved credentials.",
            font=("Segoe UI", 12),
            text_color=TEXT_SECONDARY,
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=(5, 0),
        )

        ctk.CTkButton(
            header,
            text="↻  Refresh",
            width=115,
            height=36,
            fg_color=SURFACE,
            hover_color=BORDER,
            border_width=1,
            border_color=BORDER,
            text_color=TEXT_PRIMARY,
            command=self.refresh_health,
        ).grid(
            row=0,
            column=1,
            rowspan=2,
            padx=(15, 0),
        )

        # Scrollable content
        self.content = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=PRIMARY_COLOR,
            scrollbar_button_hover_color=SECONDARY_COLOR,
        )
        self.content.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=25,
            pady=(0, 25),
        )

        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_columnconfigure(1, weight=1)

    # =====================================================
    # CARD HELPERS
    # =====================================================

    def _create_card(self, parent, row, column, title, value, subtitle, color):
        card = ctk.CTkFrame(
            parent,
            fg_color=SURFACE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER,
        )

        card.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=8,
            pady=8,
        )

        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=title.upper(),
            font=("Segoe UI", 10, "bold"),
            text_color=TEXT_SECONDARY,
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=18,
            pady=(17, 5),
        )

        ctk.CTkLabel(
            card,
            text=str(value),
            font=("Segoe UI", 29, "bold"),
            text_color=color,
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=18,
        )

        ctk.CTkLabel(
            card,
            text=subtitle,
            font=("Segoe UI", 10),
            text_color=TEXT_SECONDARY,
            wraplength=220,
            justify="left",
        ).grid(
            row=2,
            column=0,
            sticky="w",
            padx=18,
            pady=(4, 17),
        )

        return card

    def _section_title(self, parent, text, row):
        ctk.CTkLabel(
            parent,
            text=text,
            font=("Segoe UI", 17, "bold"),
            text_color=TEXT_PRIMARY,
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=8,
            pady=(22, 8),
        )

    def _create_panel(self, parent, row, column=0, columnspan=1):
        panel = ctk.CTkFrame(
            parent,
            fg_color=SURFACE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER,
        )

        panel.grid(
            row=row,
            column=column,
            columnspan=columnspan,
            sticky="ew",
            padx=8,
            pady=7,
        )

        return panel

    # =====================================================
    # REFRESH AND ANALYSIS
    # =====================================================

    def refresh_health(self):
        for widget in self.content.winfo_children():
            widget.destroy()

        try:
            entries = get_all_password_entries()

            total = len(entries)

            strong_entries = []
            moderate_entries = []
            weak_entries = []

            for entry in entries:
                result = analyze_password(entry["password"])

                item = {
                    "id": entry["id"],
                    "title": entry["title"],
                    "score": result["score"],
                    "strength": result["strength"],
                    "suggestions": result["suggestions"],
                }

                score = result["score"]

                if score < 50:
                    weak_entries.append(item)

                elif score < 70:
                    moderate_entries.append(item)

                else:
                    strong_entries.append(item)

            reused_groups = get_reused_password_groups(entries)

            strong_count = len(strong_entries)
            moderate_count = len(moderate_entries)
            weak_count = len(weak_entries)

            health_percentage = (
                round((strong_count / total) * 100)
                if total else 0
            )

            self._render_health(
                total=total,
                strong_count=strong_count,
                moderate_count=moderate_count,
                weak_count=weak_count,
                health_percentage=health_percentage,
                weak_entries=weak_entries,
                moderate_entries=moderate_entries,
                reused_groups=reused_groups,
            )

        except Exception as error:
            ctk.CTkLabel(
                self.content,
                text=f"Unable to load security health.\n\n{error}",
                text_color=DANGER,
                font=("Segoe UI", 13),
            ).grid(
                row=0,
                column=0,
                padx=20,
                pady=30,
            )

    # =====================================================
    # RENDER HEALTH DASHBOARD
    # =====================================================

    def _render_health(
        self,
        total,
        strong_count,
        moderate_count,
        weak_count,
        health_percentage,
        weak_entries,
        moderate_entries,
        reused_groups,
    ):

        # -------------------------------------------------
        # OVERVIEW CARDS
        # -------------------------------------------------

        overview = ctk.CTkFrame(
            self.content,
            fg_color="transparent",
        )
        overview.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
        )

        for index in range(4):
            overview.grid_columnconfigure(index, weight=1)

        self._create_card(
            overview,
            0,
            0,
            "Vault Entries",
            total,
            "Total saved credentials",
            SECONDARY_COLOR,
        )

        self._create_card(
            overview,
            0,
            1,
            "Strong",
            strong_count,
            "Score of 70 or above",
            SUCCESS,
        )

        self._create_card(
            overview,
            0,
            2,
            "Moderate",
            moderate_count,
            "Score between 50 and 69",
            WARNING,
        )

        self._create_card(
            overview,
            0,
            3,
            "Weak",
            weak_count,
            "Score below 50",
            DANGER,
        )

        # -------------------------------------------------
        # OVERALL HEALTH
        # -------------------------------------------------

        self._section_title(
            self.content,
            "Overall Vault Health",
            1,
        )

        health_panel = self._create_panel(
            self.content,
            2,
            columnspan=2,
        )

        health_panel.grid_columnconfigure(0, weight=1)

        health_header = ctk.CTkFrame(
            health_panel,
            fg_color="transparent",
        )
        health_header.pack(
            fill="x",
            padx=22,
            pady=(20, 8),
        )

        health_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            health_header,
            text="Security score",
            font=("Segoe UI", 14, "bold"),
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, sticky="w")

        score_color = (
            SECONDARY_COLOR if total == 0
            else SUCCESS if health_percentage >= 80
            else WARNING if health_percentage >= 50
            else DANGER
        )

        ctk.CTkLabel(
            health_header,
            text="—" if total == 0 else f"{health_percentage}%",
            font=("Segoe UI", 27, "bold"),
            text_color=score_color,
        ).grid(row=0, column=1, sticky="e")

        progress = ctk.CTkProgressBar(
            health_panel,
            height=12,
            corner_radius=8,
            fg_color=BACKGROUND,
            progress_color=score_color,
        )
        progress.pack(
            fill="x",
            padx=22,
            pady=(5, 8),
        )

        progress.set(health_percentage / 100)

        if total == 0:
            health_message = "Your vault is empty. Add credentials to begin."
        elif health_percentage >= 80:
            health_message = "Your vault has a strong overall password profile."
        elif health_percentage >= 50:
            health_message = "Some credentials could use improvement."
        else:
            health_message = "Several credentials need your attention."

        ctk.CTkLabel(
            health_panel,
            text=health_message,
            font=("Segoe UI", 11),
            text_color=TEXT_SECONDARY,
        ).pack(
            anchor="w",
            padx=22,
            pady=(3, 20),
        )

        # -------------------------------------------------
        # PASSWORD DISTRIBUTION
        # -------------------------------------------------

        self._section_title(
            self.content,
            "Password Distribution",
            3,
        )

        distribution = self._create_panel(
            self.content,
            4,
            columnspan=2,
        )

        distribution.grid_columnconfigure(0, weight=1)

        self._distribution_row(
            distribution,
            "Strong / Very Strong",
            strong_count,
            total,
            SUCCESS,
            0,
        )

        self._distribution_row(
            distribution,
            "Moderate",
            moderate_count,
            total,
            WARNING,
            1,
        )

        self._distribution_row(
            distribution,
            "Weak / Very Weak",
            weak_count,
            total,
            DANGER,
            2,
        )

        # -------------------------------------------------
        # REUSED PASSWORDS
        # -------------------------------------------------

        self._section_title(
            self.content,
            "Reused Passwords",
            5,
        )

        reused_panel = self._create_panel(
            self.content,
            6,
            columnspan=2,
        )

        if not reused_groups:
            ctk.CTkLabel(
                reused_panel,
                text="✓  No reused passwords detected.",
                font=("Segoe UI", 13, "bold"),
                text_color=SUCCESS,
            ).pack(
                anchor="w",
                padx=20,
                pady=20,
            )

        else:
            ctk.CTkLabel(
                reused_panel,
                text=(
                    f"{len(reused_groups)} reused password group(s) detected. "
                    "Consider using a unique password for each account."
                ),
                font=("Segoe UI", 12),
                text_color=WARNING,
                wraplength=750,
                justify="left",
            ).pack(
                anchor="w",
                padx=20,
                pady=(17, 10),
            )

            for index, group in enumerate(reused_groups, start=1):
                group_frame = ctk.CTkFrame(
                    reused_panel,
                    fg_color=BACKGROUND,
                    corner_radius=10,
                )
                group_frame.pack(
                    fill="x",
                    padx=15,
                    pady=6,
                )

                ctk.CTkLabel(
                    group_frame,
                    text=f"GROUP {index}  •  {group['count']} ACCOUNTS",
                    font=("Segoe UI", 10, "bold"),
                    text_color=DANGER,
                ).pack(
                    anchor="w",
                    padx=13,
                    pady=(10, 5),
                )

                for item in group["entries"]:
                    ctk.CTkLabel(
                        group_frame,
                        text=f"•  {item['title']}",
                        font=("Segoe UI", 11),
                        text_color=TEXT_PRIMARY,
                    ).pack(
                        anchor="w",
                        padx=18,
                        pady=2,
                    )

                ctk.CTkLabel(
                    group_frame,
                    text="Saved password values are never displayed here.",
                    font=("Segoe UI", 9),
                    text_color=TEXT_SECONDARY,
                ).pack(
                    anchor="w",
                    padx=13,
                    pady=(5, 10),
                )

            ctk.CTkLabel(
                reused_panel,
                text="VaultX does not display the reused password itself.",
                font=("Segoe UI", 10),
                text_color=TEXT_SECONDARY,
            ).pack(
                anchor="w",
                padx=20,
                pady=(8, 15),
            )

        # -------------------------------------------------
        # WEAK PASSWORDS
        # -------------------------------------------------

        self._section_title(
            self.content,
            "Credentials That Need Attention",
            7,
        )

        weak_panel = self._create_panel(
            self.content,
            8,
            columnspan=2,
        )

        if not weak_entries and not moderate_entries:
            ctk.CTkLabel(
                weak_panel,
                text="✓  No weak or moderate credentials found.",
                font=("Segoe UI", 13, "bold"),
                text_color=SUCCESS,
            ).pack(
                anchor="w",
                padx=20,
                pady=20,
            )

        else:
            attention_entries = weak_entries + moderate_entries

            attention_entries.sort(
                key=lambda item: item["score"]
            )

            for item in attention_entries:
                self._credential_recommendation(
                    weak_panel,
                    item,
                )

        # -------------------------------------------------
        # FOOTER
        # -------------------------------------------------

        ctk.CTkLabel(
            self.content,
            text=(
                "VaultX Security Health uses local password-strength "
                "heuristics. It does not check external breach databases."
            ),
            font=("Segoe UI", 10),
            text_color=TEXT_SECONDARY,
            wraplength=850,
            justify="left",
        ).grid(
            row=9,
            column=0,
            columnspan=2,
            sticky="w",
            padx=12,
            pady=(20, 10),
        )

    # =====================================================
    # DISTRIBUTION ROW
    # =====================================================

    def _distribution_row(
        self,
        parent,
        title,
        count,
        total,
        color,
        row,
    ):

        frame = ctk.CTkFrame(
            parent,
            fg_color="transparent",
        )
        frame.pack(
            fill="x",
            padx=20,
            pady=10,
        )

        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            frame,
            text=title,
            font=("Segoe UI", 12),
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, sticky="w")

        percentage = round((count / total) * 100) if total else 0

        ctk.CTkLabel(
            frame,
            text=f"{count}  ({percentage}%)",
            font=("Segoe UI", 11, "bold"),
            text_color=color,
        ).grid(row=0, column=1, sticky="e")

        bar = ctk.CTkProgressBar(
            frame,
            height=8,
            fg_color=BACKGROUND,
            progress_color=color,
        )
        bar.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(8, 0),
        )

        bar.set(count / total if total else 0)

    # =====================================================
    # CREDENTIAL RECOMMENDATIONS
    # =====================================================

    def _credential_recommendation(self, parent, item):

        score = item["score"]

        color = DANGER if score < 50 else WARNING

        card = ctk.CTkFrame(
            parent,
            fg_color=BACKGROUND,
            corner_radius=11,
        )
        card.pack(
            fill="x",
            padx=15,
            pady=7,
        )

        header = ctk.CTkFrame(
            card,
            fg_color="transparent",
        )
        header.pack(
            fill="x",
            padx=14,
            pady=(12, 5),
        )

        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text=item["title"],
            font=("Segoe UI", 13, "bold"),
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header,
            text=f"{item['strength']}  •  {score}/100",
            font=("Segoe UI", 10, "bold"),
            text_color=color,
        ).grid(row=0, column=1, sticky="e")

        suggestions = item["suggestions"]

        if suggestions:
            for suggestion in suggestions[:4]:
                ctk.CTkLabel(
                    card,
                    text=f"•  {suggestion}",
                    font=("Segoe UI", 10),
                    text_color=TEXT_SECONDARY,
                    wraplength=750,
                    justify="left",
                ).pack(
                    anchor="w",
                    padx=17,
                    pady=2,
                )
        else:
            ctk.CTkLabel(
                card,
                text="No additional recommendations.",
                font=("Segoe UI", 10),
                text_color=TEXT_SECONDARY,
            ).pack(
                anchor="w",
                padx=17,
                pady=2,
            )

        ctk.CTkLabel(
            card,
            text="Open My Passwords to update this credential.",
            font=("Segoe UI", 9),
            text_color=SECONDARY_COLOR,
        ).pack(
            anchor="w",
            padx=17,
            pady=(5, 12),
        )
