
import customtkinter as ctk
from tkinter import messagebox

from config import (
    BACKGROUND,
    SURFACE,
    CARD,
    PRIMARY_COLOR,
    SECONDARY_COLOR,
    SUCCESS,
    WARNING,
    DANGER,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    BORDER,
)

from ui.theme import FONT_FAMILY
from utils.clipboard_manager import copy_to_clipboard

from security.password_generator import generate_password
from security.password_analyzer import analyze_password

from services.vault_service import add_password_entry


class GeneratorPage(ctk.CTkFrame):

    def __init__(self, parent, navigate=None):

        super().__init__(
            parent,
            fg_color=BACKGROUND,
            corner_radius=0,
        )

        self.navigate = navigate
        self.generated_password = ""

        self.length = 20

        self.uppercase_var = ctk.BooleanVar(value=True)
        self.lowercase_var = ctk.BooleanVar(value=True)
        self.numbers_var = ctk.BooleanVar(value=True)
        self.symbols_var = ctk.BooleanVar(value=True)

        self._build_ui()
        self.generate_new_password()

    # =====================================================
    # MAIN UI
    # =====================================================

    def _build_ui(self):

        self.grid_columnconfigure(0, weight=1)

        # HEADER

        header = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=35,
            pady=(32, 20),
        )

        ctk.CTkLabel(
            header,
            text="Password Generator",
            font=(FONT_FAMILY, 29, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Create strong, random passwords for your digital accounts.",
            font=(FONT_FAMILY, 12),
            text_color=TEXT_SECONDARY,
        ).pack(
            anchor="w",
            pady=(6, 0),
        )

        # MAIN CONTENT

        content = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        content.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=35,
            pady=(0, 25),
        )

        content.grid_columnconfigure(0, weight=1)

        # -------------------------------------------------
        # OUTPUT CARD
        # -------------------------------------------------

        output_card = ctk.CTkFrame(
            content,
            fg_color=SURFACE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER,
        )

        output_card.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 18),
        )

        output_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            output_card,
            text="YOUR GENERATED PASSWORD",
            font=(FONT_FAMILY, 10, "bold"),
            text_color=SECONDARY_COLOR,
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=22,
            pady=(22, 10),
        )

        self.password_entry = ctk.CTkEntry(
            output_card,
            height=58,
            corner_radius=10,
            fg_color=BACKGROUND,
            border_color=BORDER,
            text_color=TEXT_PRIMARY,
            font=("Consolas", 16, "bold"),
        )

        self.password_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=22,
            pady=(0, 12),
        )

        # Output actions

        output_actions = ctk.CTkFrame(
            output_card,
            fg_color="transparent",
        )

        output_actions.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=22,
            pady=(0, 20),
        )

        self.generate_button = ctk.CTkButton(
            output_actions,
            text="↻  Generate",
            height=40,
            corner_radius=9,
            fg_color=PRIMARY_COLOR,
            hover_color="#652BC2",
            font=(FONT_FAMILY, 12, "bold"),
            command=self.generate_new_password,
        )

        self.generate_button.pack(
            side="left",
            expand=True,
            fill="x",
            padx=(0, 7),
        )

        ctk.CTkButton(
            output_actions,
            text="Copy",
            width=90,
            height=40,
            corner_radius=9,
            fg_color="#252552",
            hover_color=SECONDARY_COLOR,
            text_color=TEXT_PRIMARY,
            font=(FONT_FAMILY, 12, "bold"),
            command=self.copy_password,
        ).pack(
            side="left",
            padx=7,
        )

        ctk.CTkButton(
            output_actions,
            text="Save to Vault",
            width=125,
            height=40,
            corner_radius=9,
            fg_color="#174638",
            hover_color=SUCCESS,
            text_color=TEXT_PRIMARY,
            font=(FONT_FAMILY, 11, "bold"),
            command=self.open_save_dialog,
        ).pack(
            side="left",
            padx=(7, 0),
        )

        # -------------------------------------------------
        # STRENGTH CARD
        # -------------------------------------------------

        strength_card = ctk.CTkFrame(
            content,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
        )

        strength_card.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 18),
        )

        strength_card.grid_columnconfigure(0, weight=1)

        strength_header = ctk.CTkFrame(
            strength_card,
            fg_color="transparent",
        )

        strength_header.pack(
            fill="x",
            padx=20,
            pady=(17, 8),
        )

        ctk.CTkLabel(
            strength_header,
            text="PASSWORD STRENGTH",
            font=(FONT_FAMILY, 10, "bold"),
            text_color=TEXT_SECONDARY,
        ).pack(side="left")

        self.strength_label = ctk.CTkLabel(
            strength_header,
            text="--",
            font=(FONT_FAMILY, 12, "bold"),
            text_color=SUCCESS,
        )

        self.strength_label.pack(side="right")

        self.strength_bar = ctk.CTkProgressBar(
            strength_card,
            height=9,
            corner_radius=8,
            fg_color=BACKGROUND,
            progress_color=SUCCESS,
        )

        self.strength_bar.pack(
            fill="x",
            padx=20,
            pady=(5, 12),
        )

        self.strength_bar.set(0)

        self.analysis_label = ctk.CTkLabel(
            strength_card,
            text="Generate a password to analyze its strength.",
            font=(FONT_FAMILY, 11),
            text_color=TEXT_SECONDARY,
        )

        self.analysis_label.pack(
            anchor="w",
            padx=20,
            pady=(0, 17),
        )

        # -------------------------------------------------
        # SETTINGS CARD
        # -------------------------------------------------

        settings_card = ctk.CTkFrame(
            content,
            fg_color=SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
        )

        settings_card.grid(
            row=2,
            column=0,
            sticky="ew",
        )

        settings_card.grid_columnconfigure(
            (0, 1),
            weight=1,
        )

        ctk.CTkLabel(
            settings_card,
            text="CUSTOMIZE YOUR PASSWORD",
            font=(FONT_FAMILY, 10, "bold"),
            text_color=SECONDARY_COLOR,
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=22,
            pady=(20, 15),
        )

        # Length

        length_header = ctk.CTkFrame(
            settings_card,
            fg_color="transparent",
        )

        length_header.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=22,
        )

        ctk.CTkLabel(
            length_header,
            text="Password Length",
            font=(FONT_FAMILY, 12, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(side="left")

        self.length_label = ctk.CTkLabel(
            length_header,
            text=str(self.length),
            font=(FONT_FAMILY, 13, "bold"),
            text_color=SECONDARY_COLOR,
        )

        self.length_label.pack(side="right")

        self.length_slider = ctk.CTkSlider(
            settings_card,
            from_=8,
            to=128,
            number_of_steps=120,
            height=18,
            progress_color=PRIMARY_COLOR,
            button_color=SECONDARY_COLOR,
            button_hover_color=PRIMARY_COLOR,
            command=self._on_length_change,
        )

        self.length_slider.set(self.length)

        self.length_slider.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=22,
            pady=(12, 22),
        )

        # Character options

        ctk.CTkLabel(
            settings_card,
            text="CHARACTER OPTIONS",
            font=(FONT_FAMILY, 10, "bold"),
            text_color=TEXT_SECONDARY,
        ).grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="w",
            padx=22,
            pady=(0, 12),
        )

        self._create_option(
            settings_card,
            "Uppercase letters (A–Z)",
            self.uppercase_var,
            4,
            0,
        )

        self._create_option(
            settings_card,
            "Lowercase letters (a–z)",
            self.lowercase_var,
            4,
            1,
        )

        self._create_option(
            settings_card,
            "Numbers (0–9)",
            self.numbers_var,
            5,
            0,
        )

        self._create_option(
            settings_card,
            "Symbols (!@#$...)",
            self.symbols_var,
            5,
            1,
        )

        ctk.CTkLabel(
            settings_card,
            text="At least one character category must be selected.",
            font=(FONT_FAMILY, 10),
            text_color=TEXT_SECONDARY,
        ).grid(
            row=6,
            column=0,
            columnspan=2,
            sticky="w",
            padx=22,
            pady=(15, 20),
        )

    # =====================================================
    # OPTION CHECKBOX
    # =====================================================

    def _create_option(self, parent, text, variable, row, column):

        checkbox = ctk.CTkCheckBox(
            parent,
            text=text,
            variable=variable,
            font=(FONT_FAMILY, 11),
            text_color=TEXT_PRIMARY,
            fg_color=PRIMARY_COLOR,
            hover_color=PRIMARY_COLOR,
            border_color=BORDER,
            command=self.generate_new_password,
        )

        checkbox.grid(
            row=row,
            column=column,
            sticky="w",
            padx=22,
            pady=8,
        )

    # =====================================================
    # LENGTH
    # =====================================================

    def _on_length_change(self, value):

        self.length = int(round(value))

        self.length_label.configure(
            text=str(self.length),
        )

    # =====================================================
    # GENERATE
    # =====================================================

    def generate_new_password(self):

        try:

            password = generate_password(
                length=self.length,
                include_uppercase=self.uppercase_var.get(),
                include_lowercase=self.lowercase_var.get(),
                include_numbers=self.numbers_var.get(),
                include_symbols=self.symbols_var.get(),
            )

            self.generated_password = password

            self.password_entry.delete(0, "end")
            self.password_entry.insert(0, password)

            self._analyze_generated_password(password)

        except (ValueError, TypeError) as error:

            self.generated_password = ""

            self.password_entry.delete(0, "end")

            self.strength_label.configure(
                text="Unavailable",
                text_color=DANGER,
            )

            self.strength_bar.set(0)

            self.analysis_label.configure(
                text=str(error),
            )

    # =====================================================
    # STRENGTH ANALYSIS
    # =====================================================

    def _analyze_generated_password(self, password):

        report = analyze_password(password)

        strength = report["strength"]
        score = report["score"]

        score = max(
            0,
            min(100, score),
        )

        self.strength_bar.set(score / 100)

        strength_colors = {
            "Very Weak": DANGER,
            "Weak": DANGER,
            "Moderate": WARNING,
            "Strong": SUCCESS,
        }

        color = strength_colors.get(
            strength,
            SECONDARY_COLOR,
        )

        self.strength_label.configure(
            text=strength,
            text_color=color,
        )

        self.strength_bar.configure(
            progress_color=color,
        )

        self.analysis_label.configure(
            text=f"Estimated strength score: {score}/100",
        )

    # =====================================================
    # COPY
    # =====================================================

    def copy_password(self):

        if not self.generated_password:
            messagebox.showwarning(
                "No Password",
                "Generate a password first.",
                parent=self,
            )
            return

        try:

            copy_to_clipboard(self.winfo_toplevel(), self.generated_password)

            messagebox.showinfo(
                "Copied",
                "Generated password copied. It will be cleared automatically after 30 seconds if unchanged.",
                parent=self,
            )

        except Exception as error:

            messagebox.showerror(
                "Clipboard Error",
                str(error),
                parent=self,
            )

    # =====================================================
    # SAVE TO VAULT
    # =====================================================

    def open_save_dialog(self):

        if not self.generated_password:
            messagebox.showwarning(
                "No Password",
                "Generate a password first.",
                parent=self,
            )
            return

        dialog = ctk.CTkToplevel(self)

        dialog.title("Save to Vault")
        dialog.geometry("440x450")
        dialog.resizable(False, False)
        dialog.configure(fg_color=BACKGROUND)

        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        dialog.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            dialog,
            text="Save to Your Vault",
            font=(FONT_FAMILY, 23, "bold"),
            text_color=TEXT_PRIMARY,
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=25,
            pady=(25, 5),
        )

        ctk.CTkLabel(
            dialog,
            text="Add a title and optional account details.",
            font=(FONT_FAMILY, 11),
            text_color=TEXT_SECONDARY,
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=25,
            pady=(0, 20),
        )

        fields = {}

        field_details = [
            ("Title *", "title", "e.g. Google Account"),
            ("Website", "website", "https://example.com"),
            ("Username / Email", "username", "Enter username"),
            ("Category", "category", "General"),
        ]

        for index, (label, key, placeholder) in enumerate(field_details):

            row = index * 2 + 2

            ctk.CTkLabel(
                dialog,
                text=label,
                font=(FONT_FAMILY, 11, "bold"),
                text_color=TEXT_PRIMARY,
            ).grid(
                row=row,
                column=0,
                sticky="w",
                padx=25,
                pady=(8, 4),
            )

            field = ctk.CTkEntry(
                dialog,
                height=38,
                corner_radius=8,
                fg_color=SURFACE,
                border_color=BORDER,
                text_color=TEXT_PRIMARY,
                placeholder_text=placeholder,
                font=(FONT_FAMILY, 11),
            )

            field.grid(
                row=row + 1,
                column=0,
                sticky="ew",
                padx=25,
            )

            if key == "category":
                field.insert(0, "General")

            fields[key] = field

        def save():

            title = fields["title"].get().strip()

            if not title:

                messagebox.showwarning(
                    "Required Field",
                    "Please enter a title.",
                    parent=dialog,
                )
                return

            try:

                add_password_entry(
                    title=title,
                    website=fields["website"].get().strip(),
                    username=fields["username"].get().strip(),
                    password=self.generated_password,
                    category=fields["category"].get().strip(),
                    notes="",
                )

                dialog.destroy()

                messagebox.showinfo(
                    "Saved Successfully",
                    "Your generated password has been saved to your encrypted vault.",
                    parent=self,
                )

            except (ValueError, TypeError) as error:

                messagebox.showwarning(
                    "Invalid Information",
                    str(error),
                    parent=dialog,
                )

            except Exception as error:

                messagebox.showerror(
                    "Unable to Save",
                    str(error),
                    parent=dialog,
                )

        buttons = ctk.CTkFrame(
            dialog,
            fg_color="transparent",
        )

        buttons.grid(
            row=10,
            column=0,
            sticky="ew",
            padx=25,
            pady=22,
        )

        buttons.grid_columnconfigure(0, weight=1)
        buttons.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            buttons,
            text="Cancel",
            height=40,
            fg_color="#252552",
            hover_color="#30305A",
            command=dialog.destroy,
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 6),
        )

        ctk.CTkButton(
            buttons,
            text="Save Credential",
            height=40,
            fg_color=PRIMARY_COLOR,
            hover_color="#652BC2",
            command=save,
        ).grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(6, 0),
        )
