"""Read-only data layer for the 3D "Bestseller Shelf" dashboard.

It opens ``database/publishing.db`` in read-only mode and looks up the tables
and columns it needs by name, so it works with small differences in your
schema (``sold_copies`` vs ``copies_sold`` and so on). If a table or column
can't be found, that section of the dashboard shows an empty state instead of
raising. Nothing in this module ever writes to the database.

If your column names differ from every candidate below, add yours to the
matching ``*_CANDIDATES`` tuple.
"""

from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass, field

CURRENCY_SYMBOL = "₹"

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DB_PATH = os.path.join(PROJECT_ROOT, "database", "publishing.db")

TITLE_CANDIDATES = ("title", "book_title", "name", "book_name")
GENRE_CANDIDATES = ("genre", "category", "book_genre")
SOLD_CANDIDATES = ("sold_copies", "copies_sold", "sold", "units_sold", "total_sold")
PRINTED_CANDIDATES = ("printed_copies", "copies_printed", "printed", "print_run", "total_printed")
PRICE_CANDIDATES = ("price", "list_price", "mrp", "unit_price")
AUTHOR_FK_CANDIDATES = ("author_id", "authorid", "author")
AUTHOR_NAME_CANDIDATES = ("name", "full_name", "author_name")
STATUS_CANDIDATES = ("status", "manuscript_status", "current_status")
PAYMENT_STATUS_CANDIDATES = ("payment_status", "status", "paid_status")
AMOUNT_CANDIDATES = ("royalty_amount", "amount", "total_royalty", "royalty", "total_amount")

PAID_WORDS = ("paid", "complete", "completed", "settled")


@dataclass
class BookStat:
    title: str
    genre: str
    sold: int
    printed: int
    author: str | None = None
    price: float | None = None

    @property
    def sell_through(self) -> float | None:
        if self.printed and self.printed > 0:
            return min(100.0, self.sold * 100.0 / self.printed)
        return None


@dataclass
class DashboardSnapshot:
    books: list[BookStat] = field(default_factory=list)
    total_titles: int = 0
    total_authors: int | None = None
    copies_sold: int = 0
    copies_printed: int = 0
    sales_value: float | None = None
    royalties_pending: float | None = None
    royalties_paid: float | None = None
    manuscript_status: dict[str, int] = field(default_factory=dict)
    royalty_status: dict[str, int] = field(default_factory=dict)
    source: str = "database"
    notes: list[str] = field(default_factory=list)

    @property
    def sell_through(self) -> float | None:
        if self.copies_printed > 0:
            return min(100.0, self.copies_sold * 100.0 / self.copies_printed)
        return None

    def top_books(self, limit: int = 12) -> list[BookStat]:
        return sorted(self.books, key=lambda b: b.sold, reverse=True)[:limit]


# ---------------------------------------------------------------- helpers

def _tables(conn: sqlite3.Connection) -> list[str]:
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    return [r[0] for r in rows]


def _find_table(tables: list[str], *keywords: str, exclude: tuple[str, ...] = ()) -> str | None:
    lowered = {t.lower(): t for t in tables}
    for kw in keywords:  # exact names first ("books"), then substring ("book_details")
        if kw in lowered:
            return lowered[kw]
    for kw in keywords:
        for low, original in lowered.items():
            if kw in low and not any(x in low for x in exclude):
                return original
    return None


def _columns(conn: sqlite3.Connection, table: str) -> list[str]:
    return [r[1] for r in conn.execute(f'PRAGMA table_info("{table}")').fetchall()]


def _pick(columns: list[str], candidates: tuple[str, ...]) -> str | None:
    lowered = {c.lower(): c for c in columns}
    for cand in candidates:
        if cand in lowered:
            return lowered[cand]
    return None


