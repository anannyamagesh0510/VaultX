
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

from services.vault_service import (
    get_all_password_entries,
    search_password_entries,
    get_all_categories,
    add_password_entry,
    update_password_entry,
    delete_password_entry,
)


class PasswordsPage(ctk.CTkFrame):

    def __init__(self, parent, navigate=None):

        super().__init__(
            parent,
            fg_color=BACKGROUND,
            corner_radius=0,
        )

        self.navigate = navigate
        self.entries = []
        self.visible_passwords = set()

        self.search_value = ""
        self.category_value = "All Categories"

        self._build_ui()
        self.refresh_entries()

    # =====================================================
    # MAIN UI
    # =====================================================

    def _build_ui(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # HEADER

        header = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=32,
            pady=(30, 15),
        )

        header.grid_columnconfigure(0, weight=1)

        title_section = ctk.CTkFrame(
            header,
            fg_color="transparent",
        )

        title_section.grid(
            row=0,
            column=0,
            sticky="w",
        )

        ctk.CTkLabel(
            title_section,
            text="My Passwords",
            font=(FONT_FAMILY, 29, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_section,
            text="Manage all your credentials in one secure place.",
            font=(FONT_FAMILY, 12),
            text_color=TEXT_SECONDARY,
        ).pack(
            anchor="w",
            pady=(5, 0),
        )

        self.add_button = ctk.CTkButton(
            header,
            text="+  Add Password",
            width=155,
            height=42,
            corner_radius=10,
            fg_color=PRIMARY_COLOR,
            hover_color="#652BC2",
            text_color=TEXT_PRIMARY,
            font=(FONT_FAMILY, 12, "bold"),
            command=lambda: self.open_entry_form(),
        )

        self.add_button.grid(
            row=0,
            column=1,
            sticky="e",
            padx=(15, 0),
        )

        # -------------------------------------------------
        # SEARCH AND FILTER BAR
        # -------------------------------------------------

        toolbar = ctk.CTkFrame(
            self,
            fg_color=SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
        )

        toolbar.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=32,
            pady=(5, 18),
        )

        toolbar.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            toolbar,
            placeholder_text="Search title, website, username or notes...",
            height=42,
            corner_radius=9,
            fg_color=BACKGROUND,
            border_color=BORDER,
            text_color=TEXT_PRIMARY,
            placeholder_text_color=TEXT_SECONDARY,
            font=(FONT_FAMILY, 12),
        )

        self.search_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(14, 10),
            pady=13,
        )

        self.search_entry.bind(
            "<KeyRelease>",
            self._on_search,
        )

        self.category_menu = ctk.CTkOptionMenu(
            toolbar,
            values=["All Categories"],
            width=165,
            height=42,
            corner_radius=9,
            fg_color=BACKGROUND,
            button_color=PRIMARY_COLOR,
            button_hover_color="#652BC2",
            dropdown_fg_color=SURFACE,
            text_color=TEXT_PRIMARY,
            font=(FONT_FAMILY, 11),
            command=self._on_category_change,
        )

        self.category_menu.grid(
            row=0,
            column=1,
            padx=(0, 14),
            pady=13,
        )

        # -------------------------------------------------
        # RESULTS HEADER
        # -------------------------------------------------

        results_header = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        results_header.grid(
            row=2,
            column=0,
            sticky="new",
            padx=32,
            pady=(0, 10),
        )

        results_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            results_header,
            text="SAVED CREDENTIALS",
            font=(FONT_FAMILY, 10, "bold"),
            text_color=SECONDARY_COLOR,
        ).grid(
            row=0,
            column=0,
            sticky="w",
        )

        self.count_label = ctk.CTkLabel(
            results_header,
            text="0 entries",
            font=(FONT_FAMILY, 11),
            text_color=TEXT_SECONDARY,
        )

        self.count_label.grid(
            row=0,
            column=1,
            sticky="e",
        )

        # -------------------------------------------------
        # SCROLLABLE ENTRY AREA
        # -------------------------------------------------

        self.entries_container = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color=PRIMARY_COLOR,
            scrollbar_button_hover_color=SECONDARY_COLOR,
        )

        self.entries_container.grid(
            row=3,
            column=0,
            sticky="nsew",
            padx=32,
            pady=(0, 20),
        )

        self.entries_container.grid_columnconfigure(
            0,
            weight=1,
        )

    # =====================================================
    # REFRESH ENTRIES
    # =====================================================

    def refresh_entries(self):

        try:

            self.entries = get_all_password_entries()

            self._refresh_categories()
            self._render_entries()

        except Exception as error:

            messagebox.showerror(
                "Unable to Load Vault",
                str(error),
                parent=self,
            )

    # =====================================================
    # CATEGORY FILTER
    # =====================================================

    def _refresh_categories(self):

        categories = get_all_categories()

        values = ["All Categories"] + categories

        self.category_menu.configure(
            values=values,
        )

        if self.category_value not in values:
            self.category_value = "All Categories"

        self.category_menu.set(
            self.category_value,
        )

    def _on_category_change(self, value):

        self.category_value = value
        self._render_entries()

    # =====================================================
    # SEARCH
    # =====================================================

    def _on_search(self, event=None):

        self.search_value = self.search_entry.get().strip()

        self._render_entries()

    # =====================================================
    # FILTER ENTRIES
    # =====================================================

    def _get_filtered_entries(self):

        if self.search_value:

            filtered = search_password_entries(
                self.search_value,
            )

        else:

            filtered = self.entries

        if self.category_value != "All Categories":

            filtered = [
                entry
                for entry in filtered
                if entry["category"] == self.category_value
            ]

        return filtered

    # =====================================================
    # RENDER ENTRIES
    # =====================================================

    def _render_entries(self):

        for widget in self.entries_container.winfo_children():
            widget.destroy()

        filtered_entries = self._get_filtered_entries()

        count = len(filtered_entries)

        self.count_label.configure(
            text=f"{count} {'entry' if count == 1 else 'entries'}",
        )

        if not filtered_entries:

            self._show_empty_state()
            return

        for index, entry in enumerate(filtered_entries):

            self._create_entry_card(
                entry,
                index,
            )

    # =====================================================
    # EMPTY STATE
    # =====================================================

    def _show_empty_state(self):

        empty_frame = ctk.CTkFrame(
            self.entries_container,
            fg_color=SURFACE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER,
        )

        empty_frame.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=5,
            pady=20,
        )

        ctk.CTkLabel(
            empty_frame,
            text="◈",
            font=(FONT_FAMILY, 38),
            text_color=SECONDARY_COLOR,
        ).pack(pady=(30, 8))

        if self.search_value or self.category_value != "All Categories":

            heading = "No matching passwords"
            description = "Try changing your search or category filter."

        else:

            heading = "Your vault is empty"
            description = "Add your first password to get started."

        ctk.CTkLabel(
            empty_frame,
            text=heading,
            font=(FONT_FAMILY, 19, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(pady=5)

        ctk.CTkLabel(
            empty_frame,
            text=description,
            font=(FONT_FAMILY, 12),
            text_color=TEXT_SECONDARY,
        ).pack(pady=(0, 30))

    # =====================================================
    # ENTRY CARD
    # =====================================================

    def _create_entry_card(self, entry, index):

        entry_id = entry["id"]

        card = ctk.CTkFrame(
            self.entries_container,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
        )

        card.grid(
            row=index,
            column=0,
            sticky="ew",
            padx=4,
            pady=7,
        )

        card.grid_columnconfigure(0, weight=1)

        # -------------------------------------------------
        # TOP SECTION
        # -------------------------------------------------

        top = ctk.CTkFrame(
            card,
            fg_color="transparent",
        )

        top.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=18,
            pady=(16, 8),
        )

        top.grid_columnconfigure(1, weight=1)

        icon = ctk.CTkLabel(
            top,
            text="◈",
            width=42,
            height=42,
            corner_radius=10,
            fg_color="#252552",
            text_color=SECONDARY_COLOR,
            font=(FONT_FAMILY, 21, "bold"),
        )

        icon.grid(
            row=0,
            column=0,
            rowspan=2,
            padx=(0, 13),
        )

        ctk.CTkLabel(
            top,
            text=entry["title"],
            font=(FONT_FAMILY, 15, "bold"),
            text_color=TEXT_PRIMARY,
        ).grid(
            row=0,
            column=1,
            sticky="w",
        )

        ctk.CTkLabel(
            top,
            text=entry["website"] or entry["category"],
            font=(FONT_FAMILY, 11),
            text_color=TEXT_SECONDARY,
        ).grid(
            row=1,
            column=1,
            sticky="w",
            pady=(3, 0),
        )

        category_badge = ctk.CTkLabel(
            top,
            text=entry["category"],
            font=(FONT_FAMILY, 10, "bold"),
            text_color=SECONDARY_COLOR,
            fg_color="#222249",
            corner_radius=7,
            padx=10,
            pady=5,
        )

        category_badge.grid(
            row=0,
            column=2,
            rowspan=2,
            padx=(10, 0),
        )

        # -------------------------------------------------
        # CREDENTIAL DETAILS
        # -------------------------------------------------

        details = ctk.CTkFrame(
            card,
            fg_color=BACKGROUND,
            corner_radius=10,
        )

        details.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=18,
            pady=8,
        )

        details.grid_columnconfigure(1, weight=1)

        # Username

        ctk.CTkLabel(
            details,
            text="USERNAME",
            font=(FONT_FAMILY, 9, "bold"),
            text_color=TEXT_SECONDARY,
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=12,
            pady=(11, 5),
        )

        ctk.CTkLabel(
            details,
            text=entry["username"] or "Not provided",
            font=(FONT_FAMILY, 11),
            text_color=TEXT_PRIMARY,
        ).grid(
            row=0,
            column=1,
            sticky="w",
            padx=8,
            pady=(11, 5),
        )

        username_copy = ctk.CTkButton(
            details,
            text="Copy",
            width=55,
            height=26,
            corner_radius=7,
            fg_color="#252552",
            hover_color=PRIMARY_COLOR,
            font=(FONT_FAMILY, 10),
            command=lambda value=entry["username"]: self._copy_to_clipboard(
                value,
                "Username",
            ),
        )

        username_copy.grid(
            row=0,
            column=2,
            padx=10,
            pady=(8, 3),
        )

        # Password

        ctk.CTkLabel(
            details,
            text="PASSWORD",
            font=(FONT_FAMILY, 9, "bold"),
            text_color=TEXT_SECONDARY,
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=12,
            pady=(5, 11),
        )

        password_visible = entry_id in self.visible_passwords

        password_text = (
            entry["password"]
            if password_visible
            else "•" * min(len(entry["password"]), 20)
        )

        password_label = ctk.CTkLabel(
            details,
            text=password_text,
            font=(FONT_FAMILY, 11),
            text_color=TEXT_PRIMARY,
        )

        password_label.grid(
            row=1,
            column=1,
            sticky="w",
            padx=8,
            pady=(5, 11),
        )

        password_actions = ctk.CTkFrame(
            details,
            fg_color="transparent",
        )

        password_actions.grid(
            row=1,
            column=2,
            padx=8,
            pady=(3, 8),
        )

        ctk.CTkButton(
            password_actions,
            text="Hide" if password_visible else "Show",
            width=48,
            height=26,
            corner_radius=7,
            fg_color="#252552",
            hover_color=PRIMARY_COLOR,
            font=(FONT_FAMILY, 10),
            command=lambda e=entry: self._toggle_password(e),
        ).pack(
            side="left",
            padx=2,
        )

        ctk.CTkButton(
            password_actions,
            text="Copy",
            width=48,
            height=26,
            corner_radius=7,
            fg_color="#252552",
            hover_color=PRIMARY_COLOR,
            font=(FONT_FAMILY, 10),
            command=lambda value=entry["password"]: self._copy_to_clipboard(
                value,
                "Password",
            ),
        ).pack(
            side="left",
            padx=2,
        )

        # -------------------------------------------------
        # NOTES
        # -------------------------------------------------

        if entry["notes"]:

            ctk.CTkLabel(
                card,
                text=f"NOTE   {entry['notes']}",
                font=(FONT_FAMILY, 10),
                text_color=TEXT_SECONDARY,
                anchor="w",
                justify="left",
                wraplength=650,
            ).grid(
                row=2,
                column=0,
                sticky="ew",
                padx=20,
                pady=(3, 8),
            )

        # -------------------------------------------------
        # BOTTOM ACTIONS
        # -------------------------------------------------

        actions = ctk.CTkFrame(
            card,
            fg_color="transparent",
        )

        actions.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=18,
            pady=(5, 14),
        )

        ctk.CTkButton(
            actions,
            text="Edit",
            width=75,
            height=30,
            corner_radius=8,
            fg_color="#252552",
            hover_color=PRIMARY_COLOR,
            font=(FONT_FAMILY, 10, "bold"),
            command=lambda e=entry: self.open_entry_form(e),
        ).pack(
            side="left",
            padx=(0, 8),
        )

        ctk.CTkButton(
            actions,
            text="Delete",
            width=75,
            height=30,
            corner_radius=8,
            fg_color="#3B1D36",
            hover_color=DANGER,
            text_color="#FFB4C4",
            font=(FONT_FAMILY, 10, "bold"),
            command=lambda eid=entry_id: self._delete_entry(eid),
        ).pack(
            side="left",
        )

    # =====================================================
    # SHOW / HIDE PASSWORD
    # =====================================================

    def _toggle_password(self, entry):

        entry_id = entry["id"]

        if entry_id in self.visible_passwords:
            self.visible_passwords.remove(entry_id)

        else:
            self.visible_passwords.add(entry_id)

        self._render_entries()

    # =====================================================
    # CLIPBOARD
    # =====================================================

    def _copy_to_clipboard(self, value, label):

        if not value:
            messagebox.showinfo(
                "Nothing to Copy",
                f"No {label.lower()} is available.",
                parent=self,
            )
            return

        try:

            copy_to_clipboard(self.winfo_toplevel(), value)

            messagebox.showinfo(
                "Copied",
                f"{label} copied to clipboard. It will be cleared automatically after 30 seconds if unchanged.",
                parent=self,
            )

        except Exception as error:

            messagebox.showerror(
                "Clipboard Error",
                str(error),
                parent=self,
            )

    # =====================================================
    # ADD / EDIT FORM
    # =====================================================

    def open_entry_form(self, entry=None):

        editing = entry is not None

        dialog = ctk.CTkToplevel(self)

        dialog.title(
            "Edit Password" if editing else "Add Password"
        )

        dialog.geometry("540x700")
        dialog.resizable(False, False)

        dialog.configure(
            fg_color=BACKGROUND,
        )

        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        dialog.grid_columnconfigure(0, weight=1)

        # -------------------------------------------------
        # HEADER
        # -------------------------------------------------

        ctk.CTkLabel(
            dialog,
            text="Edit Credential" if editing else "New Credential",
            font=(FONT_FAMILY, 24, "bold"),
            text_color=TEXT_PRIMARY,
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=30,
            pady=(25, 5),
        )

        ctk.CTkLabel(
            dialog,
            text="Your information is encrypted before it is stored.",
            font=(FONT_FAMILY, 11),
            text_color=TEXT_SECONDARY,
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=30,
            pady=(0, 20),
        )

        # -------------------------------------------------
        # FORM CONTAINER
        # -------------------------------------------------

        form = ctk.CTkScrollableFrame(
            dialog,
            fg_color=SURFACE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
        )

        form.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=25,
            pady=(0, 15),
        )

        dialog.grid_rowconfigure(
            2,
            weight=1,
        )

        form.grid_columnconfigure(
            0,
            weight=1,
        )

        fields = {}

        def create_field(label, key, placeholder="", value="", show=None):

            row = len(fields) * 2

            ctk.CTkLabel(
                form,
                text=label,
                font=(FONT_FAMILY, 11, "bold"),
                text_color=TEXT_PRIMARY,
            ).grid(
                row=row,
                column=0,
                sticky="w",
                padx=20,
                pady=(14, 5),
            )

            field = ctk.CTkEntry(
                form,
                height=40,
                corner_radius=8,
                fg_color=BACKGROUND,
                border_color=BORDER,
                text_color=TEXT_PRIMARY,
                placeholder_text=placeholder,
                placeholder_text_color=TEXT_SECONDARY,
                font=(FONT_FAMILY, 11),
                show=show if show else "",
            )

            field.grid(
                row=row + 1,
                column=0,
                sticky="ew",
                padx=20,
                pady=(0, 5),
            )

            if value:
                field.insert(0, value)

            fields[key] = field

            return field

        create_field(
            "TITLE *",
            "title",
            "e.g. Google Account",
            entry["title"] if editing else "",
        )

        create_field(
            "WEBSITE",
            "website",
            "e.g. https://google.com",
            entry["website"] if editing else "",
        )

        create_field(
            "USERNAME / EMAIL",
            "username",
            "Enter your username",
            entry["username"] if editing else "",
        )

        password_field = create_field(
            "PASSWORD *",
            "password",
            "Enter your password",
            entry["password"] if editing else "",
            show="•",
        )

        # Password visibility toggle

        show_password = ctk.BooleanVar(value=False)

        def toggle_form_password():

            password_field.configure(
                show="" if show_password.get() else "•"
            )

        ctk.CTkCheckBox(
            form,
            text="Show password",
            variable=show_password,
            command=toggle_form_password,
            font=(FONT_FAMILY, 10),
            text_color=TEXT_SECONDARY,
            fg_color=PRIMARY_COLOR,
            hover_color=PRIMARY_COLOR,
        ).grid(
            row=9,
            column=0,
            sticky="w",
            padx=20,
            pady=(5, 10),
        )

        # Category

        ctk.CTkLabel(
            form,
            text="CATEGORY",
            font=(FONT_FAMILY, 11, "bold"),
            text_color=TEXT_PRIMARY,
        ).grid(
            row=10,
            column=0,
            sticky="w",
            padx=20,
            pady=(10, 5),
        )

        existing_categories = get_all_categories()

        category_values = sorted(
            set(existing_categories + ["General"]),
            key=str.casefold,
        )

        category_var = ctk.StringVar(
            value=entry["category"] if editing else "General"
        )

        category_menu = ctk.CTkOptionMenu(
            form,
            values=category_values,
            variable=category_var,
            height=40,
            fg_color=BACKGROUND,
            button_color=PRIMARY_COLOR,
            button_hover_color="#652BC2",
            dropdown_fg_color=SURFACE,
            font=(FONT_FAMILY, 11),
        )

        category_menu.grid(
            row=11,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 10),
        )

        # Notes

        ctk.CTkLabel(
            form,
            text="NOTES",
            font=(FONT_FAMILY, 11, "bold"),
            text_color=TEXT_PRIMARY,
        ).grid(
            row=12,
            column=0,
            sticky="w",
            padx=20,
            pady=(10, 5),
        )

        notes_box = ctk.CTkTextbox(
            form,
            height=90,
            corner_radius=8,
            fg_color=BACKGROUND,
            border_color=BORDER,
            border_width=1,
            text_color=TEXT_PRIMARY,
            font=(FONT_FAMILY, 11),
        )

        notes_box.grid(
            row=13,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 20),
        )

        if editing:
            notes_box.insert(
                "1.0",
                entry["notes"],
            )

        # -------------------------------------------------
        # SAVE FUNCTION
        # -------------------------------------------------

        def save_entry():

            title = fields["title"].get().strip()
            website = fields["website"].get().strip()
            username = fields["username"].get().strip()
            password = fields["password"].get()
            category = category_var.get().strip()
            notes = notes_box.get("1.0", "end-1c")

            if not title or not password:

                messagebox.showwarning(
                    "Required Fields",
                    "Title and password are required.",
                    parent=dialog,
                )
                return

            try:

                if editing:

                    result = update_password_entry(
                        entry_id=entry["id"],
                        title=title,
                        website=website,
                        username=username,
                        password=password,
                        notes=notes,
                        category=category,
                    )

                else:

                    result = add_password_entry(
                        title=title,
                        website=website,
                        username=username,
                        password=password,
                        notes=notes,
                        category=category,
                    )

                if result is None:

                    messagebox.showerror(
                        "Entry Not Found",
                        "This password entry could not be found.",
                        parent=dialog,
                    )
                    return

                dialog.destroy()

                self.refresh_entries()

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

        # -------------------------------------------------
        # FORM BUTTONS
        # -------------------------------------------------

        buttons = ctk.CTkFrame(
            dialog,
            fg_color="transparent",
        )

        buttons.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=25,
            pady=(0, 20),
        )

        buttons.grid_columnconfigure(
            (0, 1),
            weight=1,
        )

        ctk.CTkButton(
            buttons,
            text="Cancel",
            height=42,
            corner_radius=9,
            fg_color="#252552",
            hover_color="#30305A",
            font=(FONT_FAMILY, 12),
            command=dialog.destroy,
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 7),
        )

        ctk.CTkButton(
            buttons,
            text="Save Credential",
            height=42,
            corner_radius=9,
            fg_color=PRIMARY_COLOR,
            hover_color="#652BC2",
            font=(FONT_FAMILY, 12, "bold"),
            command=save_entry,
        ).grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(7, 0),
        )

        dialog.bind(
            "<Escape>",
            lambda event: dialog.destroy(),
        )

    # =====================================================
    # DELETE ENTRY
    # =====================================================

    def _delete_entry(self, entry_id):

        confirmed = messagebox.askyesno(
            "Delete Password",
            "Are you sure you want to delete this credential?\n\n"
            "This action cannot be undone.",
            icon="warning",
            parent=self,
        )

        if not confirmed:
            return

        try:

            deleted = delete_password_entry(entry_id)

            if deleted:

                self.visible_passwords.discard(entry_id)

                self.refresh_entries()

            else:

                messagebox.showinfo(
                    "Not Found",
                    "This credential no longer exists.",
                    parent=self,
                )

        except Exception as error:

            messagebox.showerror(
                "Delete Failed",
                str(error),
                parent=self,
            )
