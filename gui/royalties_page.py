
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sqlite3
import math

from gui.theme import COLORS, apply_widget_theme
from modules.royalty_management import (
    get_published_books,
    add_royalty,
    get_all_royalties,
    update_payment_status,
    search_royalties,
    get_royalty_summary
)
from modules.activity_log import record_activity_safely


class RoyaltiesPage(tk.Frame):

    def __init__(self, parent, admin_username=None):
        super().__init__(parent, bg="#F4F6FA")

        self.admin_username = admin_username
        self.book_map = {}
        self.selected_royalty_id = None

        self.create_widgets()
        apply_widget_theme(self)
        self.load_books()
        self.load_royalties()
        self.refresh_summary()

    # ==========================================
    # CREATE GUI
    # ==========================================

    def create_widgets(self):

        tk.Label(
            self,
            text="Royalty Management",
            font=("Segoe UI", 22, "bold"),
            bg="#F4F6FA",
            fg="#172B4D"
        ).pack(anchor="w", padx=25, pady=(20, 5))

        tk.Label(
            self,
            text="Calculate quarterly author earnings and manage royalty payments",
            font=("Segoe UI", 10),
            bg="#F4F6FA",
            fg="#64748B"
        ).pack(anchor="w", padx=25)

        # Summary cards
        summary_frame = tk.Frame(self, bg="#F4F6FA")
        summary_frame.pack(fill="x", padx=25, pady=18)

        self.total_var = tk.StringVar(value="₹0.00")
        self.paid_var = tk.StringVar(value="₹0.00")
        self.pending_var = tk.StringVar(value="₹0.00")
        self.records_var = tk.StringVar(value="0")

        cards = [
            ("Total Royalty", self.total_var, "#172B4D"),
            ("Paid Amount", self.paid_var, "#15803D"),
            ("Pending Amount", self.pending_var, "#B45309"),
            ("Total Records", self.records_var, "#2563EB")
        ]

        for index, (title, variable, color) in enumerate(cards):

            card = tk.Frame(
                summary_frame,
                bg="white",
                padx=15,
                pady=12,
                highlightbackground="#E2E8F0",
                highlightthickness=1
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=5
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
                font=("Segoe UI", 17, "bold"),
                bg="white",
                fg=color
            ).pack(anchor="w", pady=(5, 0))

            summary_frame.columnconfigure(index, weight=1)

        # Royalty entry form
        form = tk.LabelFrame(
            self,
            text=" Generate Quarterly Royalty ",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#172B4D",
            padx=18,
            pady=15
        )

        form.pack(fill="x", padx=25, pady=10)

        self.book_var = tk.StringVar()
        self.quarter_var = tk.StringVar()
        self.copies_var = tk.StringVar(value="1")
        self.calculation_var = tk.StringVar(
            value="Select a book to view royalty calculation."
        )

        # Book selection
        tk.Label(
            form,
            text="Published Book",
            font=("Segoe UI", 9, "bold"),
            bg="white"
        ).grid(row=0, column=0, sticky="w", padx=8, pady=5)

        self.book_dropdown = ttk.Combobox(
            form,
            textvariable=self.book_var,
            state="readonly",
            width=32
        )

        self.book_dropdown.grid(
            row=1, column=0, sticky="ew",
            padx=8, pady=5
        )

        self.book_dropdown.bind(
            "<<ComboboxSelected>>",
            self.update_calculation
        )

        # Quarter selection
        tk.Label(
            form,
            text="Financial Quarter",
            font=("Segoe UI", 9, "bold"),
            bg="white"
        ).grid(row=0, column=1, sticky="w", padx=8, pady=5)

        current_year = datetime.now().year

        quarter_options = [
            f"{year}-Q{quarter}"
            for year in range(current_year - 1, current_year + 2)
            for quarter in range(1, 5)
        ]

        self.quarter_dropdown = ttk.Combobox(
            form,
            textvariable=self.quarter_var,
            state="readonly",
            values=quarter_options,
            width=25
        )

        self.quarter_dropdown.grid(
            row=1, column=1, sticky="ew",
            padx=8, pady=5
        )

        self.quarter_var.set(
            f"{current_year}-Q{((datetime.now().month - 1) // 3) + 1}"
        )

        # Copies sold
        tk.Label(
            form,
            text="Quarterly Copies Sold",
            font=("Segoe UI", 9, "bold"),
            bg="white"
        ).grid(row=0, column=2, sticky="w", padx=8, pady=5)

        self.copies_spinbox = ttk.Spinbox(
            form,
            textvariable=self.copies_var,
            from_=1,
            to=1000000,
            width=25,
            command=self.update_calculation
        )

        self.copies_spinbox.grid(
            row=1, column=2, sticky="ew",
            padx=8, pady=5
        )

        self.copies_spinbox.bind(
            "<KeyRelease>",
            self.update_calculation
        )

        # Calculation preview
        tk.Label(
            form,
            textvariable=self.calculation_var,
            font=("Segoe UI", 10, "bold"),
            fg="#2563EB",
            bg="white"
        ).grid(
            row=2,
            column=0,
            columnspan=3,
            sticky="w",
            padx=8,
            pady=12
        )

        ttk.Button(
            form,
            text="Generate Royalty",
            command=self.generate_royalty
        ).grid(
            row=3,
            column=0,
            padx=8,
            pady=8,
            sticky="w"
        )

        ttk.Button(
            form,
            text="Clear",
            command=self.clear_form
        ).grid(
            row=3,
            column=1,
            padx=8,
            pady=8,
            sticky="w"
        )

        for column in range(3):
            form.columnconfigure(column, weight=1)

        # Search section
        search_frame = tk.Frame(
            self,
            bg="#F4F6FA"
        )

        search_frame.pack(fill="x", padx=25, pady=8)

        tk.Label(
            search_frame,
            text="Search Royalties:",
            font=("Segoe UI", 10, "bold"),
            bg="#F4F6FA"
        ).pack(side="left", padx=5)

        self.search_var = tk.StringVar()

        ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=30
        ).pack(side="left", padx=5)

        ttk.Button(
            search_frame,
            text="Search",
            command=self.search_records
        ).pack(side="left", padx=5)

        ttk.Button(
            search_frame,
            text="Show All",
            command=self.load_royalties
        ).pack(side="left", padx=5)

        # Payment controls
        ttk.Button(
            search_frame,
            text="Mark as Paid",
            command=lambda: self.change_payment_status("Paid")
        ).pack(side="right", padx=5)

        ttk.Button(
            search_frame,
            text="Mark as Pending",
            command=lambda: self.change_payment_status("Pending")
        ).pack(side="right", padx=5)

        # Royalty table
        table_frame = tk.Frame(self, bg="white")

        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(5, 20)
        )

        columns = (
            "id",
            "isbn",
            "title",
            "author",
            "quarter",
            "copies",
            "amount",
            "status"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "id": "Royalty ID",
            "isbn": "ISBN",
            "title": "Book Title",
            "author": "Author",
            "quarter": "Quarter",
            "copies": "Copies Sold",
            "amount": "Amount Due (₹)",
            "status": "Payment Status"
        }

        widths = {
            "id": 75,
            "isbn": 125,
            "title": 170,
            "author": 140,
            "quarter": 100,
            "copies": 90,
            "amount": 125,
            "status": 110
        }

        for column in columns:

            self.tree.heading(
                column,
                text=headings[column]
            )

            self.tree.column(
                column,
                width=widths[column],
                anchor="center"
            )

        self.tree.tag_configure(
            "Paid",
            foreground=COLORS["success"]
        )

        self.tree.tag_configure(
            "Pending",
            foreground=COLORS["warning"]
        )

        scrollbar_y = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        scrollbar_x = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.tree.xview
        )

        self.tree.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        self.tree.grid(
            row=0, column=0, sticky="nsew"
        )

        scrollbar_y.grid(
            row=0, column=1, sticky="ns"
        )

        scrollbar_x.grid(
            row=1, column=0, sticky="ew"
        )

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.select_royalty
        )

    # ==========================================
    # LOAD PUBLISHED BOOKS
    # ==========================================

    def load_books(self):

        books = get_published_books()

        self.book_map = {}

        for book in books:

            isbn, title = book[0], book[1]

            display_name = f"{isbn} - {title}"

            self.book_map[display_name] = book

        self.book_dropdown["values"] = list(
            self.book_map.keys()
        )

    # ==========================================
    # CALCULATION PREVIEW
    # ==========================================

    def update_calculation(self, event=None):

        selected_book = self.book_var.get()

        if selected_book not in self.book_map:

            self.calculation_var.set(
                "Select a published book to view calculation."
            )

            return

        try:

            copies = int(self.copies_var.get())

            if copies <= 0:
                raise ValueError

            book = self.book_map[selected_book]

            mrp = book[2]
            royalty_rate = book[3]

            per_copy = mrp * royalty_rate / 100
            total = per_copy * copies
            if not math.isfinite(total):
                raise ValueError

            self.calculation_var.set(
                f"Royalty per copy: ₹{per_copy:,.2f}    "
                f"Estimated total: ₹{total:,.2f}"
            )

        except ValueError:

            self.calculation_var.set(
                "Enter a valid positive number of copies."
            )

    # ==========================================
    # GENERATE ROYALTY
    # ==========================================

    def generate_royalty(self):

        selected_book = self.book_var.get()
        quarter = self.quarter_var.get()

        if selected_book not in self.book_map:

            messagebox.showwarning(
                "Selection Required",
                "Please select a published book."
            )

            return

        if not quarter:

            messagebox.showwarning(
                "Selection Required",
                "Please select a financial quarter."
            )

            return

        try:

            copies = int(self.copies_var.get())

            if copies <= 0:
                raise ValueError

        except ValueError:

            messagebox.showwarning(
                "Invalid Copies",
                "Enter a positive whole number of copies."
            )

            return

        isbn = self.book_map[selected_book][0]

        try:

            amount = add_royalty(
                isbn,
                quarter,
                copies
            )

            book_title = self.book_map[selected_book][1]
            record_activity_safely(
                self.admin_username,
                "ROYALTY_ADDED",
                f"Generated royalty for {book_title} (ISBN: {isbn}), "
                f"{quarter}, {copies} copies, amount {amount:.2f}"
            )

            messagebox.showinfo(
                "Royalty Generated",
                f"Quarterly royalty generated successfully!\n\n"
                f"Quarter: {quarter}\n"
                f"Copies Sold: {copies}\n"
                f"Royalty Amount: ₹{amount:,.2f}\n"
                f"Payment Status: Pending"
            )

            self.clear_form()
            self.load_books()
            self.load_royalties()
            self.refresh_summary()

        except ValueError as error:

            messagebox.showwarning(
                "Validation Error",
                str(error)
            )

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Duplicate Record",
                "A royalty record already exists for this book and quarter."
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ==========================================
    # LOAD ROYALTY RECORDS
    # ==========================================

    def load_royalties(self):

        self.search_var.set("")

        self.display_records(
            get_all_royalties()
        )

    def display_records(self, records):

        for item in self.tree.get_children():
            self.tree.delete(item)

        for record in records:

            self.tree.insert(
                "",
                "end",
                values=record,
                tags=(record[7],)
            )

    # ==========================================
    # SELECT ROYALTY
    # ==========================================

    def select_royalty(self, event):

        selected = self.tree.selection()

        if not selected:
            return

        values = self.tree.item(
            selected[0],
            "values"
        )

        self.selected_royalty_id = values[0]

    # ==========================================
    # UPDATE PAYMENT STATUS
    # ==========================================

    def change_payment_status(self, new_status):

        if self.selected_royalty_id is None:

            messagebox.showwarning(
                "Selection Required",
                "Select a royalty record from the table."
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Payment Update",
            f"Change payment status to {new_status}?"
        )

        if not confirm:
            return

        try:

            updated = update_payment_status(
                self.selected_royalty_id,
                new_status
            )

            if updated:

                record_activity_safely(
                    self.admin_username,
                    "ROYALTY_PAYMENT_UPDATED",
                    f"Updated payment status for royalty ID "
                    f"{self.selected_royalty_id} to {new_status}"
                )

                messagebox.showinfo(
                    "Success",
                    f"Payment status updated to {new_status}."
                )

                self.selected_royalty_id = None
                self.load_royalties()
                self.refresh_summary()
            else:
                messagebox.showwarning(
                    "Not Found",
                    "The selected royalty record could not be found."
                )

        except (sqlite3.Error, ValueError) as error:

            messagebox.showerror(
                "Payment Update Error",
                str(error)
            )

    # ==========================================
    # SEARCH
    # ==========================================

    def search_records(self):

        search_text = self.search_var.get().strip()

        if not search_text:

            self.load_royalties()
            return

        records = search_royalties(search_text)

        self.display_records(records)

    # ==========================================
    # REFRESH SUMMARY
    # ==========================================

    def refresh_summary(self):

        total, paid, pending, count = get_royalty_summary()

        self.total_var.set(f"₹{total:,.2f}")
        self.paid_var.set(f"₹{paid:,.2f}")
        self.pending_var.set(f"₹{pending:,.2f}")
        self.records_var.set(str(count))

    # ==========================================
    # CLEAR FORM
    # ==========================================

    def clear_form(self):

        self.book_var.set("")
        self.copies_var.set("1")

        current_year = datetime.now().year
        current_quarter = ((datetime.now().month - 1) // 3) + 1

        self.quarter_var.set(
            f"{current_year}-Q{current_quarter}"
        )

        self.selected_royalty_id = None

        self.calculation_var.set(
            "Select a book to view royalty calculation."
        )

        self.tree.selection_remove(
            self.tree.selection()
        )
