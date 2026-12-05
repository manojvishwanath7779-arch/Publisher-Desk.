import tkinter as tk
from tkinter import ttk


COLORS = {
    "background": "#F3EFE4",
    "sidebar": "#193B2D",
    "sidebar_deep": "#122B21",
    "surface": "#FBF7EC",
    "surface_raised": "#F7F1E3",
    "surface_hover": "#EDE4D1",
    "input": "#FFFCF5",
    "border": "#B89A5A",
    "border_subtle": "#D8CEB8",
    "forest": "#264936",
    "forest_hover": "#365844",
    "gold": "#B08D57",
    "gold_light": "#D4BA7A",
    "sage": "#96A88F",
    "sage_light": "#E1E8DD",
    "mustard": "#C5A04C",
    "text": "#26352C",
    "text_muted": "#606B5E",
    "text_subtle": "#7C8275",
    "success": "#58795D",
    "warning": "#A77B36",
    "error": "#9C4B3F",
    "danger_surface": "#F3E5DF",
    "shadow": "#D7CBB1",
}

FONTS = {
    "heading": ("Georgia", 22, "bold"),
    "section": ("Georgia", 12, "bold"),
    "brand": ("Georgia", 19, "bold"),
    "body": ("Segoe UI", 10),
    "body_bold": ("Segoe UI", 10, "bold"),
    "small": ("Segoe UI", 9),
    "button": ("Segoe UI", 9, "bold"),
    "table": ("Segoe UI", 9),
}

_BACKGROUND_MAP = {
    "white": COLORS["surface"],
    "#ffffff": COLORS["surface"],
    "#f1f5f9": COLORS["background"],
    "#f4f6fa": COLORS["background"],
    "#172b4d": COLORS["sidebar"],
    "#334e75": COLORS["forest_hover"],
    "#e0eaf5": COLORS["sage_light"],
    "#e2e8f0": COLORS["border_subtle"],
    "#dbeafe": COLORS["sage_light"],
    "#bfdbfe": COLORS["sage_light"],
    "#fee2e2": COLORS["danger_surface"],
    "#fecaca": COLORS["danger_surface"],
    "#f8fafc": COLORS["input"],
    "#cbd5e1": COLORS["border_subtle"],
    "#334155": COLORS["surface_raised"],
    "#2563eb": COLORS["forest"],
    "#1d4ed8": COLORS["forest_hover"],
}

_FOREGROUND_MAP = {
    "#172b4d": COLORS["forest"],
    "#0f172a": COLORS["text"],
    "#334155": COLORS["text"],
    "#475569": COLORS["text_muted"],
    "#64748b": COLORS["text_muted"],
    "#94a3b8": COLORS["text_subtle"],
    "#cbd5e1": COLORS["text_muted"],
    "#2563eb": COLORS["forest"],
    "#1d4ed8": COLORS["forest"],
    "#1e40af": COLORS["forest"],
    "#7c3aed": COLORS["gold"],
    "#0f766e": COLORS["sage"],
    "#15803d": COLORS["success"],
    "#b45309": COLORS["warning"],
    "#c2410c": COLORS["warning"],
    "#b91c1c": COLORS["error"],
    "#991b1b": COLORS["error"],
}

_ACTIVE_BACKGROUND_MAP = {
    **_BACKGROUND_MAP,
    "#1d4ed8": COLORS["forest_hover"],
    "#bfdbfe": COLORS["sage_light"],
}


def _mapped_color(value, color_map):
    if not isinstance(value, str):
        return value
    return color_map.get(value.lower(), value)


