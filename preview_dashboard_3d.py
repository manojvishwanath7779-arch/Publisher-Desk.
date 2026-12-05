r"""Open the 3D Bestseller Shelf dashboard on its own, without logging in.

    .\.venv\Scripts\python.exe preview_dashboard_3d.py
    .\.venv\Scripts\python.exe preview_dashboard_3d.py --sample

It reads database\\publishing.db in read-only mode; --sample shows built-in
sample data instead.
"""

import sys
import tkinter as tk

from gui.dashboard_3d import BestsellerShelfDashboard

try:
    from gui.theme import COLORS, configure_styles
except Exception:
    COLORS, configure_styles = {}, None


def main() -> None:
    root = tk.Tk()
    root.title("Publisher Desk | 3D Dashboard preview")
    root.geometry("1400x850")
    root.minsize(1100, 700)
    root.configure(bg=COLORS.get("background", "#F4EFE6"))
    if configure_styles:
        configure_styles(root)
    db_path = "__no_database__.db" if "--sample" in sys.argv else None
    BestsellerShelfDashboard(root, db_path=db_path, admin_username="preview").pack(fill="both", expand=True)
    root.mainloop()


if __name__ == "__main__":
    main()
