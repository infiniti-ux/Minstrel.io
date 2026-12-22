"""Minstrel.io — modern, interface-only CTF Jeopardy workspace."""

from __future__ import annotations

import ctypes
import os
import sys
import tkinter as tk
from tkinter import font as tkfont


BG = "#070b09"
SIDEBAR = "#0b120e"
PANEL = "#111a14"
PANEL_ALT = "#17231b"
PANEL_HOVER = "#1d2d21"
BORDER = "#26372b"
TEXT = "#f2f7f3"
MUTED = "#95a49a"
FAINT = "#617168"
GREEN = "#b8ff3d"
GREEN_SOFT = "#dcff9a"
GREEN_DARK = "#203316"
GREEN_MID = "#527a28"
FONT = "Segoe UI"
MONO = "Consolas"

# Interface previews only: no scores, queue states, notes, or solver actions.
CHALLENGES = [
    {"name": "Ghost in the Shell", "category": "WEB", "difficulty": "MEDIUM", "description": "A fictional web challenge placeholder for the interface preview."},
    {"name": "XOR Marks the Spot", "category": "CRYPTO", "difficulty": "EASY", "description": "A fictional cryptography challenge placeholder for the interface preview."},
    {"name": "Buffer & Beyond", "category": "PWN", "difficulty": "HARD", "description": "A fictional binary challenge placeholder for the interface preview."},
    {"name": "Reverse Signal", "category": "REV", "difficulty": "MEDIUM", "description": "A fictional reverse engineering challenge placeholder for the interface preview."},
    {"name": "Packet Ghost", "category": "FORENSICS", "difficulty": "MEDIUM", "description": "A fictional forensics challenge placeholder for the interface preview."},
    {"name": "OSINT Echo", "category": "OSINT", "difficulty": "EASY", "description": "A fictional OSINT challenge placeholder for the interface preview."},
]

PAGE_TITLES = {"overview": "Overview", "solver": "Solver", "settings": "Settings"}
RESOLUTION_PRESETS = ((1920, 1080), (1600, 900), (1366, 768), (1280, 720))


def resource_path(relative_path: str) -> str:
    if getattr(sys, "frozen", False):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative_path)


def enable_dpi_awareness():
    """Enable PerMonitorV2 before creating a Tk window on Windows."""
    if os.name != "nt":
        return
    try:
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        set_context = user32.SetProcessDpiAwarenessContext
        set_context.argtypes = [ctypes.c_void_p]
        set_context.restype = ctypes.c_bool
        if set_context(ctypes.c_void_p(-4)):
            return
    except (AttributeError, OSError):
        pass
    try:
        shcore = ctypes.WinDLL("shcore", use_last_error=True)
        set_awareness = shcore.SetProcessDpiAwareness
        set_awareness.argtypes = [ctypes.c_int]
        set_awareness.restype = ctypes.c_int
        if set_awareness(2) == 0:
            return
    except (AttributeError, OSError):
        pass
    try:
        ctypes.WinDLL("user32", use_last_error=True).SetProcessDPIAware()
    except (AttributeError, OSError):
        pass


def make_label(parent, text="", *, color=TEXT, size=10, bold=False,
               mono=False, anchor="w", justify="left", wraplength=None, **kwargs):
    options = dict(
        text=text,
        bg=kwargs.pop("bg", PANEL),
        fg=color,
        font=((MONO if mono else FONT), size, "bold" if bold else "normal"),
        anchor=anchor,
        justify=justify,
        relief="flat",
        bd=0,
    )
    if wraplength is not None:
        options["wraplength"] = wraplength
    options.update(kwargs)
    return tk.Label(parent, **options)


def make_button(parent, text, *, command=None, primary=False, size=10,
                padx=16, pady=10, bg=None, fg=None, **kwargs):
    if primary:
        bg, fg = bg or GREEN, fg or BG
        active_bg, active_fg = GREEN_SOFT, BG
    else:
        bg, fg = bg or PANEL_ALT, fg or TEXT
        active_bg, active_fg = PANEL_HOVER, GREEN
    return tk.Button(
        parent, text=text, command=command, bg=bg, fg=fg,
        activebackground=active_bg, activeforeground=active_fg,
        font=(FONT, size, "bold"), relief="flat", bd=0,
        padx=padx, pady=pady, cursor="hand2", **kwargs,
    )


