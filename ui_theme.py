from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk


@dataclass(frozen=True, slots=True)
class Theme:
    canvas: str = "#F4F6F8"
    surface: str = "#FFFFFF"
    surface_muted: str = "#EEF3F7"
    brand: str = "#123A5A"
    text: str = "#18212B"
    text_muted: str = "#5F6B76"
    text_inverse: str = "#FFFFFF"
    brand_text_muted: str = "#D8E8F0"
    text_disabled: str = "#98A4AE"
    text_on_disabled: str = "#EDF3F5"
    border: str = "#D8E0E7"
    accent: str = "#147D92"
    accent_hover: str = "#0E687A"
    primary_disabled: str = "#A7BBC2"
    control_pressed: str = "#DDE8ED"
    success: str = "#19724B"
    warning: str = "#A05A16"
    error: str = "#B33A3A"
    font: str = "Microsoft YaHei UI"


def configure_theme(root: tk.Tk) -> Theme:
    theme = Theme()
    root.configure(background=theme.canvas)
    root.option_add("*Font", (theme.font, 11))

    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", font=(theme.font, 11), background=theme.canvas, foreground=theme.text)
    style.configure("App.TFrame", background=theme.canvas)
    style.configure("Surface.TFrame", background=theme.surface)
    style.configure(
        "Card.TFrame",
        background=theme.surface,
        bordercolor=theme.border,
        borderwidth=1,
        relief="solid",
    )
    style.configure("Brand.TFrame", background=theme.brand)
    style.configure(
        "Brand.Title.TLabel",
        background=theme.brand,
        foreground=theme.text_inverse,
        font=(theme.font, 24, "bold"),
    )
    style.configure(
        "Brand.Subtitle.TLabel",
        background=theme.brand,
        foreground=theme.brand_text_muted,
        font=(theme.font, 11),
    )
    style.configure(
        "Section.TLabel",
        background=theme.surface,
        foreground=theme.text,
        font=(theme.font, 13, "bold"),
    )
    style.configure(
        "Muted.TLabel",
        background=theme.surface,
        foreground=theme.text_muted,
        font=(theme.font, 10),
    )
    style.configure(
        "Metric.Label.TLabel",
        background=theme.surface,
        foreground=theme.text_muted,
        font=(theme.font, 10),
    )
    style.configure(
        "Metric.Value.TLabel",
        background=theme.surface,
        foreground=theme.brand,
        font=(theme.font, 22, "bold"),
    )
    style.configure(
        "Metric.Note.TLabel",
        background=theme.surface,
        foreground=theme.text_muted,
        font=(theme.font, 10),
    )
    style.configure(
        "Primary.TButton",
        background=theme.accent,
        foreground=theme.text_inverse,
        bordercolor=theme.accent,
        focusthickness=2,
        focuscolor=theme.accent,
        padding=(16, 9),
        font=(theme.font, 11, "bold"),
    )
    style.map(
        "Primary.TButton",
        background=[("disabled", theme.primary_disabled), ("pressed", theme.brand), ("active", theme.accent_hover)],
        foreground=[("disabled", theme.text_on_disabled), ("!disabled", theme.text_inverse)],
    )
    style.configure(
        "Secondary.TButton",
        background=theme.surface,
        foreground=theme.brand,
        bordercolor=theme.border,
        focusthickness=2,
        focuscolor=theme.accent,
        padding=(14, 8),
    )
    style.map(
        "Secondary.TButton",
        background=[("pressed", theme.control_pressed), ("active", theme.surface_muted)],
        foreground=[("disabled", theme.text_disabled), ("!disabled", theme.brand)],
    )
    style.configure("TEntry", padding=8, fieldbackground=theme.surface, bordercolor=theme.border)
    style.configure("TCombobox", padding=7, fieldbackground=theme.surface, bordercolor=theme.border)
    style.map("TCombobox", fieldbackground=[("readonly", theme.surface)])
    style.configure("TNotebook", background=theme.canvas, borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        background=theme.canvas,
        foreground=theme.text_muted,
        padding=(18, 10),
        font=(theme.font, 11, "bold"),
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", theme.surface)],
        foreground=[("selected", theme.brand), ("active", theme.accent)],
    )
    style.configure(
        "Treeview",
        background=theme.surface,
        fieldbackground=theme.surface,
        foreground=theme.text,
        bordercolor=theme.border,
        rowheight=34,
        font=(theme.font, 10),
    )
    style.configure(
        "Treeview.Heading",
        background=theme.surface_muted,
        foreground=theme.brand,
        bordercolor=theme.border,
        relief="flat",
        padding=(8, 8),
        font=(theme.font, 10, "bold"),
    )
    style.map("Treeview", background=[("selected", theme.accent)], foreground=[("selected", theme.text_inverse)])
    style.configure("Status.TLabel", background=theme.canvas, foreground=theme.text_muted, padding=(2, 4))
    style.configure("Status.Success.TLabel", background=theme.canvas, foreground=theme.success, padding=(2, 4))
    style.configure("Status.Warning.TLabel", background=theme.canvas, foreground=theme.warning, padding=(2, 4))
    style.configure("Status.Error.TLabel", background=theme.canvas, foreground=theme.error, padding=(2, 4))
    return theme