def configure_styles(master):
    style = ttk.Style(master)
    style.theme_use("clam")

    style.configure(
        ".",
        background=COLORS["background"],
        foreground=COLORS["text"],
        font=FONTS["body"],
    )
    style.configure("TFrame", background=COLORS["background"])
    style.configure(
        "TLabel",
        background=COLORS["background"],
        foreground=COLORS["text"],
        font=FONTS["body"],
    )
    style.configure(
        "TLabelframe",
        background=COLORS["surface"],
        bordercolor=COLORS["border_subtle"],
        relief="flat",
    )
    style.configure(
        "TLabelframe.Label",
        background=COLORS["surface"],
        foreground=COLORS["forest"],
        font=FONTS["section"],
    )

    style.configure(
        "TButton",
        background=COLORS["forest"],
        foreground=COLORS["surface"],
        bordercolor=COLORS["gold"],
        focusthickness=2,
        focuscolor=COLORS["gold_light"],
        padding=(14, 8),
        font=FONTS["button"],
        relief="flat",
    )
    style.map(
        "TButton",
        background=[
            ("pressed", COLORS["forest_hover"]),
            ("active", COLORS["forest_hover"]),
            ("disabled", COLORS["surface_raised"]),
        ],
        foreground=[("disabled", COLORS["text_subtle"])],
    )
    style.configure(
        "Primary.TButton",
        background=COLORS["forest"],
        foreground=COLORS["surface"],
        bordercolor=COLORS["gold"],
    )
    style.map(
        "Primary.TButton",
        background=[
            ("pressed", COLORS["forest_hover"]),
            ("active", COLORS["forest_hover"]),
        ],
    )
    style.configure(
        "Secondary.TButton",
        background=COLORS["sage_light"],
        foreground=COLORS["forest"],
        bordercolor=COLORS["sage"],
    )
    style.map(
        "Secondary.TButton",
        background=[
            ("pressed", COLORS["surface_hover"]),
            ("active", COLORS["surface_hover"]),
        ],
    )
    style.configure(
        "Danger.TButton",
        background=COLORS["danger_surface"],
        foreground=COLORS["error"],
        bordercolor=COLORS["error"],
    )
    style.map(
        "Danger.TButton",
        background=[
            ("pressed", "#EBD5CC"),
            ("active", "#EEDCD4"),
        ],
    )
    style.configure(
        "Login.TButton",
        background=COLORS["forest"],
        foreground=COLORS["surface"],
        bordercolor=COLORS["gold"],
        padding=(16, 12),
        font=FONTS["body_bold"],
    )
    style.map(
        "Login.TButton",
        background=[
            ("pressed", COLORS["forest_hover"]),
            ("active", COLORS["forest_hover"]),
        ],
    )

    style.configure(
        "TEntry",
        fieldbackground=COLORS["input"],
        foreground=COLORS["text"],
        insertcolor=COLORS["forest"],
        bordercolor=COLORS["border_subtle"],
        lightcolor=COLORS["border_subtle"],
        darkcolor=COLORS["border_subtle"],
        padding=(10, 8),
        font=FONTS["body"],
    )
    style.map(
        "TEntry",
        bordercolor=[("focus", COLORS["gold"])],
        lightcolor=[("focus", COLORS["gold"])],
        darkcolor=[("focus", COLORS["gold"])],
        fieldbackground=[("disabled", COLORS["surface_raised"])],
    )
    style.configure(
        "Login.TEntry",
        fieldbackground=COLORS["input"],
        foreground=COLORS["text"],
        insertcolor=COLORS["forest"],
        bordercolor=COLORS["border_subtle"],
        padding=(12, 10),
        font=FONTS["body"],
    )
    style.map(
        "Login.TEntry",
        bordercolor=[("focus", COLORS["gold"])],
        lightcolor=[("focus", COLORS["gold"])],
        darkcolor=[("focus", COLORS["gold"])],
    )

    style.configure(
        "TCombobox",
        fieldbackground=COLORS["input"],
        background=COLORS["surface_raised"],
        foreground=COLORS["text"],
        arrowcolor=COLORS["forest"],
        bordercolor=COLORS["border_subtle"],
        padding=(8, 6),
        font=FONTS["body"],
    )
    style.map(
        "TCombobox",
        fieldbackground=[
            ("readonly", COLORS["input"]),
            ("disabled", COLORS["surface_raised"]),
        ],
        foreground=[("readonly", COLORS["text"])],
        bordercolor=[("focus", COLORS["gold"])],
        selectbackground=[("readonly", COLORS["sage_light"])],
        selectforeground=[("readonly", COLORS["forest"])],
    )
    style.configure(
        "TSpinbox",
        fieldbackground=COLORS["input"],
        foreground=COLORS["text"],
        arrowcolor=COLORS["forest"],
        bordercolor=COLORS["border_subtle"],
        padding=(8, 6),
        font=FONTS["body"],
    )
    style.map(
        "TSpinbox",
        fieldbackground=[("disabled", COLORS["surface_raised"])],
        bordercolor=[("focus", COLORS["gold"])],
    )

    style.configure(
        "TCheckbutton",
        background=COLORS["surface"],
        foreground=COLORS["text_muted"],
        font=FONTS["small"],
    )
    style.map(
        "TCheckbutton",
        background=[("active", COLORS["surface"])],
        foreground=[("active", COLORS["forest"])],
    )

    style.configure(
        "Treeview",
        background=COLORS["surface"],
        foreground=COLORS["text"],
        rowheight=36,
        fieldbackground=COLORS["surface"],
        font=FONTS["table"],
        bordercolor=COLORS["border_subtle"],
        lightcolor=COLORS["border_subtle"],
        darkcolor=COLORS["border_subtle"],
    )
    style.configure(
        "Treeview.Heading",
        background=COLORS["sidebar"],
        foreground=COLORS["gold_light"],
        font=("Georgia", 10, "bold"),
        padding=(10, 10),
        relief="flat",
    )
    style.map(
        "Treeview",
        background=[("selected", COLORS["sage_light"])],
        foreground=[("selected", COLORS["forest"])],
    )
    style.map(
        "Treeview.Heading",
        background=[("active", COLORS["forest_hover"])],
        foreground=[("active", COLORS["surface"])],
    )

    style.configure(
        "TScrollbar",
        background=COLORS["surface_raised"],
        troughcolor=COLORS["background"],
        bordercolor=COLORS["background"],
        arrowcolor=COLORS["forest"],
    )
    return style