def make_panel(parent, *, bg=PANEL, border=BORDER, pad=18):
    outer = tk.Frame(parent, bg=border)
    body = tk.Frame(outer, bg=bg)
    body.pack(fill="both", expand=True, padx=1, pady=1)
    content = tk.Frame(body, bg=bg)
    content.pack(fill="both", expand=True, padx=pad, pady=pad)
    return outer, content


def divider(parent, color=BORDER, pady=12):
    line = tk.Frame(parent, bg=color, height=1)
    line.pack(fill="x", pady=pady)
    return line


def bind_click(widget, callback):
    widget.bind("<Button-1>", lambda _event: callback())
    widget.configure(cursor="hand2")
    for child in widget.winfo_children():
        if isinstance(child, (tk.Frame, tk.Label)):
            bind_click(child, callback)


def make_scrollable(parent, *, bg=PANEL):
    container = tk.Frame(parent, bg=bg)
    canvas = tk.Canvas(container, bg=bg, highlightthickness=0, bd=0)
    scrollbar = tk.Scrollbar(
        container, orient="vertical", command=canvas.yview, bg=bg,
        troughcolor=BG, activebackground=GREEN_DARK, relief="flat", bd=0, width=10,
    )
    inner = tk.Frame(canvas, bg=bg)
    window = canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    def frame_configured(_event):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def canvas_configured(event):
        canvas.itemconfig(window, width=event.width)

    def mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    inner.bind("<Configure>", frame_configured)
    canvas.bind("<Configure>", canvas_configured)
    canvas.bind("<MouseWheel>", mousewheel)
    return container, inner, canvas


class MinstrelApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.current_page = "overview"
        self.selected_index = 0
        self.category_filter = "ALL"
        self._windowed_geometry = None

        self.search_var = tk.StringVar(value="Search solver...")
        self.status_var = tk.StringVar(value="Ready")
        self.top_title_var = tk.StringVar(value="Overview")
        self.resolution_var = tk.StringVar(value="1920 x 1080")
        self.width_var = tk.StringVar(value="1920")
        self.height_var = tk.StringVar(value="1080")
        self.fullscreen_text_var = tk.StringVar(value="Fullscreen")

        self._configure_window()
        self._build_shell()
        self.show_page("overview")

    def _configure_window(self):
        self.root.title("Minstrel.io — Modern CTF Workspace")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
        self.root.minsize(1100, 700)
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self._apply_dpi_scaling()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        self._set_window_size(min(1920, screen_width), min(1080, screen_height))
        self.root.bind("<Configure>", self._on_root_configure)
        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self._escape_fullscreen)
        try:
            icon = resource_path(os.path.join("assets", "icon.ico"))
            if os.path.exists(icon):
                self.root.iconbitmap(icon)
        except tk.TclError:
            pass
        tkfont.nametofont("TkDefaultFont").configure(family=FONT, size=10)

    def _apply_dpi_scaling(self):
        try:
            if os.name == "nt":
                user32 = ctypes.WinDLL("user32", use_last_error=True)
                dpi = user32.GetDpiForWindow(self.root.winfo_id())
                if dpi:
                    self.root.tk.call("tk", "scaling", dpi / 72.0)
                    return
        except (AttributeError, OSError, tk.TclError):
            pass
        try:
            self.root.tk.call("tk", "scaling", self.root.winfo_fpixels("1i") / 72.0)
        except tk.TclError:
            pass

    def _set_window_size(self, width, height):
        width, height = max(1100, int(width)), max(700, int(height))
        screen_width, screen_height = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        x, y = max(0, (screen_width - width) // 2), max(0, (screen_height - height) // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.width_var.set(str(width))
        self.height_var.set(str(height))
        self.resolution_var.set(f"{width} x {height}")

    def _on_root_configure(self, event):
        if event.widget is self.root:
            self.root.after_idle(self._sync_resolution_label)

    def _sync_resolution_label(self):
        try:
            width, height = self.root.winfo_width(), self.root.winfo_height()
            if width > 1 and height > 1:
                self.width_var.set(str(width))
                self.height_var.set(str(height))
                self.resolution_var.set(f"{width} x {height}")
        except tk.TclError:
            pass

    def _is_fullscreen(self):
        try:
            return str(self.root.attributes("-fullscreen")).lower() in {"1", "true", "yes"}
        except tk.TclError:
            return False

    def toggle_fullscreen(self, _event=None):
        active = self._is_fullscreen()
        if active:
            self.root.attributes("-fullscreen", False)
            if self._windowed_geometry:
                self.root.geometry(self._windowed_geometry)
            self.fullscreen_text_var.set("Fullscreen")
            self.status_var.set("Windowed mode")
        else:
            self._windowed_geometry = self.root.geometry()
            self.root.attributes("-fullscreen", True)
            self.fullscreen_text_var.set("Exit fullscreen")
            self.status_var.set("Fullscreen enabled")

    def _escape_fullscreen(self, _event=None):
        if self._is_fullscreen():
            self.toggle_fullscreen()

    def _make_fullscreen_button(self, parent, **kwargs):
        button = make_button(parent, "", command=self.toggle_fullscreen, **kwargs)
        button.configure(textvariable=self.fullscreen_text_var)
        return button

    def _build_shell(self):
        shell = tk.Frame(self.root, bg=BG)
        shell.pack(fill="both", expand=True)
        self.sidebar = tk.Frame(shell, bg=SIDEBAR, width=260)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self._build_sidebar()
        main = tk.Frame(shell, bg=BG)
        main.pack(side="left", fill="both", expand=True)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(0, weight=0)
        main.grid_rowconfigure(1, weight=1)
        main.grid_rowconfigure(2, weight=0)
        self._build_topbar(main)
        self.content = tk.Frame(main, bg=BG)
        self.content.grid(row=1, column=0, sticky="nsew")
        self._build_statusbar(main)

    def _build_sidebar(self):
        brand = tk.Frame(self.sidebar, bg=SIDEBAR)
        brand.pack(fill="x", padx=24, pady=(28, 38))
        logo = tk.Canvas(brand, width=40, height=40, bg=SIDEBAR, highlightthickness=0, bd=0)
        logo.pack(side="left")
        logo.create_rectangle(1, 1, 39, 39, fill=GREEN, outline=GREEN)
        logo.create_text(20, 20, text="M", fill=BG, font=(FONT, 17, "bold"))
        brand_text = tk.Frame(brand, bg=SIDEBAR)
        brand_text.pack(side="left", padx=(12, 0))
        make_label(brand_text, "minstrel", color=TEXT, size=20, bold=True, bg=SIDEBAR).pack(anchor="w")
        make_label(brand_text, ".io  /  CTF OPERATIONS", color=GREEN, size=8, bold=True, mono=True, bg=SIDEBAR).pack(anchor="w")
        make_label(self.sidebar, "WORKSPACE  /  03", color=FAINT, size=9, bold=True, mono=True, bg=SIDEBAR).pack(fill="x", padx=28, pady=(0, 14))

        self.nav_buttons = {}
        for index, (key, text) in enumerate((("overview", "Overview"), ("solver", "Solver"), ("settings", "Settings")), 1):
            button = make_button(
                self.sidebar, f"0{index}   {text}", command=lambda page=key: self.show_page(page),
                bg=SIDEBAR, fg=MUTED, anchor="w", padx=18, pady=15, size=11,
            )
            button.pack(fill="x", padx=14, pady=4)
            self.nav_buttons[key] = button

        signature = tk.Frame(self.sidebar, bg=SIDEBAR)
        signature.pack(side="bottom", fill="x", padx=28, pady=(0, 22))
        make_label(signature, "●  BUILT FOR FOCUS", color=FAINT, size=8, bold=True, mono=True, bg=SIDEBAR).pack(anchor="w")
        profile = tk.Frame(self.sidebar, bg=SIDEBAR)
        profile.pack(side="bottom", fill="x", padx=24, pady=24)
        avatar = tk.Label(profile, text="AN", bg=GREEN_DARK, fg=GREEN, font=(FONT, 10, "bold"), width=3, height=1)
        avatar.pack(side="left")
        profile_text = tk.Frame(profile, bg=SIDEBAR)
        profile_text.pack(side="left", padx=(10, 0))
        make_label(profile_text, "Local operator", color=TEXT, size=10, bold=True, bg=SIDEBAR).pack(anchor="w")
        make_label(profile_text, "Windows desktop", color=FAINT, size=9, bg=SIDEBAR).pack(anchor="w")

    def _build_topbar(self, main):
        topbar = tk.Frame(main, bg=BG, height=94)
        topbar.grid(row=0, column=0, sticky="ew")
        topbar.pack_propagate(False)
        heading = tk.Frame(topbar, bg=BG)
        heading.pack(side="left", fill="y", padx=(38, 0))
        make_label(heading, "MINSTREL.IO  /  WORKSPACE", color=FAINT, size=9, bold=True, mono=True, bg=BG).pack(anchor="w", pady=(20, 4))
        title = make_label(heading, "", color=TEXT, size=22, bold=True, bg=BG)
        title.pack(anchor="w")
        title.configure(textvariable=self.top_title_var)

        right = tk.Frame(topbar, bg=BG)
        right.pack(side="right", fill="y", padx=(0, 38))
        self._make_fullscreen_button(right, bg=PANEL, fg=MUTED, padx=15, pady=11, size=10).pack(side="right", padx=(12, 0))
        search = tk.Frame(right, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        search.pack(side="right", fill="y")
        entry = tk.Entry(search, textvariable=self.search_var, bg=PANEL, fg=TEXT, insertbackground=GREEN,
                         selectbackground=GREEN_DARK, selectforeground=TEXT, relief="flat", bd=0,
                         font=(FONT, 10), width=25)
        entry.pack(side="left", fill="y", padx=(13, 4), pady=10)
        entry.bind("<FocusIn>", self._clear_search_placeholder)
        entry.bind("<FocusOut>", self._restore_search_placeholder)
        entry.bind("<Return>", lambda _event: self.run_search())
        make_button(search, "↵", command=self.run_search, primary=True, padx=12, pady=8, size=11).pack(side="left", fill="y", padx=(0, 5), pady=6)

    def _build_statusbar(self, main):
        statusbar = tk.Frame(main, bg=BG, height=34)
        statusbar.grid(row=2, column=0, sticky="ew")
        statusbar.pack_propagate(False)
        status = make_label(statusbar, "", color=FAINT, size=9, mono=True, bg=BG)
        status.pack(side="left", padx=(38, 0))
        status.configure(textvariable=self.status_var)
        make_label(statusbar, "MINSTREL.IO  /  WINDOWS", color=FAINT, size=8, bold=True, mono=True, bg=BG).pack(side="right", padx=(0, 38))

    def _clear_search_placeholder(self, _event=None):
        if self.search_var.get() == "Search solver...":
            self.search_var.set("")

    def _restore_search_placeholder(self, _event=None):
        if not self.search_var.get().strip():
            self.search_var.set("Search solver...")

    def _search_text(self):
        value = self.search_var.get().strip()
        return "" if value == "Search solver..." else value

    def run_search(self):
        self.category_filter = "ALL"
        self.show_page("solver")
        self.status_var.set(f"Filter applied: {self._search_text() or 'all items'}")

    def show_page(self, page):
        if page not in PAGE_TITLES:
            return
        self.current_page = page
        self.top_title_var.set(PAGE_TITLES[page])
        for key, button in self.nav_buttons.items():
            active = key == page
            button.configure(bg=GREEN_DARK if active else SIDEBAR, fg=GREEN if active else MUTED,
                             activebackground=GREEN_DARK if active else PANEL_HOVER,
                             activeforeground=GREEN if active else TEXT)
        for child in self.content.winfo_children():
            child.destroy()
        getattr(self, f"_build_{page}")()

    def _page(self):
        page = tk.Frame(self.content, bg=BG)
        page.pack(fill="both", expand=True)
        return page

    def _build_overview(self):
        page = self._page()
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(0, weight=1)
        hero, hero_content = make_panel(page, bg=PANEL, pad=34)
        hero.grid(row=0, column=0, sticky="nsew", padx=38, pady=(32, 18))
        hero_content.grid_columnconfigure(0, weight=1)
        hero_content.grid_columnconfigure(1, weight=0)
        hero_content.grid_rowconfigure(0, weight=1)

        copy = tk.Frame(hero_content, bg=PANEL)
        copy.grid(row=0, column=0, sticky="nsew")
        copy.grid_columnconfigure(0, weight=1)
        copy.grid_rowconfigure(0, weight=1)
        copy.grid_rowconfigure(1, weight=0)
        copy.grid_rowconfigure(2, weight=1)
        centered = tk.Frame(copy, bg=PANEL)
        centered.grid(row=1, column=0, sticky="ew")
        make_label(centered, "CTF JEOPARDY  /  WORKSPACE", color=GREEN, size=9, bold=True, mono=True, bg=PANEL).pack(anchor="w")
        make_label(centered, "Make space for", color=TEXT, size=42, bold=True, bg=PANEL).pack(anchor="w", pady=(18, 0))
        make_label(centered, "your next breakthrough.", color=GREEN, size=42, bold=True, bg=PANEL).pack(anchor="w")
        make_label(centered, "A modern, focused interface for your CTF workflow.\nSimple by design. Ready for your own logic.", color=MUTED, size=12, bg=PANEL, justify="left").pack(anchor="w", pady=(20, 0))
        actions = tk.Frame(centered, bg=PANEL)
        actions.pack(fill="x", pady=(30, 0))
        make_button(actions, "Open Solver  →", command=lambda: self.show_page("solver"), primary=True, padx=20, pady=13, size=11).pack(side="left")
        make_button(actions, "Window settings", command=lambda: self.show_page("settings"), bg=PANEL_ALT, fg=TEXT, padx=18, pady=13, size=11).pack(side="left", padx=(10, 0))

        visual = tk.Frame(hero_content, bg=PANEL)
        visual.grid(row=0, column=1, sticky="nsew", padx=(25, 0))
        radar = tk.Canvas(visual, width=400, height=340, bg=PANEL, highlightthickness=0, bd=0)
        radar.pack(expand=True)
        cx, cy = 200, 165
        for radius, color in ((150, BORDER), (108, GREEN_MID), (65, BORDER)):
            radar.create_oval(cx-radius, cy-radius, cx+radius, cy+radius, outline=color, width=1)
        radar.create_line(cx-170, cy, cx+170, cy, fill=BORDER)
        radar.create_line(cx, cy-170, cx, cy+170, fill=BORDER)
        radar.create_line(cx-115, cy-115, cx+115, cy+115, fill=BORDER)
        radar.create_line(cx-115, cy+115, cx+115, cy-115, fill=BORDER)
        radar.create_oval(cx-45, cy-45, cx+45, cy+45, fill=GREEN_DARK, outline=GREEN, width=2)
        radar.create_text(cx, cy, text="M", fill=GREEN, font=(FONT, 30, "bold"))
        radar.create_oval(cx+92, cy-70, cx+99, cy-63, fill=GREEN_SOFT, outline=GREEN_SOFT)
        radar.create_text(cx, cy+190, text="MINSTREL  /  IO", fill=FAINT, font=(MONO, 9, "bold"))

        features = tk.Frame(page, bg=BG)
        features.grid(row=1, column=0, sticky="ew", padx=38, pady=(0, 30))
        features.grid_columnconfigure(0, weight=1, uniform="features")
        features.grid_columnconfigure(1, weight=1, uniform="features")
        self._feature_card(features, "01", "Solver", "Preview your Jeopardy challenges.", "solver", 0)
        self._feature_card(features, "02", "Make it yours", "Fullscreen, resolution, and appearance.", "settings", 1)

    def _feature_card(self, parent, number, title, description, page, column):
        card, content = make_panel(parent, bg=PANEL, pad=21)
        card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 9, 9 if column == 0 else 0))
        top = tk.Frame(content, bg=PANEL)
        top.pack(fill="x")
        make_label(top, number, color=GREEN, size=10, bold=True, mono=True, bg=GREEN_DARK, padx=9, pady=6).pack(side="left")
        make_label(top, "WORKSPACE" if page == "solver" else "PERSONALIZE", color=FAINT, size=8, bold=True, mono=True, bg=PANEL).pack(side="left", padx=(10, 0))
        make_label(content, title, color=TEXT, size=19, bold=True, bg=PANEL).pack(anchor="w", pady=(15, 5))
        make_label(content, description, color=MUTED, size=10, bg=PANEL).pack(anchor="w")
        make_button(content, "Open  →", command=lambda: self.show_page(page), bg=PANEL, fg=GREEN, padx=0, pady=4, size=9).pack(anchor="e", pady=(8, 0))
        bind_click(card, lambda: self.show_page(page))

    def _filtered_challenges(self):
        query = self._search_text().lower()
        return [c for c in CHALLENGES if (self.category_filter == "ALL" or c["category"] == self.category_filter)
                and (not query or query in c["name"].lower() or query in c["category"].lower())]

    def _build_solver(self):
        page = self._page()
        page.grid_columnconfigure(0, weight=3, uniform="solver")
        page.grid_columnconfigure(1, weight=2, uniform="solver")
        page.grid_rowconfigure(2, weight=1)
        header = tk.Frame(page, bg=BG)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=38, pady=(32, 20))
        make_label(header, "Solver", color=TEXT, size=32, bold=True, bg=BG).pack(anchor="w")
        make_label(header, "A focused workspace for your CTF challenges. Sample items are for interface preview.", color=MUTED, size=11, bg=BG).pack(anchor="w", pady=(7, 0))

        toolbar, toolbar_content = make_panel(page, bg=PANEL, pad=13)
        toolbar.grid(row=1, column=0, columnspan=2, sticky="ew", padx=38, pady=(0, 20))
        make_label(toolbar_content, "FILTER", color=FAINT, size=9, bold=True, mono=True, bg=PANEL).pack(side="left", padx=(0, 12))
        for category in ("ALL", "WEB", "CRYPTO", "PWN", "REV", "FORENSICS", "OSINT"):
            active = self.category_filter == category
            make_button(toolbar_content, category, command=lambda c=category: self._set_filter(c), primary=active,
                        bg=GREEN_DARK if active else PANEL_ALT, fg=GREEN if active else MUTED,
                        padx=12, pady=8, size=9).pack(side="left", padx=(0, 5))
        make_label(toolbar_content, f"{len(self._filtered_challenges())} RESULTS", color=FAINT, size=9, mono=True, bg=PANEL).pack(side="right")

        listing, listing_content = make_panel(page, bg=PANEL, pad=20)
        listing.grid(row=2, column=0, sticky="nsew", padx=(38, 10))
        detail, detail_content = make_panel(page, bg=PANEL, pad=22)
        detail.grid(row=2, column=1, sticky="nsew", padx=(10, 38))
        make_label(listing_content, "Challenge preview", color=TEXT, size=17, bold=True, bg=PANEL).pack(anchor="w")
        make_label(listing_content, "SAMPLE DATA  /  SELECT AN ITEM TO INSPECT", color=FAINT, size=9, mono=True, bg=PANEL).pack(anchor="w", pady=(6, 15))
        scroll_host, list_content, _canvas = make_scrollable(listing_content, bg=PANEL)
        scroll_host.pack(fill="both", expand=True)
        filtered = self._filtered_challenges()
        if filtered:
            for challenge in filtered:
                row = self._challenge_row(list_content, challenge, CHALLENGES.index(challenge))
                row.pack(fill="x", pady=5)
        else:
            empty, empty_content = make_panel(list_content, bg=PANEL_ALT, pad=24)
            empty.pack(fill="x", pady=18)
            make_label(empty_content, "No items match this filter.", color=TEXT, size=13, bold=True, bg=PANEL_ALT).pack(anchor="w")
            make_label(empty_content, "Try another category or clear the search field above.", color=MUTED, size=10, bg=PANEL_ALT).pack(anchor="w", pady=(7, 0))
        self._build_detail(detail_content)

    def _challenge_row(self, parent, challenge, index):
        selected = index == self.selected_index
        row_bg = GREEN_DARK if selected else PANEL_ALT
        row = tk.Frame(parent, bg=row_bg)
        row.grid_columnconfigure(0, weight=1)
        row.grid_columnconfigure(1, weight=0)
        left = tk.Frame(row, bg=row_bg)
        left.grid(row=0, column=0, sticky="ew", padx=(15, 10), pady=14)
        make_label(left, challenge["name"], color=GREEN_SOFT if selected else TEXT, size=12, bold=True, bg=row_bg).pack(anchor="w")
        make_label(left, challenge["category"], color=GREEN if selected else MUTED, size=9, mono=True, bg=row_bg).pack(anchor="w", pady=(6, 0))
        right = tk.Frame(row, bg=row_bg)
        right.grid(row=0, column=1, padx=(0, 15), pady=14)
        make_label(right, challenge["difficulty"], color=FAINT, size=9, mono=True, bg=row_bg).pack(side="left", padx=(0, 15))
        make_label(right, "●" if selected else "↗", color=GREEN, size=14, bg=row_bg).pack(side="left")
        bind_click(row, lambda i=index: self._select_challenge(i))
        return row

    def _select_challenge(self, index):
        self.selected_index = index
        self.show_page("solver")
        self.status_var.set(f"Selected: {CHALLENGES[index]['name']}")

    def _build_detail(self, parent):
        challenge = CHALLENGES[self.selected_index]
        make_label(parent, "CHALLENGE BRIEF", color=FAINT, size=9, bold=True, mono=True, bg=PANEL).pack(anchor="w")
        make_label(parent, challenge["name"], color=TEXT, size=23, bold=True, bg=PANEL, wraplength=390).pack(anchor="w", pady=(12, 12))
        badges = tk.Frame(parent, bg=PANEL)
        badges.pack(fill="x")
        make_label(badges, challenge["category"], color=GREEN, size=9, bold=True, mono=True, bg=GREEN_DARK, padx=10, pady=6).pack(side="left")
        make_label(badges, challenge["difficulty"], color=MUTED, size=9, mono=True, bg=PANEL_ALT, padx=10, pady=6).pack(side="left", padx=(7, 0))
        make_label(parent, challenge["description"], color=MUTED, size=11, bg=PANEL, wraplength=390, justify="left").pack(anchor="w", pady=(20, 0))
        divider(parent, pady=22)
        make_label(parent, "SOLVER MODULE", color=FAINT, size=9, bold=True, mono=True, bg=PANEL).pack(anchor="w", pady=(0, 10))
        module, module_content = make_panel(parent, bg=PANEL_ALT, border=BORDER, pad=15)
        module.pack(fill="x")
        make_label(module_content, "Your logic, your workflow.", color=GREEN, size=12, bold=True, bg=PANEL_ALT).pack(anchor="w")
        make_label(module_content, "Add your own solving logic in the source project\nwhen you are ready.", color=MUTED, size=10, bg=PANEL_ALT, justify="left").pack(anchor="w", pady=(7, 0))

    def _set_filter(self, category):
        self.category_filter = category
        self.show_page("solver")

    def _build_settings(self):
        page = self._page()
        page.grid_columnconfigure(0, weight=1, uniform="settings")
        page.grid_columnconfigure(1, weight=1, uniform="settings")
        page.grid_rowconfigure(1, weight=1)
        header = tk.Frame(page, bg=BG)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=38, pady=(32, 20))
        make_label(header, "Settings", color=TEXT, size=32, bold=True, bg=BG).pack(anchor="w")
        make_label(header, "Make the workspace comfortable for your display and your workflow.", color=MUTED, size=11, bg=BG).pack(anchor="w", pady=(7, 0))

        display, display_content = make_panel(page, bg=PANEL, pad=25)
        display.grid(row=1, column=0, sticky="nsew", padx=(38, 10), pady=(0, 32))
        appearance, appearance_content = make_panel(page, bg=PANEL, pad=25)
        appearance.grid(row=1, column=1, sticky="nsew", padx=(10, 38), pady=(0, 32))

        make_label(display_content, "DISPLAY & WINDOW", color=FAINT, size=9, bold=True, mono=True, bg=PANEL).pack(anchor="w")
        make_label(display_content, "Resolution", color=TEXT, size=25, bold=True, bg=PANEL).pack(anchor="w", pady=(15, 7))
        make_label(display_content, "Use a preset or enter a custom window size.\nYou can also drag the window edges to resize.", color=MUTED, size=11, bg=PANEL, justify="left").pack(anchor="w")
        current, current_content = make_panel(display_content, bg=PANEL_ALT, pad=16)
        current.pack(fill="x", pady=(23, 18))
        make_label(current_content, "CURRENT WINDOW", color=FAINT, size=8, bold=True, mono=True, bg=PANEL_ALT).pack(anchor="w")
        current_label = make_label(current_content, "", color=GREEN, size=21, bold=True, mono=True, bg=PANEL_ALT)
        current_label.pack(anchor="w", pady=(7, 0))
        current_label.configure(textvariable=self.resolution_var)

        presets = tk.Frame(display_content, bg=PANEL)
        presets.pack(fill="x")
        for index in range(2):
            presets.grid_columnconfigure(index, weight=1, uniform="presets")
        for index, (width, height) in enumerate(RESOLUTION_PRESETS):
            active = self.resolution_var.get() == f"{width} x {height}"
            button = make_button(presets, f"{width} x {height}", command=lambda w=width, h=height: self._apply_preset(w, h),
                                 primary=active, bg=GREEN_DARK if active else PANEL_ALT, fg=GREEN if active else TEXT,
                                 padx=12, pady=12, size=10)
            button.grid(row=index//2, column=index%2, sticky="ew", padx=(0 if index%2 == 0 else 7, 7 if index%2 == 0 else 0), pady=(0, 7))

        divider(display_content, pady=19)
        make_label(display_content, "CUSTOM SIZE", color=FAINT, size=9, bold=True, mono=True, bg=PANEL).pack(anchor="w")
        custom = tk.Frame(display_content, bg=PANEL)
        custom.pack(fill="x", pady=(12, 0))
        for column, (text, variable) in enumerate((("WIDTH", self.width_var), ("HEIGHT", self.height_var))):
            group = tk.Frame(custom, bg=PANEL)
            group.pack(side="left", fill="x", expand=True, padx=(0, 8) if column == 0 else (0, 0))
            make_label(group, text, color=FAINT, size=8, mono=True, bg=PANEL).pack(anchor="w", pady=(0, 6))
            tk.Entry(group, textvariable=variable, bg=PANEL_ALT, fg=TEXT, insertbackground=GREEN, relief="flat", bd=0, font=(MONO, 11)).pack(fill="x", ipady=9)
        make_button(custom, "Apply", command=self._apply_custom, primary=True, padx=15, pady=11, size=10).pack(side="left", padx=(8, 0))
        actions = tk.Frame(display_content, bg=PANEL)
        actions.pack(fill="x", pady=(18, 0))
        make_button(actions, "Use screen size", command=self._use_screen_size, bg=PANEL_ALT, fg=GREEN, padx=14, pady=11, size=10).pack(side="left")
        self._make_fullscreen_button(actions, bg=PANEL_ALT, fg=TEXT, padx=14, pady=11, size=10).pack(side="left", padx=(8, 0))

        make_label(appearance_content, "APPEARANCE", color=FAINT, size=9, bold=True, mono=True, bg=PANEL).pack(anchor="w")
        make_label(appearance_content, "Radium signal", color=TEXT, size=25, bold=True, bg=PANEL).pack(anchor="w", pady=(15, 7))
        make_label(appearance_content, "Bright green on near-black surfaces.\nA high-energy accent with a calm dark workspace.", color=MUTED, size=11, bg=PANEL, justify="left").pack(anchor="w")
        swatches = tk.Frame(appearance_content, bg=PANEL)
        swatches.pack(fill="x", pady=(27, 0))
        for color, selected in ((GREEN_SOFT, False), (GREEN, True), (GREEN_MID, False), (BORDER, False)):
            swatch = tk.Frame(swatches, bg=color, width=38, height=38)
            swatch.pack(side="left", padx=(0, 11))
            if selected:
                swatch.configure(highlightbackground=GREEN_SOFT, highlightthickness=2)
        make_label(appearance_content, "ACCENT  /  #B8FF3D", color=GREEN, size=10, bold=True, mono=True, bg=PANEL).pack(anchor="w", pady=(16, 0))
        divider(appearance_content, pady=26)
        make_label(appearance_content, "ABOUT THIS BUILD", color=FAINT, size=9, bold=True, mono=True, bg=PANEL).pack(anchor="w")
        make_label(appearance_content, "Minstrel.io  /  v0.3\nPython + Tkinter  /  Windows desktop\nResizable interface shell · F11 fullscreen", color=MUTED, size=10, mono=True, bg=PANEL, justify="left").pack(anchor="w", pady=(13, 0))

    def _apply_preset(self, width, height):
        self._set_window_size(width, height)
        self.status_var.set(f"Window size: {width} x {height}")
        self.show_page("settings")

    def _apply_custom(self):
        try:
            width, height = int(self.width_var.get()), int(self.height_var.get())
        except ValueError:
            self.status_var.set("Enter a valid width and height")
            return
        if width < 1100 or height < 700:
            self.status_var.set("Minimum window size: 1100 x 700")
            return
        self._set_window_size(width, height)
        self.status_var.set(f"Window size: {width} x {height}")
        self.show_page("settings")

    def _use_screen_size(self):
        self._set_window_size(self.root.winfo_screenwidth(), self.root.winfo_screenheight())
        self.status_var.set("Window size set to screen size")
        self.show_page("settings")


def main():
    enable_dpi_awareness()
    root = tk.Tk()
    MinstrelApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
