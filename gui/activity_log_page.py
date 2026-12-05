
import tkinter as tk
from tkinter import ttk, messagebox

from modules.activity_log import ACTIVITY_TYPES, get_all_activities
from gui.theme import apply_widget_theme


class ActivityLogPage(tk.Frame):

    def __init__(self, parent):

        super().__init__(parent, bg="#F1F5F9")

        self.activities = []

        self.create_widgets()
        apply_widget_theme(self)
        self.load_activities()

    # ==========================================
    # PAGE INTERFACE
    # ==========================================

    def create_widgets(self):

        container = tk.Frame(
            self,
            bg="#F1F5F9",
            padx=25,
            pady=25
        )

        container.pack(fill="both", expand=True)

        # Heading

        heading = tk.Frame(
            container,
            bg="#F1F5F9"
        )

        heading.pack(fill="x", pady=(0, 20))

        tk.Label(
            heading,
            text="Administrator Activity Log",
            font=("Segoe UI", 21, "bold"),
            bg="#F1F5F9",
            fg="#172B4D"
        ).pack(anchor="w")

        tk.Label(
            heading,
            text="Monitor administrator login, logout and account activities.",
            font=("Segoe UI", 10),
            bg="#F1F5F9",
            fg="#64748B"
        ).pack(anchor="w", pady=5)

        # Summary cards

        self.summary_frame = tk.Frame(
            container,
            bg="#F1F5F9"
        )

        self.summary_frame.pack(fill="x", pady=(0, 20))

        self.total_var = tk.StringVar(value="0")
        self.login_var = tk.StringVar(value="0")
        self.logout_var = tk.StringVar(value="0")
        self.password_var = tk.StringVar(value="0")

        summary_items = [
            ("Total Activities", self.total_var, "#2563EB"),
            ("Logins", self.login_var, "#15803D"),
            ("Logouts", self.logout_var, "#C2410C"),
            ("Password Changes", self.password_var, "#7C3AED")
        ]

        for index, (title, variable, color) in enumerate(summary_items):

            card = tk.Frame(
                self.summary_frame,
                bg="white",
                padx=18,
                pady=15,
                highlightbackground="#E2E8F0",
                highlightthickness=1
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=6
            )

            tk.Label(
                card,
                text=title,
                font=("Segoe UI", 9),
                bg="white",
                fg="#64748B"
            ).pack(anchor="w")

            tk.Label(
                card,
                textvariable=variable,
                font=("Segoe UI", 21, "bold"),
                bg="white",
                fg=color
            ).pack(anchor="w", pady=(7, 0))

            self.summary_frame.columnconfigure(
                index,
                weight=1
            )

        # Search and filter section

        filter_frame = tk.Frame(
            container,
            bg="white",
            padx=15,
            pady=15
        )

        filter_frame.pack(fill="x", pady=(0, 15))

        tk.Label(
            filter_frame,
            text="Search Activities",
            font=("Segoe UI", 9, "bold"),
            bg="white",
            fg="#334155"
        ).grid(row=0, column=0, sticky="w", padx=(0, 10))

        self.search_var = tk.StringVar()

        self.search_entry = tk.Entry(
            filter_frame,
            textvariable=self.search_var,
            font=("Segoe UI", 10),
            bg="#F8FAFC",
            fg="#0F172A",
            relief="solid",
            bd=1
        )

        self.search_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=(0, 15),
            ipady=7
        )

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.apply_filters()
        )

        tk.Label(
            filter_frame,
            text="Activity Type",
            font=("Segoe UI", 9, "bold"),
            bg="white",
            fg="#334155"
        ).grid(row=0, column=1, sticky="w", padx=(0, 10))

        self.activity_filter = tk.StringVar(value="All Activities")

        self.activity_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.activity_filter,
            values=("All Activities", *ACTIVITY_TYPES),
            state="readonly",
            font=("Segoe UI", 9),
            width=20
        )

        self.activity_combo.grid(
            row=1,
            column=1,
            padx=(0, 15),
            sticky="ew",
            ipady=4
        )

        self.activity_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.apply_filters()
        )

        ttk.Button(
            filter_frame,
            text="Refresh",
            command=self.load_activities
        ).grid(
            row=1,
            column=2,
            padx=5,
            ipady=4
        )

        ttk.Button(
            filter_frame,
            text="Clear Filters",
            command=self.clear_filters
        ).grid(
            row=1,
            column=3,
            padx=5,
            ipady=4
        )

        filter_frame.columnconfigure(0, weight=1)

        # Activity table section

        table_frame = tk.Frame(
            container,
            bg="white",
            padx=15,
            pady=15
        )

        table_frame.pack(
            fill="both",
            expand=True
        )

        tk.Label(
            table_frame,
            text="Activity History",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg="#172B4D"
        ).pack(anchor="w", pady=(0, 12))

        tree_container = tk.Frame(
            table_frame,
            bg="white"
        )

        tree_container.pack(
            fill="both",
            expand=True
        )

        columns = (
            "log_id",
            "username",
            "action",
            "details",
            "activity_time"
        )

        self.activity_tree = ttk.Treeview(
            tree_container,
            columns=columns,
            show="headings",
            height=15
        )

        self.activity_tree.heading(
            "log_id",
            text="ID"
        )

        self.activity_tree.heading(
            "username",
            text="Administrator"
        )

        self.activity_tree.heading(
            "action",
            text="Activity Type"
        )

        self.activity_tree.heading(
            "details",
            text="Description"
        )

        self.activity_tree.heading(
            "activity_time",
            text="Date & Time"
        )

        self.activity_tree.column(
            "log_id",
            width=55,
            anchor="center"
        )

        self.activity_tree.column(
            "username",
            width=150,
            anchor="center"
        )

        self.activity_tree.column(
            "action",
            width=170,
            anchor="center"
        )

        self.activity_tree.column(
            "details",
            width=400,
            anchor="w"
        )

        self.activity_tree.column(
            "activity_time",
            width=180,
            anchor="center"
        )

        vertical_scrollbar = ttk.Scrollbar(
            tree_container,
            orient="vertical",
            command=self.activity_tree.yview
        )

        horizontal_scrollbar = ttk.Scrollbar(
            tree_container,
            orient="horizontal",
            command=self.activity_tree.xview
        )

        self.activity_tree.configure(
            yscrollcommand=vertical_scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        self.activity_tree.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        vertical_scrollbar.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        horizontal_scrollbar.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        tree_container.rowconfigure(0, weight=1)
        tree_container.columnconfigure(0, weight=1)

        # Result count

        self.result_label = tk.Label(
            table_frame,
            text="Showing 0 activities",
            font=("Segoe UI", 9),
            bg="white",
            fg="#64748B"
        )

        self.result_label.pack(
            anchor="w",
            pady=(10, 0)
        )

    # ==========================================
    # LOAD ACTIVITIES
    # ==========================================

    def load_activities(self):

        try:

            self.activities = get_all_activities()
            activity_types = list(ACTIVITY_TYPES)
            for row in self.activities:
                if row[2] not in activity_types:
                    activity_types.append(row[2])

            self.activity_combo.configure(
                values=("All Activities", *activity_types)
            )

            self.update_summary()
            self.apply_filters()

        except Exception as error:

            messagebox.showerror(
                "Activity Log Error",
                f"Unable to load activity records:\n\n{error}",
                parent=self
            )

    # ==========================================
    # UPDATE SUMMARY CARDS
    # ==========================================

    def update_summary(self):

        total = len(self.activities)

        logins = sum(
            1 for row in self.activities
            if row[2] == "LOGIN"
        )

        logouts = sum(
            1 for row in self.activities
            if row[2] == "LOGOUT"
        )

        password_changes = sum(
            1 for row in self.activities
            if row[2] == "PASSWORD_CHANGE"
        )

        self.total_var.set(str(total))
        self.login_var.set(str(logins))
        self.logout_var.set(str(logouts))
        self.password_var.set(str(password_changes))

    # ==========================================
    # SEARCH AND FILTER
    # ==========================================

    def apply_filters(self):

        search_text = self.search_var.get().strip().lower()

        selected_activity = self.activity_filter.get()

        self.activity_tree.delete(
            *self.activity_tree.get_children()
        )

        filtered_records = []

        for row in self.activities:

            log_id, username, action, details, activity_time = row

            if (
                selected_activity != "All Activities"
                and action != selected_activity
            ):
                continue

            searchable_text = " ".join(
                str(value or "")
                for value in row
            ).lower()

            if search_text and search_text not in searchable_text:
                continue

            filtered_records.append(row)

        for row in filtered_records:

            self.activity_tree.insert(
                "",
                "end",
                values=row
            )

        self.result_label.config(
            text=f"Showing {len(filtered_records)} of {len(self.activities)} activities"
        )

    # ==========================================
    # CLEAR FILTERS
    # ==========================================

    def clear_filters(self):

        self.search_var.set("")
        self.activity_filter.set("All Activities")

        self.apply_filters()