def _q(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def _as_int(value) -> int:
    try:
        return int(float(value or 0))
    except (TypeError, ValueError):
        return 0


def _as_float(value) -> float | None:
    try:
        return None if value is None else float(value)
    except (TypeError, ValueError):
        return None


def _status_label(value) -> str:
    text = str(value).strip() if value is not None else ""
    return text.replace("_", " ").title() if text else "Unknown"


# ---------------------------------------------------------------- loading

def _load_books(conn, tables, snap: DashboardSnapshot) -> None:
    table = _find_table(tables, "books", "book", exclude=("royalt", "manuscript", "log"))
    if not table:
        snap.notes.append("No books table found.")
        return
    cols = _columns(conn, table)
    title = _pick(cols, TITLE_CANDIDATES)
    if not title:
        snap.notes.append(f"Table {table} has no title column.")
        return
    genre = _pick(cols, GENRE_CANDIDATES)
    sold = _pick(cols, SOLD_CANDIDATES)
    printed = _pick(cols, PRINTED_CANDIDATES)
    price = _pick(cols, PRICE_CANDIDATES)

    select = [f"b.{_q(title)}"]
    select.append(f"b.{_q(genre)}" if genre else "NULL")
    select.append(f"b.{_q(sold)}" if sold else "0")
    select.append(f"b.{_q(printed)}" if printed else "0")
    select.append(f"b.{_q(price)}" if price else "NULL")
    join = ""
    author_table = _find_table(tables, "authors", "author", exclude=("book", "royalt", "log"))
    author_fk = _pick(cols, AUTHOR_FK_CANDIDATES)
    if author_table and author_fk:
        a_cols = _columns(conn, author_table)
        a_name = _pick(a_cols, AUTHOR_NAME_CANDIDATES)
        a_id = _pick(a_cols, ("author_id", "id"))
        if a_name and a_id:
            select.append(f"a.{_q(a_name)}")
            join = f" LEFT JOIN {_q(author_table)} a ON a.{_q(a_id)} = b.{_q(author_fk)}"
    if not join:
        select.append("NULL")

    sql = f"SELECT {', '.join(select)} FROM {_q(table)} b{join}"
    for row in conn.execute(sql).fetchall():
        snap.books.append(BookStat(
            title=str(row[0] or "Untitled"),
            genre=str(row[1]).strip() if row[1] else "Uncategorised",
            sold=_as_int(row[2]),
            printed=_as_int(row[3]),
            price=_as_float(row[4]),
            author=str(row[5]) if row[5] else None,
        ))
    snap.total_titles = len(snap.books)
    snap.copies_sold = sum(b.sold for b in snap.books)
    snap.copies_printed = sum(b.printed for b in snap.books)
    if price:
        snap.sales_value = sum((b.price or 0) * b.sold for b in snap.books)
    if not sold:
        snap.notes.append("No sold-copies column found on books.")

    if author_table:
        snap.total_authors = _as_int(conn.execute(f"SELECT COUNT(*) FROM {_q(author_table)}").fetchone()[0])


def _load_manuscripts(conn, tables, snap: DashboardSnapshot) -> None:
    table = _find_table(tables, "manuscripts", "manuscript", exclude=("log",))
    if not table:
        return
    status = _pick(_columns(conn, table), STATUS_CANDIDATES)
    if not status:
        return
    rows = conn.execute(
        f"SELECT {_q(status)}, COUNT(*) FROM {_q(table)} GROUP BY {_q(status)}"
    ).fetchall()
    for value, count in rows:
        label = _status_label(value)
        snap.manuscript_status[label] = snap.manuscript_status.get(label, 0) + int(count)


def _load_royalties(conn, tables, snap: DashboardSnapshot) -> None:
    table = _find_table(tables, "royalties", "royalty", "royalt", exclude=("log",))
    if not table:
        return
    cols = _columns(conn, table)
    status = _pick(cols, PAYMENT_STATUS_CANDIDATES)
    amount = _pick(cols, AMOUNT_CANDIDATES)
    if not status:
        return
    amount_expr = f"SUM({_q(amount)})" if amount else "NULL"
    rows = conn.execute(
        f"SELECT {_q(status)}, COUNT(*), {amount_expr} FROM {_q(table)} GROUP BY {_q(status)}"
    ).fetchall()
    pending = paid = 0.0
    for value, count, total in rows:
        label = _status_label(value)
        snap.royalty_status[label] = snap.royalty_status.get(label, 0) + int(count)
        if label.lower() in PAID_WORDS:
            paid += _as_float(total) or 0.0
        else:
            pending += _as_float(total) or 0.0
    if amount:
        snap.royalties_pending = pending
        snap.royalties_paid = paid


def load_snapshot(db_path: str | None = None) -> DashboardSnapshot:
    """Read everything the dashboard shows. Never writes to the database."""
    path = db_path or DEFAULT_DB_PATH
    if not os.path.exists(path):
        snap = sample_snapshot()
        snap.notes.append(f"Database not found at {path}; showing sample data.")
        return snap

    snap = DashboardSnapshot(source="database")
    uri = "file:" + os.path.abspath(path).replace("\\", "/") + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        tables = _tables(conn)
        for loader in (_load_books, _load_manuscripts, _load_royalties):
            try:
                loader(conn, tables, snap)
            except sqlite3.Error as exc:
                snap.notes.append(f"{loader.__name__[6:]}: {exc}")
    finally:
        conn.close()
    return snap


def sample_snapshot() -> DashboardSnapshot:
    """Illustrative data used only when no database file exists."""
    raw = [
        ("The Salt Archive", "Literary Fiction", 18420, 22000, 499),
        ("Quiet Engines", "Non-Fiction", 15210, 20000, 599),
        ("Night Ferry", "Thriller", 14080, 18000, 399),
        ("Moss & Moon", "Children", 12650, 15000, 299),
        ("A Field Guide to Ruin", "Non-Fiction", 11300, 15000, 649),
        ("Paper Lanterns", "Literary Fiction", 9870, 12000, 449),
        ("The Ninth Witness", "Thriller", 9120, 12000, 399),
        ("Owl Goes North", "Children", 7640, 10000, 299),
        ("Borrowed Rooms", "Literary Fiction", 6210, 9000, 449),
        ("Small Arithmetic", "Non-Fiction", 5480, 8000, 549),
    ]
    books = [BookStat(t, g, s, p, author="Sample Author", price=pr) for t, g, s, p, pr in raw]
    snap = DashboardSnapshot(
        books=books,
        total_titles=len(books),
        total_authors=8,
        copies_sold=sum(b.sold for b in books),
        copies_printed=sum(b.printed for b in books),
        sales_value=sum(b.price * b.sold for b in books),
        royalties_pending=412000.0,
        royalties_paid=1260000.0,
        manuscript_status={"Submitted": 9, "Under Review": 6, "Editing": 5, "Accepted": 3, "Published": 11, "Rejected": 4},
        royalty_status={"Paid": 24, "Pending": 7},
        source="sample",
    )
    return snap


# ---------------------------------------------------------------- formatting

def format_count(n: int | float) -> str:
    return f"{int(round(n)):,}"


def format_compact(n: int | float) -> str:
    n = float(n)
    for size, suffix in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
        if abs(n) >= size:
            return f"{n / size:.1f}".rstrip("0").rstrip(".") + suffix
    return str(int(round(n)))


def format_money(value: float | None) -> str:
    if value is None:
        return "—"
    if CURRENCY_SYMBOL == "₹":
        for size, suffix in ((1e7, " Cr"), (1e5, " L")):
            if abs(value) >= size:
                return f"₹{value / size:.2f}{suffix}"
        return f"₹{value:,.0f}"
    return f"{CURRENCY_SYMBOL}{format_compact(value)}"
