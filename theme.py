"""Accessible TTK styling, color palette, and dynamic font scaling engine."""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

from utils.constants import FONT_SCALES

PALETTE = {
    "bg": "#F4F7F9",
    "surface": "#FFFFFF",
    "sidebar": "#162B36",
    "sidebar_hover": "#213E4D",
    "sidebar_active": "#0D6E6E",
    "sidebar_text": "#EAF2F6",
    "primary": "#0D6E6E",
    "primary_hover": "#095454",
    "primary_light": "#E3F2F2",
    "text": "#1A2530",
    "muted": "#546575",
    "border": "#D5DEE6",
    "danger": "#C62828",
    "danger_light": "#FDECEC",
    "warning": "#9A5B00",
    "warning_light": "#FFF4E0",
    "success": "#236B36",
    "success_light": "#E6F4EA",
}


class ThemeManager:
    """Manages TTK theme styles and dynamic accessible font scaling."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.style = ttk.Style(root)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        self.current_scale_key = "normal"
        family = "Segoe UI" if root.tk.call("tk", "windowingsystem") == "win32" else "Helvetica"

        self.font_body = tkfont.Font(root=root, name="OriginBody", family=family, size=10)
        self.font_bold = tkfont.Font(root=root, name="OriginBold", family=family, size=10, weight="bold")
        self.font_small = tkfont.Font(root=root, name="OriginSmall", family=family, size=9)
        self.font_heading = tkfont.Font(root=root, name="OriginHeading", family=family, size=13, weight="bold")
        self.font_title = tkfont.Font(root=root, name="OriginTitle", family=family, size=17, weight="bold")
        self.font_kpi = tkfont.Font(root=root, name="OriginKPI", family=family, size=16, weight="bold")
        self.font_mono = tkfont.Font(root=root, name="OriginMono", family="Consolas", size=10)

        self._configure_styles()
        self.apply_scale("normal")

    def _configure_styles(self) -> None:
        self.root.configure(bg=PALETTE["bg"])

        self.style.configure(".", font=self.font_body, background=PALETTE["bg"], foreground=PALETTE["text"])
        self.style.configure("TFrame", background=PALETTE["bg"])
        self.style.configure("Card.TFrame", background=PALETTE["surface"], relief="solid", borderwidth=1)
        self.style.configure("Surface.TFrame", background=PALETTE["surface"])
        self.style.configure("Header.TFrame", background=PALETTE["surface"])
        self.style.configure("Sidebar.TFrame", background=PALETTE["sidebar"])
        self.style.configure("WarningBanner.TFrame", background=PALETTE["warning_light"], relief="solid", borderwidth=1)
        self.style.configure("Toast.TFrame", background=PALETTE["primary_light"], relief="solid", borderwidth=1)

        self.style.configure("TLabel", background=PALETTE["bg"], foreground=PALETTE["text"], font=self.font_body)
        self.style.configure("Surface.TLabel", background=PALETTE["surface"], foreground=PALETTE["text"], font=self.font_body)
        self.style.configure("SurfaceBold.TLabel", background=PALETTE["surface"], foreground=PALETTE["text"], font=self.font_bold)
        self.style.configure("Muted.TLabel", background=PALETTE["bg"], foreground=PALETTE["muted"], font=self.font_small)
        self.style.configure("SurfaceMuted.TLabel", background=PALETTE["surface"], foreground=PALETTE["muted"], font=self.font_small)
        self.style.configure("Heading.TLabel", background=PALETTE["bg"], foreground=PALETTE["text"], font=self.font_heading)
        self.style.configure("SurfaceHeading.TLabel", background=PALETTE["surface"], foreground=PALETTE["text"], font=self.font_heading)
        self.style.configure("Title.TLabel", background=PALETTE["bg"], foreground=PALETTE["primary"], font=self.font_title)
        self.style.configure("KPI.TLabel", background=PALETTE["surface"], foreground=PALETTE["primary"], font=self.font_kpi)
        self.style.configure("Error.TLabel", background=PALETTE["surface"], foreground=PALETTE["danger"], font=self.font_small)
        self.style.configure("Warning.TLabel", background=PALETTE["warning_light"], foreground=PALETTE["warning"], font=self.font_small)
        self.style.configure("Success.TLabel", background=PALETTE["surface"], foreground=PALETTE["success"], font=self.font_bold)

        # Badges
        self.style.configure("BadgeInfo.TLabel", background=PALETTE["primary_light"], foreground=PALETTE["primary"], font=self.font_small, padding=(8, 3))
        self.style.configure("BadgeWarn.TLabel", background=PALETTE["warning_light"], foreground=PALETTE["warning"], font=self.font_small, padding=(8, 3))

        # Buttons
        self.style.configure("TButton", font=self.font_body, padding=(10, 6))
        self.style.configure(
            "Primary.TButton",
            font=self.font_bold,
            background=PALETTE["primary"],
            foreground="#FFFFFF",
            padding=(12, 7),
        )
        self.style.map(
            "Primary.TButton",
            background=[("active", PALETTE["primary_hover"]), ("disabled", "#9BB5B5")],
            foreground=[("disabled", "#EEF3F3")],
        )

        self.style.configure(
            "Danger.TButton",
            font=self.font_bold,
            background=PALETTE["danger"],
            foreground="#FFFFFF",
            padding=(10, 6),
        )
        self.style.map(
            "Danger.TButton",
            background=[("active", "#9B1B1B"), ("disabled", "#D8A4A4")],
        )

        # Sidebar Nav Buttons
        self.style.configure(
            "Nav.TButton",
            font=self.font_body,
            background=PALETTE["sidebar"],
            foreground=PALETTE["sidebar_text"],
            anchor="w",
            padding=(14, 10),
            borderwidth=0,
        )
        self.style.map(
            "Nav.TButton",
            background=[("active", PALETTE["sidebar_hover"])],
        )

        self.style.configure(
            "ActiveNav.TButton",
            font=self.font_bold,
            background=PALETTE["sidebar_active"],
            foreground="#FFFFFF",
            anchor="w",
            padding=(14, 10),
            borderwidth=0,
        )

        # Inputs, Notebook, LabelFrame, Treeview
        self.style.configure("TEntry", padding=(6, 5), fieldbackground="#FFFFFF")
        self.style.configure("TCombobox", padding=(6, 4))
        self.style.configure("TLabelframe", background=PALETTE["surface"], bordercolor=PALETTE["border"])
        self.style.configure("TLabelframe.Label", background=PALETTE["surface"], foreground=PALETTE["primary"], font=self.font_bold)
        self.style.configure("TNotebook", background=PALETTE["bg"])
        self.style.configure("TNotebook.Tab", font=self.font_bold, padding=(12, 6))

        self.style.configure(
            "Treeview",
            font=self.font_body,
            background="#FFFFFF",
            fieldbackground="#FFFFFF",
            foreground=PALETTE["text"],
            rowheight=28,
        )
        self.style.configure("Treeview.Heading", font=self.font_bold, background="#E9EFF4", foreground=PALETTE["text"])

    def apply_scale(self, scale_key: str) -> None:
        factor = FONT_SCALES.get(scale_key, 1.0)
        self.current_scale_key = scale_key if scale_key in FONT_SCALES else "normal"

        self.font_body.configure(size=round(10 * factor))
        self.font_bold.configure(size=round(10 * factor))
        self.font_small.configure(size=round(9 * factor))
        self.font_heading.configure(size=round(13 * factor))
        self.font_title.configure(size=round(17 * factor))
        self.font_kpi.configure(size=round(16 * factor))
        self.font_mono.configure(size=round(10 * factor))

        # Scale standard Tk default fonts as well so dialogs and text widgets scale consistently
        for name, base in (("TkDefaultFont", 10), ("TkTextFont", 10), ("TkHeadingFont", 11)):
            try:
                tkfont.nametofont(name).configure(size=round(base * factor))
            except tk.TclError:
                pass

        self.style.configure("Treeview", rowheight=max(26, round(28 * factor)))
