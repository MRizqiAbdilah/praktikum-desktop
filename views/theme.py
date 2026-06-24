from tkinter import ttk


COLORS = {
    "green": "#006B3F",
    "green_dark": "#004D2D",
    "green_soft": "#E7F4EE",
    "green_hover": "#008A50",
    "background": "#F6FAF7",
    "surface": "#FFFFFF",
    "border": "#D7E5DD",
    "text": "#17352A",
    "muted": "#66756E",
    "danger": "#B42318",
    "warning": "#9A6700",
}


def apply_theme(root):
    """Apply a modern green minimal Tkinter theme."""
    root.configure(bg=COLORS["background"])

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    style.configure(
        ".",
        font=("Segoe UI", 10),
        background=COLORS["background"],
        foreground=COLORS["text"],
    )
    style.configure("TFrame", background=COLORS["background"])
    style.configure("Surface.TFrame", background=COLORS["surface"])
    style.configure(
        "Card.TFrame",
        background=COLORS["surface"],
        relief="solid",
        borderwidth=1,
    )
    style.configure("TLabel", background=COLORS["background"], foreground=COLORS["text"])
    style.configure(
        "Surface.TLabel",
        background=COLORS["surface"],
        foreground=COLORS["text"],
    )
    style.configure(
        "Title.TLabel",
        background=COLORS["background"],
        foreground=COLORS["green_dark"],
        font=("Segoe UI", 19, "bold"),
    )
    style.configure(
        "Section.TLabel",
        background=COLORS["background"],
        foreground=COLORS["green_dark"],
        font=("Segoe UI", 12, "bold"),
    )
    style.configure("Muted.TLabel", foreground=COLORS["muted"])
    style.configure("Danger.TLabel", foreground=COLORS["danger"])

    style.configure(
        "TEntry",
        fieldbackground=COLORS["surface"],
        bordercolor=COLORS["border"],
        lightcolor=COLORS["border"],
        darkcolor=COLORS["border"],
        padding=8,
    )
    style.map(
        "TEntry",
        bordercolor=[("focus", COLORS["green"])],
        lightcolor=[("focus", COLORS["green"])],
        darkcolor=[("focus", COLORS["green"])],
    )

    style.configure(
        "TButton",
        background=COLORS["surface"],
        foreground=COLORS["green_dark"],
        bordercolor=COLORS["border"],
        focusthickness=0,
        padding=(12, 8),
    )
    style.map(
        "TButton",
        background=[("active", COLORS["green_soft"])],
        foreground=[("active", COLORS["green_dark"])],
    )
    style.configure(
        "Primary.TButton",
        background=COLORS["green"],
        foreground="#FFFFFF",
        bordercolor=COLORS["green"],
        padding=(14, 9),
    )
    style.map(
        "Primary.TButton",
        background=[("active", COLORS["green_hover"]), ("pressed", COLORS["green_dark"])],
        foreground=[("active", "#FFFFFF"), ("pressed", "#FFFFFF")],
    )
    style.configure(
        "Danger.TButton",
        foreground=COLORS["danger"],
        bordercolor=COLORS["border"],
        padding=(12, 8),
    )

    style.configure(
        "Treeview",
        background=COLORS["surface"],
        fieldbackground=COLORS["surface"],
        foreground=COLORS["text"],
        bordercolor=COLORS["border"],
        rowheight=30,
    )
    style.configure(
        "Treeview.Heading",
        background=COLORS["green_soft"],
        foreground=COLORS["green_dark"],
        font=("Segoe UI", 10, "bold"),
        padding=8,
    )
    style.map(
        "Treeview",
        background=[("selected", COLORS["green"])],
        foreground=[("selected", "#FFFFFF")],
    )

    style.configure(
        "TNotebook",
        background=COLORS["background"],
        borderwidth=0,
    )
    style.configure(
        "TNotebook.Tab",
        background=COLORS["green_soft"],
        foreground=COLORS["green_dark"],
        padding=(18, 9),
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", COLORS["green"])],
        foreground=[("selected", "#FFFFFF")],
    )
