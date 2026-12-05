import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from database.db_connection import get_connection

from gui.authors_page import AuthorsPage
from gui.books_page import BooksPage
from gui.manuscripts_page import ManuscriptsPage
from gui.royalties_page import RoyaltiesPage
from gui.reports_page import ReportsPage
from gui.backup_page import BackupPage
from gui.change_password_page import ChangePasswordPage
from gui.activity_log_page import ActivityLogPage

from modules.activity_log import (
    get_all_activities,
    record_activity_safely
)

from gui.theme import (
    COLORS,
    FONTS,
    apply_widget_theme,
    configure_styles
)


class Dashboard(tk.Frame):

    def __init__(self, parent, on_logout=None, admin_username=None):

        super().__init__(parent, bg=COLORS["background"])

        self.parent = parent
        self.on_logout = on_logout
        self.admin_username = admin_username

        self.current_page = None
        self.pages = {}
        self.nav_buttons = {}
        self.stat_variables = {}

        self.setup_styles()
        self.create_layout()

        apply_widget_theme(self)

        self.create_pages()
        self.show_page("Dashboard")

    # ==========================================
    # STYLES
    # ==========================================

    def setup_styles(self):
        configure_styles(self)

    # ==========================================
    # MAIN APPLICATION LAYOUT
    # ==========================================

    def create_layout(self):

        self.sidebar = tk.Frame(
            self,
            bg=COLORS["sidebar"],
            width=272
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(
            self.sidebar,
            bg=COLORS["sidebar"]
        )

        brand.pack(
            fill="x",
            padx=24,
            pady=(28, 36)
        )

        tk.Label(
            brand,
            text="PUBLISHER",
            font=FONTS["brand"],
            bg=COLORS["sidebar"],
            fg=COLORS["surface"]
        ).pack(anchor="w")

        tk.Label(
            brand,
            text="DESK  ·  PUBLISHING HOUSE",
            font=FONTS["small"],
            bg=COLORS["sidebar"],
            fg=COLORS["gold_light"]
        ).pack(anchor="w", pady=(4, 0))

        tk.Label(
            self.sidebar,
            text="WORKSPACE",
            font=FONTS["small"],
            bg=COLORS["sidebar"],
            fg=COLORS["sage"]
        ).pack(anchor="w", padx=24, pady=(0, 10))

        navigation_items = [
            ("Dashboard", "Dashboard"),
            ("Authors", "Author Management"),
            ("Books", "Book Management"),
            ("Manuscripts", "Manuscript Tracking"),
            ("Royalties", "Royalty Management"),
            ("Reports", "Reports & Analytics"),
            ("Backup", "Backup & Restore"),
            ("ActivityLog", "Administrator Activity Log"),
        ]

        for page_key, label in navigation_items:

            button = tk.Button(
                self.sidebar,
                text=label,
                font=FONTS["body"],
                bg=COLORS["sidebar"],
                fg=COLORS["surface_raised"],
                activebackground=COLORS["forest_hover"],
                activeforeground=COLORS["gold_light"],
                relief="flat",
                bd=0,
                anchor="w",
                padx=16,
                pady=11,
                cursor="hand2",
                command=lambda key=page_key: self.show_page(key)
            )

            button.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[page_key] = button

        tk.Frame(
            self.sidebar,
            bg=COLORS["forest_hover"],
            height=1
        ).pack(fill="x", padx=20, pady=(22, 14))

        tk.Label(
            self.sidebar,
            text="Book Publishing House",
            font=FONTS["body_bold"],
            bg=COLORS["sidebar"],
            fg=COLORS["surface"]
        ).pack(anchor="w", padx=24)

        tk.Label(
            self.sidebar,
            text="Management System",
            font=FONTS["small"],
            bg=COLORS["sidebar"],
            fg=COLORS["sage"]
        ).pack(anchor="w", padx=24, pady=5)

        # Main area

        self.main_area = tk.Frame(
            self,
            bg=COLORS["background"]
        )

        self.main_area.pack(
            side="right",
            fill="both",
            expand=True
        )

        # Header

        self.header = tk.Frame(
            self.main_area,
            bg=COLORS["surface"],
            height=76
        )

        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        self.page_title = tk.Label(
            self.header,
            text="Dashboard",
            font=FONTS["section"],
            bg=COLORS["surface"],
            fg=COLORS["forest"]
        )

        self.page_title.pack(side="left", padx=28)

        tk.Button(
            self.header,
            text="Logout",
            font=FONTS["button"],
            bg=COLORS["danger_surface"],
            fg=COLORS["error"],
            activebackground=COLORS["danger_surface"],
            relief="flat",
            bd=0,
            padx=16,
            pady=8,
            cursor="hand2",
            command=self.logout
        ).pack(side="right", padx=(8, 22))

        tk.Button(
            self.header,
            text="Change Password",
            font=FONTS["button"],
            bg=COLORS["sage_light"],
            fg=COLORS["forest"],
            activebackground=COLORS["surface_hover"],
            relief="flat",
            bd=0,
            padx=14,
            pady=8,
            cursor="hand2",
            command=self.open_change_password
        ).pack(side="right", padx=6)

        tk.Label(
            self.header,
            text=self.admin_username or "Administrator",
            font=FONTS["body"],
            bg=COLORS["surface"],
            fg=COLORS["text_muted"]
        ).pack(side="right", padx=16)

        self.content = tk.Frame(
            self.main_area,
            bg=COLORS["background"]
        )

        self.content.pack(fill="both", expand=True)

    # ==========================================
    # REGISTER APPLICATION PAGES
    # ==========================================

    def create_pages(self):

        self.pages["Dashboard"] = self.create_home_page()

        self.pages["Authors"] = AuthorsPage(
            self.content,
            self.admin_username
        )

        self.pages["Books"] = BooksPage(
            self.content,
            self.admin_username
        )

        self.pages["Manuscripts"] = ManuscriptsPage(
            self.content,
            self.admin_username
        )

        self.pages["Royalties"] = RoyaltiesPage(
            self.content,
            self.admin_username
        )

        self.pages["Reports"] = ReportsPage(
            self.content
        )

        self.pages["Backup"] = BackupPage(
            self.content,
            self.admin_username
        )

        self.pages["ActivityLog"] = ActivityLogPage(
            self.content
        )

        for page in self.pages.values():

            page.place(
                x=0,
                y=0,
                relwidth=1,
                relheight=1
            )

    # ==========================================
    # DASHBOARD HOME PAGE
    # ==========================================

    def create_home_page(self):

        page = tk.Frame(
            self.content,
            bg=COLORS["background"]
        )

        container = tk.Frame(
            page,
            bg=COLORS["background"]
        )

        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(
            container,
            bg=COLORS["background"],
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=canvas.yview
        )

        canvas.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self.dashboard_canvas = canvas

        self.dashboard_inner = tk.Frame(
            canvas,
            bg=COLORS["background"]
        )

        self.dashboard_window = canvas.create_window(
            (0, 0),
            window=self.dashboard_inner,
            anchor="nw"
        )

        self.dashboard_inner.bind(
            "<Configure>",
            lambda _event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(
                self.dashboard_window,
                width=event.width
            )
        )

        # Mouse-wheel scrolling

        def scroll_dashboard(event):

            if self.current_page != "Dashboard":
                return

            if event.delta:
                canvas.yview_scroll(
                    int(-1 * (event.delta / 120)),
                    "units"
                )

        canvas.bind_all(
            "<MouseWheel>",
            scroll_dashboard
        )

        content = self.dashboard_inner

        # Editorial welcome banner

        hero = tk.Frame(
            content,
            bg=COLORS["sidebar"],
            padx=25,
            pady=20,
            highlightbackground=COLORS["forest_hover"],
            highlightthickness=1
        )

        hero.pack(
            fill="x",
            padx=30,
            pady=(24, 18)
        )

        hero_copy = tk.Frame(
            hero,
            bg=COLORS["sidebar"]
        )

        hero_copy.pack(
            side="left",
            fill="x",
            expand=True
        )

        tk.Label(
            hero_copy,
            text="THE PUBLISHING HOUSE WORKSPACE",
            font=("Segoe UI", 8, "bold"),
            bg=COLORS["sidebar"],
            fg=COLORS["gold_light"]
        ).pack(anchor="w")

        tk.Label(
            hero_copy,
            text="Welcome to Publisher Desk",
            font=("Georgia", 21, "bold"),
            bg=COLORS["sidebar"],
            fg=COLORS["surface"]
        ).pack(anchor="w", pady=(5, 3))

        tk.Label(
            hero_copy,
            text="Bring authors, manuscripts, books and royalties together.",
            font=FONTS["body"],
            bg=COLORS["sidebar"],
            fg=COLORS["sage_light"]
        ).pack(anchor="w")

        hero_actions = tk.Frame(
            hero,
            bg=COLORS["sidebar"]
        )

        hero_actions.pack(
            side="right",
            padx=(12, 0)
        )

        tk.Label(
            hero_actions,
            text="DREAM  ·  CREATE  ·  PUBLISH",
            font=("Segoe UI", 8, "bold"),
            bg=COLORS["sidebar"],
            fg=COLORS["gold_light"]
        ).pack(anchor="e", pady=(0, 9))

        ttk.Button(
            hero_actions,
            text="Refresh Analytics",
            command=self.refresh_analytics
        ).pack(anchor="e")

        # KPI cards

        self.stats_frame = tk.Frame(
            content,
            bg=COLORS["background"]
        )

        self.stats_frame.pack(
            fill="x",
            padx=23,
            pady=(0, 20)
        )

        statistics = [
            ("Total Authors", "authors", COLORS["forest"]),
            ("Total Books", "books", COLORS["gold"]),
            ("Published Books", "published", COLORS["success"]),
            ("Pending Royalties", "pending_royalty", COLORS["warning"]),
        ]

        for index, (title, key, color) in enumerate(statistics):

            card = tk.Frame(
                self.stats_frame,
                bg=COLORS["surface"],
                padx=17,
                pady=14,
                highlightbackground=COLORS["border_subtle"],
                highlightthickness=1
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=7,
                pady=4
            )

            tk.Frame(
                card,
                bg=color,
                height=4
            ).pack(fill="x", pady=(0, 11))

            tk.Label(
                card,
                text=title.upper(),
                font=FONTS["small"],
                bg=COLORS["surface"],
                fg=COLORS["text_muted"]
            ).pack(anchor="w")

            variable = tk.StringVar(value="0")
            self.stat_variables[key] = variable

            tk.Label(
                card,
                textvariable=variable,
                font=("Georgia", 23, "bold"),
                bg=COLORS["surface"],
                fg=color
            ).pack(anchor="w", pady=(7, 0))

            self.stats_frame.columnconfigure(
                index,
                weight=1,
                uniform="kpi"
            )

        # Analytics heading

        section = tk.Frame(
            content,
            bg=COLORS["background"]
        )

        section.pack(
            fill="x",
            padx=30,
            pady=(0, 7)
        )

        tk.Label(
            section,
            text="Publishing Analytics",
            font=FONTS["section"],
            bg=COLORS["background"],
            fg=COLORS["forest"]
        ).pack(side="left")

        tk.Label(
            section,
            text="A live view of your catalogue and operations",
            font=FONTS["small"],
            bg=COLORS["background"],
            fg=COLORS["text_subtle"]
        ).pack(side="right")

        # Chart layout

        self.charts_frame = tk.Frame(
            content,
            bg=COLORS["background"]
        )

        self.charts_frame.pack(
            fill="x",
            padx=23
        )

        for column in range(2):
            self.charts_frame.columnconfigure(
                column,
                weight=1,
                uniform="chart"
            )

        for row in range(2):
            self.charts_frame.rowconfigure(
                row,
                weight=1,
                uniform="chartrow"
            )

        self.genre_chart = self.create_chart_panel(
            self.charts_frame,
            "Book Genre Distribution",
            0,
            0
        )

        self.manuscript_chart = self.create_chart_panel(
            self.charts_frame,
            "Manuscript Status Overview",
            0,
            1
        )

        self.royalty_chart = self.create_chart_panel(
            self.charts_frame,
            "Royalty Payment Status",
            1,
            0
        )

        self.sales_chart = self.create_chart_panel(
            self.charts_frame,
            "Printed Copies vs Sold Copies",
            1,
            1
        )

        # Recent activity and quick access

        lower = tk.Frame(
            content,
            bg=COLORS["background"]
        )

        lower.pack(
            fill="x",
            padx=23,
            pady=(14, 25)
        )

        lower.columnconfigure(0, weight=3, uniform="lower")
        lower.columnconfigure(1, weight=2, uniform="lower")
        lower.rowconfigure(0, weight=1)

        activity_panel = tk.Frame(
            lower,
            bg=COLORS["surface"],
            padx=18,
            pady=16,
            highlightbackground=COLORS["border_subtle"],
            highlightthickness=1
        )

        activity_panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 8)
        )

        activity_heading = tk.Frame(
            activity_panel,
            bg=COLORS["surface"]
        )

        activity_heading.pack(
            fill="x",
            pady=(0, 10)
        )

        tk.Label(
            activity_heading,
            text="Recent Administrator Activity",
            font=FONTS["section"],
            bg=COLORS["surface"],
            fg=COLORS["forest"]
        ).pack(side="left")

        tk.Button(
            activity_heading,
            text="View log  →",
            font=FONTS["small"],
            bg=COLORS["surface"],
            fg=COLORS["gold"],
            relief="flat",
            bd=0,
            cursor="hand2",
            command=lambda: self.show_page("ActivityLog")
        ).pack(side="right")

        self.activity_list = tk.Frame(
            activity_panel,
            bg=COLORS["surface"]
        )

        self.activity_list.pack(fill="x")

        self.refresh_recent_activities()

        # Quick access

        quick = tk.Frame(
            lower,
            bg=COLORS["surface"],
            padx=18,
            pady=16,
            highlightbackground=COLORS["border_subtle"],
            highlightthickness=1
        )

        quick.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(8, 0)
        )

        tk.Label(
            quick,
            text="Quick Access",
            font=FONTS["section"],
            bg=COLORS["surface"],
            fg=COLORS["forest"]
        ).pack(anchor="w", pady=(0, 10))

        quick_items = [
            ("Manage Authors", "Authors"),
            ("Manage Books", "Books"),
            ("Track Manuscripts", "Manuscripts"),
            ("Manage Royalties", "Royalties"),
            ("Reports & Analytics", "Reports"),
            ("Backup & Restore", "Backup"),
        ]

        quick_grid = tk.Frame(
            quick,
            bg=COLORS["surface"]
        )

        quick_grid.pack(fill="x")

        for index, (label, key) in enumerate(quick_items):

            ttk.Button(
                quick_grid,
                text=label,
                command=lambda page_key=key: self.show_page(page_key)
            ).grid(
                row=index // 2,
                column=index % 2,
                padx=5,
                pady=5,
                sticky="ew"
            )

        for column in range(2):
            quick_grid.columnconfigure(
                column,
                weight=1,
                uniform="quick"
            )

        apply_widget_theme(page)

        return page

    # ==========================================
    # RECENT ADMINISTRATOR ACTIVITY
    # ==========================================

    def refresh_recent_activities(self):

        if not hasattr(self, "activity_list"):
            return

        for child in self.activity_list.winfo_children():
            child.destroy()

        try:
            activities = get_all_activities()[:5]

        except Exception:
            activities = []

        if not activities:

            tk.Label(
                self.activity_list,
                text="No administrator activity recorded yet.",
                font=FONTS["body"],
                bg=COLORS["surface"],
                fg=COLORS["text_muted"],
                pady=14
            ).pack(anchor="w")

            return

        for index, record in enumerate(activities):

            _log_id, username, action, details, activity_time = record

            row = tk.Frame(
                self.activity_list,
                bg=COLORS["surface"]
            )

            row.pack(fill="x", pady=5)

            marker = (
                COLORS["gold"]
                if index == 0
                else COLORS["sage"]
            )

            tk.Frame(
                row,
                bg=marker,
                width=3
            ).pack(
                side="left",
                fill="y",
                padx=(0, 10)
            )

            text = tk.Frame(
                row,
                bg=COLORS["surface"]
            )

            text.pack(
                side="left",
                fill="x",
                expand=True
            )

            tk.Label(
                text,
                text=f"{str(action).replace('_', ' ').title()}  ·  {username}",
                font=FONTS["body_bold"],
                bg=COLORS["surface"],
                fg=COLORS["forest"],
                anchor="w"
            ).pack(fill="x")

            summary = (details or "").strip()

            tk.Label(
                text,
                text=summary or "No additional details",
                font=FONTS["small"],
                bg=COLORS["surface"],
                fg=COLORS["text_muted"],
                anchor="w",
                wraplength=420,
                justify="left"
            ).pack(fill="x", pady=(2, 0))

            tk.Label(
                row,
                text=str(activity_time),
                font=FONTS["small"],
                bg=COLORS["surface"],
                fg=COLORS["text_subtle"]
            ).pack(side="right", padx=(8, 0))

    # ==========================================
    # CHART PANEL
    # ==========================================

    def create_chart_panel(self, parent, title, row, column):

        panel = tk.Frame(
            parent,
            bg=COLORS["surface"],
            highlightbackground=COLORS["border_subtle"],
            highlightthickness=1
        )

        panel.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=7,
            pady=7
        )

        tk.Label(
            panel,
            text=title,
            font=FONTS["section"],
            bg=COLORS["surface"],
            fg=COLORS["forest"]
        ).pack(
            anchor="w",
            padx=16,
            pady=(13, 3)
        )

        figure = Figure(
            figsize=(5, 2.05),
            dpi=100,
            facecolor=COLORS["surface"]
        )

        figure.add_subplot(111)

        chart = FigureCanvasTkAgg(
            figure,
            master=panel
        )

        chart.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(4, 11)
        )

        return chart

    # ==========================================
    # BAR CHART
    # ==========================================

    def draw_bar_chart(
        self,
        canvas,
        records,
        color=COLORS["gold"]
    ):

        axis = canvas.figure.axes[0]

        axis.clear()

        canvas.figure.set_facecolor(
            COLORS["surface"]
        )

        axis.set_facecolor(
            COLORS["surface_raised"]
        )

        if not records:

            axis.set_axis_off()

            axis.text(
                0.5,
                0.5,
                "No data available",
                ha="center",
                va="center",
                color=COLORS["text_muted"],
                fontsize=10,
                transform=axis.transAxes
            )

            canvas.draw_idle()
            return

        labels = [
            str(label)
            for label, _ in records
        ]

        values = [
            float(value or 0)
            for _, value in records
        ]

        positions = list(range(len(records)))

        maximum = max(max(values), 1)

        bars = axis.barh(
            positions,
            values,
            color=color,
            height=0.58,
            edgecolor=COLORS["border"],
            linewidth=0.6
        )

        axis.set_yticks(
            positions,
            labels=labels
        )

        axis.invert_yaxis()

        axis.set_xlim(
            0,
            maximum * 1.22
        )

        axis.grid(
            axis="x",
            color=COLORS["border_subtle"],
            linewidth=0.7
        )

        axis.set_axisbelow(True)

        axis.tick_params(
            axis="both",
            colors=COLORS["text_muted"],
            labelsize=8,
            length=0,
            pad=7
        )

        for spine in axis.spines.values():
            spine.set_visible(False)

        for bar, value in zip(bars, values):

            axis.text(
                value + maximum * 0.02,
                bar.get_y() + bar.get_height() / 2,
                f"{value:,.0f}",
                va="center",
                color=COLORS["text"],
                fontsize=8,
                fontweight="bold"
            )

        canvas.figure.tight_layout(pad=1.35)
        canvas.draw_idle()

    # ==========================================
    # PRINTED VS SOLD CHART
    # ==========================================

    def draw_copies_chart(self, canvas, printed, sold):

        axis = canvas.figure.axes[0]

        axis.clear()

        canvas.figure.set_facecolor(
            COLORS["surface"]
        )

        axis.set_facecolor(
            COLORS["surface_raised"]
        )

        printed = float(printed or 0)
        sold = float(sold or 0)

        if printed == 0 and sold == 0:

            axis.set_axis_off()

            axis.text(
                0.5,
                0.5,
                "No copy data available",
                ha="center",
                va="center",
                color=COLORS["text_muted"],
                fontsize=10,
                transform=axis.transAxes
            )

            canvas.draw_idle()
            return

        values = [printed, sold]
        labels = ["Printed", "Sold"]

        chart_colors = [
            COLORS["forest"],
            COLORS["mustard"]
        ]

        positions = [0, 1]

        maximum = max(max(values), 1)

        bars = axis.barh(
            positions,
            values,
            color=chart_colors,
            height=0.55,
            edgecolor=COLORS["border"],
            linewidth=0.6
        )

        axis.set_yticks(
            positions,
            labels=labels
        )

        axis.invert_yaxis()

        axis.set_xlim(
            0,
            maximum * 1.22
        )

        axis.grid(
            axis="x",
            color=COLORS["border_subtle"],
            linewidth=0.7
        )

        axis.set_axisbelow(True)

        axis.tick_params(
            axis="both",
            colors=COLORS["text_muted"],
            labelsize=9,
            length=0
        )

        for spine in axis.spines.values():
            spine.set_visible(False)

        for bar, value in zip(bars, values):

            axis.text(
                value + maximum * 0.02,
                bar.get_y() + bar.get_height() / 2,
                f"{value:,.0f}",
                va="center",
                color=COLORS["text"],
                fontsize=8,
                fontweight="bold"
            )

        canvas.figure.tight_layout(pad=1.35)
        canvas.draw_idle()

    # ==========================================
    # FETCH ANALYTICS FROM SQLITE
    # ==========================================

    def get_analytics_data(self):

        connection = get_connection()

        try:

            cursor = connection.cursor()

            cursor.execute(
                "SELECT COUNT(*) FROM authors"
            )

            authors = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM books"
            )

            books = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM books
                WHERE editorial_status = 'Published'
            """)

            published = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COALESCE(SUM(amount_due), 0)
                FROM royalties
                WHERE payment_status = 'Pending'
            """)

            pending_royalty = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COALESCE(genre, 'Unspecified'), COUNT(*)
                FROM books
                GROUP BY genre
                ORDER BY COUNT(*) DESC
            """)

            genres = cursor.fetchall()

            cursor.execute("""
                SELECT
                    COALESCE(editorial_status, 'Unspecified'),
                    COUNT(*)
                FROM books
                GROUP BY editorial_status
                ORDER BY COUNT(*) DESC
            """)

            manuscript_status = cursor.fetchall()

            cursor.execute("""
                SELECT payment_status, COUNT(*)
                FROM royalties
                GROUP BY payment_status
                ORDER BY payment_status
            """)

            royalty_status = cursor.fetchall()

            cursor.execute("""
                SELECT
                    COALESCE(SUM(print_copies), 0),
                    COALESCE(SUM(sold_copies), 0)
                FROM books
            """)

            copies = cursor.fetchone()

            return {
                "authors": authors,
                "books": books,
                "published": published,
                "pending_royalty": pending_royalty,
                "genres": genres,
                "manuscript_status": manuscript_status,
                "royalty_status": royalty_status,
                "printed": copies[0],
                "sold": copies[1]
            }

        finally:
            connection.close()

    # ==========================================
    # REFRESH ANALYTICS
    # ==========================================

    def refresh_analytics(self):

        try:

            data = self.get_analytics_data()

            self.stat_variables["authors"].set(
                str(data["authors"])
            )

            self.stat_variables["books"].set(
                str(data["books"])
            )

            self.stat_variables["published"].set(
                str(data["published"])
            )

            self.stat_variables["pending_royalty"].set(
                f"₹{data['pending_royalty']:,.2f}"
            )

            self.draw_bar_chart(
                self.genre_chart,
                data["genres"],
                COLORS["gold"]
            )

            self.draw_bar_chart(
                self.manuscript_chart,
                data["manuscript_status"],
                COLORS["sage"]
            )

            self.draw_bar_chart(
                self.royalty_chart,
                data["royalty_status"],
                COLORS["forest"]
            )

            self.draw_copies_chart(
                self.sales_chart,
                data["printed"],
                data["sold"]
            )

            self.refresh_recent_activities()

        except Exception as error:

            messagebox.showerror(
                "Dashboard Error",
                f"Unable to refresh dashboard analytics:\n\n{error}"
            )

    def refresh_statistics(self):
        self.refresh_analytics()

    # ==========================================
    # NAVIGATION
    # ==========================================

    def show_page(self, page_key):

        if page_key not in self.pages:
            return

        self.current_page = page_key

        self.pages[page_key].tkraise()

        self.page_title.config(
            text=(
                "Dashboard"
                if page_key == "Dashboard"
                else self.get_page_title(page_key)
            )
        )

        # Highlight active navigation item

        for key, button in self.nav_buttons.items():

            if key == page_key:

                setattr(
                    button,
                    "_publisher_theme_normal_bg",
                    COLORS["forest_hover"]
                )

                button.config(
                    bg=COLORS["forest_hover"],
                    fg=COLORS["gold_light"],
                    font=("Segoe UI", 9, "bold")
                )

            else:

                setattr(
                    button,
                    "_publisher_theme_normal_bg",
                    COLORS["sidebar"]
                )

                button.config(
                    bg=COLORS["sidebar"],
                    fg=COLORS["surface_raised"],
                    font=("Segoe UI", 9)
                )

        # Refresh selected module

        if page_key == "Dashboard":

            self.dashboard_canvas.yview_moveto(0)
            self.refresh_analytics()

        elif page_key == "Authors":

            self.pages[page_key].load_authors()

        elif page_key == "Books":

            self.pages[page_key].load_authors()
            self.pages[page_key].load_books()

        elif page_key == "Manuscripts":

            self.pages[page_key].load_manuscripts()

        elif page_key == "Royalties":

            self.pages[page_key].load_books()
            self.pages[page_key].load_royalties()
            self.pages[page_key].refresh_summary()

        elif page_key == "Reports":

            self.pages[page_key].load_report()

        elif page_key == "Backup":

            pass

        elif page_key == "ActivityLog":

            self.pages[page_key].load_activities()

    # ==========================================
    # PAGE TITLES
    # ==========================================

    def get_page_title(self, page_key):

        titles = {
            "Authors": "Author Management",
            "Books": "Book Management",
            "Manuscripts": "Manuscript Tracking",
            "Royalties": "Royalty Management",
            "Reports": "Reports & Analytics",
            "Backup": "Database Backup & Restore",
            "ActivityLog": "Administrator Activity Log"
        }

        return titles.get(page_key, page_key)

    # ==========================================
    # LOGOUT
    # ==========================================

    def logout(self):

        if not self.on_logout:
            return

        confirm = messagebox.askyesno(
            "Confirm Logout",
            "Are you sure you want to logout?"
        )

        if confirm:

            record_activity_safely(
                self.admin_username,
                "LOGOUT",
                "Administrator logged out of Publisher Desk"
            )

            self.on_logout()

    # ==========================================
    # CHANGE PASSWORD
    # ==========================================

    def open_change_password(self):

        if not self.admin_username:

            messagebox.showerror(
                "Account Error",
                "Unable to identify the logged-in administrator."
            )

            return

        ChangePasswordPage(
            self.parent,
            self.admin_username
        )