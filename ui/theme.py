
import customtkinter as ctk

from config import (
    BACKGROUND,
    SURFACE,
    SIDEBAR,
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

FONT_FAMILY = "Segoe UI"

TITLE_FONT = (FONT_FAMILY, 28, "bold")
HEADING_FONT = (FONT_FAMILY, 19, "bold")
SUBHEADING_FONT = (FONT_FAMILY, 15, "bold")
BODY_FONT = (FONT_FAMILY, 13)
SMALL_FONT = (FONT_FAMILY, 11)


def configure_theme():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")


def create_card(parent, **kwargs):
    return ctk.CTkFrame(
        parent,
        fg_color=CARD,
        border_color=BORDER,
        border_width=1,
        corner_radius=16,
        **kwargs
    )


def create_primary_button(parent, text, command=None):
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        fg_color=PRIMARY_COLOR,
        hover_color="#6528C5",
        text_color=TEXT_PRIMARY,
        corner_radius=10,
        height=40,
        font=SUBHEADING_FONT,
    )


def create_secondary_button(parent, text, command=None):
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        fg_color=SURFACE,
        hover_color="#252552",
        border_width=1,
        border_color=BORDER,
        text_color=SECONDARY_COLOR,
        corner_radius=10,
        height=40,
        font=BODY_FONT,
    )
