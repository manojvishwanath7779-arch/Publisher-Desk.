"""3D "Bestseller Shelf" dashboard for Publisher Desk.

Everything is drawn on Tkinter Canvas with polygons (front, side and top faces),
so it needs no extra packages beyond the standard library.

    from gui.dashboard_3d import BestsellerShelfDashboard
    view = BestsellerShelfDashboard(parent, admin_username="admin")
    view.pack(fill="both", expand=True)

Interactions
    * hover a book on the shelf to see its title and copies sold
    * click a book to show it in the 3D "Title in focus" panel
    * "Refresh Analytics" re-reads the database
"""

from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont

from gui.dashboard_3d_data import (
    DashboardSnapshot,
    format_compact,
    format_count,
    format_money,
    load_snapshot,
)

try:  # reuse the app's Warm Editorial background when it is available
    from gui.theme import COLORS as _APP_COLORS
except Exception:  # pragma: no cover - theme is optional
    _APP_COLORS = {}

# ------------------------------------------------------------------ palette
IVORY = _APP_COLORS.get("background", "#F4EFE6")
PAPER = "#FFFDF8"
PAPER_2 = "#EFE6D6"
PAPER_3 = "#EBE1CF"
LINE = "#D8CCB6"
INK = "#1F1B16"
MUTED = "#6B6257"
FOREST = "#1F3B2D"
FOREST_2 = "#2A4A3A"
GOLD = "#D9B86A"
IVORY_TEXT = "#F6F1E7"
SOFT_TEXT = "#C9D3C9"
POSITIVE = "#2F5D50"
WOOD = "#6E4B2E"
WOOD_DARK = "#4A321F"
WOOD_TOP = "#8A6240"

GENRE_COLORS = ("#8C2F2B", "#2F5D50", "#2B3A67", "#B7832F", "#5E3A5C", "#3F6E73", "#7A5C2E", "#6B7A3A")

STATUS_COLORS = (
    (("publish",), "#2F5D50"),
    (("paid", "complete", "settled"), "#2F5D50"),
    (("reject", "overdue", "fail", "cancel"), "#8C2F2B"),
    (("accept", "approv"), "#B7832F"),
    (("review", "edit", "progress", "proof"), "#C9A227"),
    (("pending", "unpaid", "due"), "#C9A227"),
    (("submit", "receiv", "new", "draft"), "#7E9A7A"),
)

BOOK_WIDTHS = (44, 38, 48, 40, 52, 36)
DEPTH = 14  # px of the fake 3D side/top faces on the shelf