def _configure_option(widget, option, color_map):
    try:
        current = widget.cget(option)
        updated = _mapped_color(current, color_map)
        if updated != current:
            widget.configure(**{option: updated})
    except (tk.TclError, TypeError):
        return


def _apply_heading_font(widget):
    if not isinstance(widget, (tk.Label, tk.LabelFrame)):
        return

    try:
        raw_font = widget.cget("font")
        font_parts = (
            raw_font
            if isinstance(raw_font, (tuple, list))
            else widget.tk.splitlist(raw_font)
        )
        if (
            len(font_parts) >= 3
            and str(font_parts[0]).lower() == "segoe ui"
            and "bold" in font_parts[2:]
            and int(font_parts[1]) >= 11
        ):
            widget.configure(
                font=(FONTS["heading"][0], int(font_parts[1]), "bold")
            )
    except (tk.TclError, TypeError, ValueError):
        return


def _rounded_polygon(
    canvas,
    x1,
    y1,
    x2,
    y2,
    radius,
    fill,
    outline,
    tag,
):
    points = (
        x1 + radius, y1,
        x2 - radius, y1,
        x2, y1,
        x2, y1 + radius,
        x2, y2 - radius,
        x2, y2,
        x2 - radius, y2,
        x1 + radius, y2,
        x1, y2,
        x1, y2 - radius,
        x1, y1 + radius,
        x1, y1,
    )
    canvas.create_polygon(
        points,
        smooth=True,
        splinesteps=12,
        fill=fill,
        outline=outline,
        width=1,
        tags=tag,
    )