def shade(hex_color: str, factor: float) -> str:
    """factor < 1 darkens, > 1 lightens (towards white)."""
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    if factor <= 1:
        r, g, b = (int(c * factor) for c in (r, g, b))
    else:
        t = min(1.0, factor - 1)
        r, g, b = (int(c + (255 - c) * t) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def status_color(label: str) -> str:
    low = label.lower()
    for words, color in STATUS_COLORS:
        if any(w in low for w in words):
            return color
    return "#8A8072"


def rounded_rect(canvas: tk.Canvas, x1, y1, x2, y2, r=10, **kw):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    pts = (x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1)
    return canvas.create_polygon(pts, smooth=True, **kw)


class BestsellerShelfDashboard(tk.Frame):
    """Self-contained dashboard page. Safe to embed anywhere in the app."""

    def __init__(self, parent, db_path: str | None = None, admin_username: str | None = None,
                 on_logout=None, **kwargs):
        kwargs.setdefault("bg", IVORY)
        super().__init__(parent, **kwargs)
        self.db_path = db_path
        self.admin_username = admin_username
        self.on_logout = on_logout
        self.snapshot = DashboardSnapshot()
        self.genre_colors: dict[str, str] = {}
        self.focus_index = 0
        self._redraw_jobs: dict[str, str] = {}
        self._tooltip: list[int] = []

        self.fonts = {
            "h1": tkfont.Font(family="Georgia", size=20, weight="bold"),
            "h2": tkfont.Font(family="Georgia", size=15, weight="bold"),
            "value": tkfont.Font(family="Georgia", size=22, weight="bold"),
            "value_sm": tkfont.Font(family="Georgia", size=14, weight="bold"),
            "spine": tkfont.Font(family="Georgia", size=10),
            "cover": tkfont.Font(family="Georgia", size=15, weight="bold"),
            "body": tkfont.Font(family="Segoe UI", size=10),
            "small": tkfont.Font(family="Segoe UI", size=9),
            "tiny_bold": tkfont.Font(family="Segoe UI", size=8, weight="bold"),
            "button": tkfont.Font(family="Segoe UI", size=10, weight="bold"),
        }

        self._build_layout()
        self.refresh()

    # ------------------------------------------------------------ layout
    def _build_layout(self) -> None:
        header = tk.Frame(self, bg=IVORY)
        header.pack(fill="x", padx=24, pady=(20, 8))
        titles = tk.Frame(header, bg=IVORY)
        titles.pack(side="left")
        tk.Label(titles, text="Catalogue Overview", font=self.fonts["h1"], bg=IVORY, fg=INK).pack(anchor="w")
        self.subtitle = tk.Label(titles, text="", font=self.fonts["body"], bg=IVORY, fg=MUTED)
        self.subtitle.pack(anchor="w")

        actions = tk.Frame(header, bg=IVORY)
        actions.pack(side="right")
        if self.on_logout:
            tk.Button(actions, text="Logout", command=self.on_logout, font=self.fonts["button"],
                      bg=IVORY, fg=INK, activebackground=PAPER_2, relief="flat",
                      highlightthickness=1, highlightbackground=LINE, padx=16, pady=8,
                      cursor="hand2").pack(side="right", padx=(8, 0))
        tk.Button(actions, text="Refresh Analytics", command=self.refresh, font=self.fonts["button"],
                  bg=FOREST, fg=IVORY_TEXT, activebackground=FOREST_2, activeforeground=IVORY_TEXT,
                  relief="flat", padx=16, pady=8, cursor="hand2").pack(side="right")

        body = tk.Frame(self, bg=IVORY)
        body.pack(fill="both", expand=True, padx=24, pady=(4, 20))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=0, minsize=340)
        body.rowconfigure(1, weight=1)

        kpi_row = tk.Frame(body, bg=IVORY)
        kpi_row.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 16))
        self.kpi_canvases = []
        for i in range(4):
            kpi_row.columnconfigure(i, weight=1, uniform="kpi")
            c = self._canvas(kpi_row, height=112, bg=IVORY)
            c.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 8, 0 if i == 3 else 8))
            c.bind("<Configure>", lambda e, idx=i: self._schedule(f"kpi{idx}", lambda: self._draw_kpi(idx)))
            self.kpi_canvases.append(c)

        self.shelf = self._canvas(body, bg=PAPER, highlightthickness=1, highlightbackground="#E5DCCB")
        self.shelf.grid(row=1, column=0, sticky="nsew", padx=(0, 16))
        self.shelf.bind("<Configure>", lambda e: self._schedule("shelf", self._draw_shelf))

        self.feature = self._canvas(body, width=340, bg=FOREST)
        self.feature.grid(row=1, column=1, sticky="nsew")
        self.feature.bind("<Configure>", lambda e: self._schedule("feature", self._draw_feature))

        self.pipeline = self._canvas(body, height=170, bg=PAPER, highlightthickness=1,
                                     highlightbackground="#E5DCCB")
        self.pipeline.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(16, 0))
        self.pipeline.bind("<Configure>", lambda e: self._schedule("pipeline", self._draw_pipeline))

    @staticmethod
    def _canvas(parent, **kw) -> tk.Canvas:
        kw.setdefault("highlightthickness", 0)
        kw.setdefault("bd", 0)
        return tk.Canvas(parent, **kw)

    def _schedule(self, key: str, fn) -> None:
        """Coalesce bursts of <Configure> events into one redraw."""
        job = self._redraw_jobs.pop(key, None)
        if job:
            self.after_cancel(job)
        self._redraw_jobs[key] = self.after(30, lambda: (self._redraw_jobs.pop(key, None), fn()))

    # ------------------------------------------------------------ data
    def refresh(self) -> None:
        self.snapshot = load_snapshot(self.db_path)
        genres = []
        for b in self.snapshot.books:
            if b.genre not in genres:
                genres.append(b.genre)
        self.genre_colors = {g: GENRE_COLORS[i % len(GENRE_COLORS)] for i, g in enumerate(genres)}
        self.focus_index = 0

        parts = []
        if self.admin_username:
            parts.append(f"Signed in as {self.admin_username}")
        parts.append("Live database" if self.snapshot.source == "database" else "Sample data (no database found)")
        self.subtitle.configure(text="  ·  ".join(parts))
        self.redraw_all()

    def redraw_all(self) -> None:
        for i in range(4):
            self._draw_kpi(i)
        self._draw_shelf()
        self._draw_feature()
        self._draw_pipeline()

    def _kpis(self):
        s = self.snapshot
        st = s.sell_through
        authors = f"{s.total_authors} authors" if s.total_authors is not None else "Across the catalogue"
        royalty_sub = (f"{format_money(s.royalties_paid)} already paid"
                       if s.royalties_paid is not None else "No royalty amounts recorded")
        return [
            ("Titles in catalogue", format_count(s.total_titles), authors),
            ("Copies sold", format_count(s.copies_sold),
             f"{st:.0f}% of {format_compact(s.copies_printed)} printed" if st is not None else "No print runs recorded"),
            ("Sales value", format_money(s.sales_value),
             "List price × copies sold" if s.sales_value is not None else "No price column found"),
            ("Royalties pending", format_money(s.royalties_pending), royalty_sub),
        ]

    # ------------------------------------------------------------ KPI cards
    def _draw_kpi(self, idx: int) -> None:
        c = self.kpi_canvases[idx]
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 40:
            return
        label, value, sub = self._kpis()[idx]
        off = 5
        # stacked "pages" behind the card give it depth
        rounded_rect(c, 2 * off, 2 * off, w - 1, h - 1, r=8, fill=PAPER_3, outline=LINE)
        rounded_rect(c, off, off, w - 1 - off, h - 1 - off, r=8, fill=PAPER_2, outline=LINE)
        rounded_rect(c, 0, 0, w - 1 - 2 * off, h - 1 - 2 * off, r=8, fill=PAPER, outline="#E5DCCB")
        c.create_text(18, 18, text=label, anchor="nw", font=self.fonts["small"], fill=MUTED)
        c.create_text(18, 38, text=value, anchor="nw", font=self.fonts["value"], fill=INK)
        c.create_text(18, 76, text=sub, anchor="nw", font=self.fonts["small"], fill=POSITIVE,
                      width=max(40, w - 46))

    # ------------------------------------------------------------ the shelf
    def _draw_shelf(self) -> None:
        c = self.shelf
        c.delete("all")
        self._tooltip = []
        w, h = c.winfo_width(), c.winfo_height()
        if w < 120 or h < 160:
            return
        c.create_text(22, 20, text="The Bestseller Shelf", anchor="nw", font=self.fonts["h2"], fill=INK)
        c.create_text(w - 22, 24, text="Book height = copies sold · click a book to focus it",
                      anchor="ne", font=self.fonts["small"], fill=MUTED)

        legend_h = 34
        plank_top = h - legend_h - 40
        left, right = 26, w - 26
        top_limit = 62 + DEPTH

        # plank: top face, front edge, shadow
        c.create_polygon(left - 8, plank_top, right + 8, plank_top, right + 8 + DEPTH, plank_top - DEPTH,
                         left - 8 + DEPTH, plank_top - DEPTH, fill=WOOD_TOP, outline="")
        c.create_rectangle(left - 8, plank_top, right + 8, plank_top + 14, fill=WOOD, outline="")
        c.create_polygon(right + 8, plank_top, right + 8 + DEPTH, plank_top - DEPTH,
                         right + 8 + DEPTH, plank_top + 14 - DEPTH, right + 8, plank_top + 14,
                         fill=WOOD_DARK, outline="")
        c.create_rectangle(left - 8, plank_top + 14, right + 8, plank_top + 22, fill=WOOD_DARK, outline="")

        books = self.snapshot.top_books(14)
        base = plank_top - DEPTH // 2
        if not books:
            c.create_text(w / 2, (top_limit + base) / 2, text="No books yet — add books to fill the shelf.",
                          font=self.fonts["body"], fill=MUTED)
            return

        gap = 10
        widths = [BOOK_WIDTHS[i % len(BOOK_WIDTHS)] for i in range(len(books))]
        avail = right - left - DEPTH
        while books and sum(widths) + gap * (len(books) - 1) > avail and len(books) > 4:
            books, widths = books[:-1], widths[:-1]
        need = sum(widths) + gap * (len(books) - 1)
        scale = min(1.0, avail / need) if need else 1.0
        widths = [max(20, int(bw * scale)) for bw in widths]

        max_sold = max(b.sold for b in books) or 1
        max_h = max(40, base - top_limit)
        min_h = min(90, int(max_h * 0.4))
        x = left
        for i, (book, bw) in enumerate(zip(books, widths)):
            bh = int(min_h + (book.sold / max_sold) * (max_h - min_h))
            self._draw_spine(c, i, book, x, base, bw, bh)
            x += bw + gap

        # genre legend
        lx, ly = left, plank_top + 34
        for genre, color in list(self.genre_colors.items())[:8]:
            label = genre if len(genre) <= 18 else genre[:17] + "…"
            c.create_rectangle(lx, ly - 5, lx + 11, ly + 6, fill=color, outline="")
            item = c.create_text(lx + 17, ly, text=label, anchor="w", font=self.fonts["small"], fill="#4A433B")
            bbox = c.bbox(item)
            lx = (bbox[2] if bbox else lx + 100) + 18
            if lx > right - 80:
                break

    def _draw_spine(self, c: tk.Canvas, i: int, book, x: int, base: int, bw: int, bh: int) -> None:
        color = self.genre_colors.get(book.genre, GENRE_COLORS[0])
        top = base - bh
        tag = f"book{i}"
        selected = i == self.focus_index
        # side face, top face (page block), front spine
        c.create_polygon(x + bw, base, x + bw + DEPTH, base - DEPTH, x + bw + DEPTH, top - DEPTH, x + bw, top,
                         fill=shade(color, 0.62), outline="", tags=(tag,))
        c.create_polygon(x, top, x + DEPTH, top - DEPTH, x + bw + DEPTH, top - DEPTH, x + bw, top,
                         fill="#EDE3D0", outline=shade("#EDE3D0", 0.85), tags=(tag,))
        c.create_rectangle(x, top, x + bw, base, fill=color, outline=GOLD if selected else shade(color, 0.8),
                           width=2 if selected else 1, tags=(tag,))
        c.create_line(x + bw * 0.18, top + 10, x + bw * 0.82, top + 10, fill=GOLD, width=2, tags=(tag,))
        c.create_line(x + bw * 0.18, base - 26, x + bw * 0.82, base - 26, fill=GOLD, width=1, tags=(tag,))

        title = self._fit_text(book.title, self.fonts["spine"], bh - 52)
        c.create_text(x + bw / 2, top + 18 + (bh - 52) / 2, text=title, angle=90,
                      font=self.fonts["spine"], fill="#FFF8EA", tags=(tag,))
        if bw >= 30:
            c.create_text(x + bw / 2, base - 13, text=format_compact(book.sold),
                          font=self.fonts["tiny_bold"], fill="#FFF8EA", tags=(tag,))

        c.tag_bind(tag, "<Enter>", lambda e, b=book: self._show_tooltip(e, b))
        c.tag_bind(tag, "<Leave>", lambda e: self._hide_tooltip())
        c.tag_bind(tag, "<Button-1>", lambda e, idx=i: self._focus_book(idx))

    def _fit_text(self, text: str, font: tkfont.Font, max_px: float) -> str:
        if max_px <= 10:
            return ""
        if font.measure(text) <= max_px:
            return text
        while text and font.measure(text + "…") > max_px:
            text = text[:-1]
        return text.rstrip() + "…" if text else ""

    def _show_tooltip(self, event, book) -> None:
        self._hide_tooltip()
        c = self.shelf
        c.configure(cursor="hand2")
        lines = [book.title, f"{format_count(book.sold)} sold · {book.genre}"]
        if book.author:
            lines.append(book.author)
        text = c.create_text(event.x + 14, event.y - 10, text="\n".join(lines), anchor="sw",
                             font=self.fonts["small"], fill=IVORY_TEXT, justify="left")
        x1, y1, x2, y2 = c.bbox(text)
        if x2 > c.winfo_width() - 6:  # keep the tooltip inside the canvas
            c.move(text, -(x2 - x1) - 28, 0)
            x1, y1, x2, y2 = c.bbox(text)
        bg = rounded_rect(c, x1 - 8, y1 - 6, x2 + 8, y2 + 6, r=6, fill=INK, outline="")
        c.tag_raise(text, bg)
        self._tooltip = [bg, text]

    def _hide_tooltip(self) -> None:
        for item in self._tooltip:
            self.shelf.delete(item)
        self._tooltip = []
        self.shelf.configure(cursor="")

    def _focus_book(self, idx: int) -> None:
        self.focus_index = idx
        self._draw_shelf()
        self._draw_feature()

    # ------------------------------------------------------------ 3D book panel
    def _draw_feature(self) -> None:
        c = self.feature
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 120 or h < 180:
            return
        c.create_text(22, 20, text="Title in focus", anchor="nw", font=self.fonts["h2"], fill=IVORY_TEXT)
        books = self.snapshot.top_books(14)
        if not books:
            c.create_text(w / 2, h / 2, text="Add books to see a title here.", font=self.fonts["body"],
                          fill=SOFT_TEXT)
            return
        idx = min(self.focus_index, len(books) - 1)
        book = books[idx]
        c.create_text(w - 22, 24, text=f"#{idx + 1} best seller", anchor="ne", font=self.fonts["small"],
                      fill=GOLD)

        compact = h < 470  # short window: one row of two tiles
        stats_h = 72 if compact else 150
        room = h - 60 - stats_h - 20
        bh = int(max(70, min(240, room - 30)))
        bw = int(bh * 0.69)
        dx, dy, skew = int(bw * 0.17), int(bw * 0.09), int(bw * 0.07)
        x0 = int((w - bw - dx) / 2)
        y0 = 60 + max(0, int((room - bh - dy) / 2)) + dy
        color = self.genre_colors.get(book.genre, GENRE_COLORS[0])

        # floor shadow
        c.create_oval(x0 - 6, y0 + bh + skew - 8, x0 + bw + dx + 30, y0 + bh + skew + 16,
                      fill=shade(FOREST, 0.6), outline="")
        A = (x0, y0)
        B = (x0 + bw, y0 + skew)
        C = (x0 + bw, y0 + bh + skew)
        D = (x0, y0 + bh)
        Bb = (B[0] + dx, B[1] - dy)
        Cb = (C[0] + dx, C[1] - dy)
        Ab = (A[0] + dx, A[1] - dy)
        # back cover peeking out, page block, top edge, front cover
        c.create_polygon(*Ab, *Bb, *Cb, (D[0] + dx, D[1] - dy), fill=shade(color, 0.55), outline="")
        c.create_polygon(*B, *Bb, *Cb, *C, fill="#F3EAD8", outline="")
        for k in range(1, 9):
            t = k / 9
            c.create_line(B[0] + dx * t, B[1] - dy * t + 3, C[0] + dx * t, C[1] - dy * t - 3,
                          fill="#D8CBB0")
        c.create_polygon(*A, *Ab, *Bb, *B, fill="#E7DCC6", outline="")
        c.create_polygon(*A, *B, *C, *D, fill=color, outline=shade(color, 0.75))
        c.create_line(A[0] + 7, A[1] + 3, D[0] + 7, D[1] - 3, fill=shade(color, 0.7), width=3)

        cx = x0 + bw / 2 + 4
        c.create_text(cx, y0 + 26, text=book.genre.upper()[:22], font=self.fonts["tiny_bold"], fill=GOLD)
        c.create_text(cx, y0 + bh * 0.45, text=book.title, width=bw - 28, justify="center",
                      font=self.fonts["cover"], fill="#FFF8EA")
        if book.author:
            c.create_text(cx, y0 + bh - 22, text=book.author[:26], font=self.fonts["small"], fill="#F0D9B5")

        # stat tiles
        st = book.sell_through
        tiles = [
            ("Copies sold", format_count(book.sold)),
            ("Printed", format_count(book.printed) if book.printed else "—"),
            ("Sell-through", f"{st:.0f}%" if st is not None else "—"),
            ("List price", format_money(book.price) if book.price is not None else "—"),
        ]
        if compact:
            tiles = [tiles[0], tiles[2]]
        ty = h - stats_h - 12
        tw = (w - 44 - 12) / 2
        for k, (label, value) in enumerate(tiles):
            tx = 22 + (k % 2) * (tw + 12)
            yy = ty + (k // 2) * 72
            rounded_rect(c, tx, yy, tx + tw, yy + 62, r=8, fill=FOREST_2, outline="")
            c.create_text(tx + 12, yy + 10, text=label, anchor="nw", font=self.fonts["small"], fill=SOFT_TEXT)
            c.create_text(tx + 12, yy + 30, text=value, anchor="nw", font=self.fonts["value_sm"], fill=IVORY_TEXT)

    # ------------------------------------------------------------ status blocks
    def _draw_pipeline(self) -> None:
        c = self.pipeline
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 200:
            return
        split = int(w * 0.64)
        self._draw_blocks(c, "Manuscript pipeline", self.snapshot.manuscript_status, 22, split - 20, h,
                          "No manuscripts recorded yet.")
        c.create_line(split, 20, split, h - 20, fill="#E5DCCB")
        self._draw_blocks(c, "Royalty payments", self.snapshot.royalty_status, split + 22, w - 22, h,
                          "No royalties generated yet.")

    def _draw_blocks(self, c, title, counts: dict[str, int], x1, x2, h, empty_text) -> None:
        c.create_text(x1, 16, text=title, anchor="nw", font=self.fonts["h2"], fill=INK)
        if not counts:
            c.create_text((x1 + x2) / 2, h / 2 + 10, text=empty_text, font=self.fonts["body"], fill=MUTED)
            return
        items = list(counts.items())[:7]
        slot = (x2 - x1) / len(items)
        bw = int(min(64, slot - DEPTH - 16))
        base = h - 44
        max_c = max(counts.values()) or 1
        max_h = base - 64
        for k, (label, count) in enumerate(items):
            color = status_color(label)
            bx = int(x1 + k * slot + (slot - bw - DEPTH) / 2)
            bh = int(10 + (count / max_c) * (max_h - 10))
            top = base - bh
            c.create_polygon(bx + bw, base, bx + bw + DEPTH, base - DEPTH, bx + bw + DEPTH, top - DEPTH,
                             bx + bw, top, fill=shade(color, 0.62), outline="")
            c.create_polygon(bx, top, bx + DEPTH, top - DEPTH, bx + bw + DEPTH, top - DEPTH, bx + bw, top,
                             fill=shade(color, 1.35), outline="")
            c.create_rectangle(bx, top, bx + bw, base, fill=color, outline="")
            c.create_text(bx + bw / 2, top - DEPTH - 10, text=str(count), font=self.fonts["tiny_bold"], fill=INK)
            name = self._fit_text(label, self.fonts["small"], slot - 6)
            c.create_text(bx + (bw + DEPTH) / 2, base + 16, text=name, font=self.fonts["small"], fill="#4A433B")


# Convenient alias so the view can be swapped in with one import change.
Dashboard3D = BestsellerShelfDashboard