def _install_card_surface(widget, original_background):
    if getattr(widget, "_publisher_theme_card_installed", False):
        return

    widget._publisher_theme_card_installed = True
    original = str(original_background).lower()
    face = (
        COLORS["sage_light"]
        if original == "#e0eaf5"
        else COLORS["surface"]
    )

    try:
        widget.configure(
            background=COLORS["background"],
            relief="flat",
            bd=0,
            highlightthickness=0,
        )
    except tk.TclError:
        return

    canvas = tk.Canvas(
        widget,
        background=COLORS["background"],
        highlightthickness=0,
        bd=0,
        takefocus=0,
    )
    canvas.place(x=0, y=0, relwidth=1, relheight=1)
    tk.Misc.lower(canvas)
    widget._publisher_theme_card_canvas = canvas

    def keep_surface_behind_children(_event=None):
        if widget.winfo_ismapped() and canvas.winfo_ismapped():
            tk.Misc.lower(canvas)

    widget.bind(
        "<Map>",
        lambda _event: widget.after_idle(keep_surface_behind_children),
        add="+",
    )
    canvas.bind(
        "<Map>",
        lambda _event: canvas.after_idle(keep_surface_behind_children),
        add="+",
    )
    widget.after_idle(keep_surface_behind_children)

    def redraw(event):
        canvas.delete("all")
        if event.width < 24 or event.height < 24:
            return

        radius = min(16, event.width // 6, event.height // 5)
        _rounded_polygon(
            canvas,
            4,
            7,
            event.width - 3,
            event.height - 2,
            radius,
            COLORS["shadow"],
            "",
            "shadow",
        )
        _rounded_polygon(
            canvas,
            2,
            2,
            event.width - 5,
            event.height - 8,
            radius,
            face,
            COLORS["border_subtle"],
            "face",
        )
        canvas.create_line(
            2 + radius,
            3,
            event.width - 5 - radius,
            3,
            fill=COLORS["gold"],
            width=1,
            tags="highlight",
        )

    widget.bind("<Configure>", redraw, add="+")


def _card_candidate(widget, original_background):
    if isinstance(widget, tk.LabelFrame):
        return True

    try:
        background = str(original_background).lower()
        highlight = int(float(widget.cget("highlightthickness") or 0))
        padx = int(float(widget.cget("padx") or 0))
        pady = int(float(widget.cget("pady") or 0))
    except (tk.TclError, TypeError, ValueError):
        return False

    card_backgrounds = {
        "white",
        "#ffffff",
        "#e0eaf5",
        COLORS["surface"].lower(),
    }
    return (
        isinstance(widget, tk.Frame)
        and background in card_backgrounds
        and (highlight > 0 or (padx >= 14 and pady >= 12))
    )


def _bind_hover(widget, normal_border):
    if getattr(widget, "_publisher_theme_hover_bound", False):
        return

    widget._publisher_theme_hover_bound = True

    def on_enter(_event):
        try:
            canvas = getattr(widget, "_publisher_theme_card_canvas", None)
            if canvas is not None:
                canvas.itemconfigure("face", outline=COLORS["gold"])
            else:
                widget.configure(highlightbackground=COLORS["gold"])
        except tk.TclError:
            return

    def on_leave(_event):
        try:
            canvas = getattr(widget, "_publisher_theme_card_canvas", None)
            if canvas is not None:
                canvas.itemconfigure("face", outline=normal_border)
            else:
                widget.configure(highlightbackground=normal_border)
        except tk.TclError:
            return

    widget.bind("<Enter>", on_enter, add="+")
    widget.bind("<Leave>", on_leave, add="+")


def _bind_button_hover(widget):
    if getattr(widget, "_publisher_theme_hover_bound", False):
        return

    widget._publisher_theme_hover_bound = True
    widget._publisher_theme_normal_bg = widget.cget("background")

    def on_enter(_event):
        try:
            widget.configure(background=COLORS["forest_hover"])
        except tk.TclError:
            return

    def on_leave(_event):
        try:
            normal = getattr(
                widget,
                "_publisher_theme_normal_bg",
                COLORS["surface_raised"],
            )
            widget.configure(background=normal)
        except tk.TclError:
            return

    widget.bind("<Enter>", on_enter, add="+")
    widget.bind("<Leave>", on_leave, add="+")


def apply_widget_theme(root):
    stack = [root]
    while stack:
        widget = stack.pop()
        stack.extend(widget.winfo_children())

        try:
            original_background = str(widget.cget("background")).lower()
        except tk.TclError:
            original_background = ""

        _configure_option(widget, "background", _BACKGROUND_MAP)
        _configure_option(widget, "activebackground", _ACTIVE_BACKGROUND_MAP)

        for option in (
            "foreground",
            "activeforeground",
            "insertbackground",
            "selectforeground",
        ):
            _configure_option(widget, option, _FOREGROUND_MAP)

        _apply_heading_font(widget)

        for option in ("highlightbackground", "highlightcolor"):
            _configure_option(
                widget,
                option,
                {
                    "#e2e8f0": COLORS["border_subtle"],
                    "#cbd5e1": COLORS["border_subtle"],
                },
            )

        if isinstance(widget, (tk.Frame, tk.LabelFrame)):
            try:
                widget.configure(relief="flat")
            except tk.TclError:
                pass
            if _card_candidate(widget, original_background):
                _install_card_surface(widget, original_background)
                _bind_hover(widget, COLORS["border_subtle"])

        if isinstance(widget, tk.Entry):
            try:
                widget.configure(
                    relief="flat",
                    bd=0,
                    highlightthickness=1,
                    highlightbackground=COLORS["border_subtle"],
                    highlightcolor=COLORS["gold"],
                    selectbackground=COLORS["sage_light"],
                    selectforeground=COLORS["forest"],
                )
            except tk.TclError:
                pass

        if isinstance(widget, tk.Button):
            try:
                widget.configure(relief="flat", bd=0, cursor="hand2")
                _bind_button_hover(widget)
            except tk.TclError:
                pass

        if isinstance(widget, ttk.Button):
            if widget.cget("style") == "Login.TButton":
                continue
            label = str(widget.cget("text")).strip().lower()
            if any(word in label for word in ("delete", "restore")):
                widget.configure(style="Danger.TButton")
            elif any(word in label for word in ("clear", "show all", "refresh")):
                widget.configure(style="Secondary.TButton")
            else:
                widget.configure(style="Primary.TButton")
