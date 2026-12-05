
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

from gui.theme import COLORS, apply_widget_theme
from modules.manuscript_tracking import (
    get_all_manuscripts,
    update_editorial_status,
    search_manuscripts,
    VALID_STATUSES
)
from modules.activity_log import record_activity_safely


class ManuscriptsPage(tk.Frame):

    def __init__(self, parent, admin_username=None):
        super().__init__(parent, bg="#F4F6FA")

        self.admin_username = admin_username
        self.selected_isbn = None

        self.create_widgets()
        apply_widget_theme(self)
        self.load_manuscripts()

    # ==========================================
    # CREATE GUI
    # ==========================================

    def create_widgets(self):

        # Page heading
        tk.Label(
            self,
            text="Manuscript Tracking",
            font=("Segoe UI", 22, "bold"),
            bg="#F4F6FA",
            fg="#172B4D"
        ).pack(anchor="w", padx=25, pady=(20, 5))

        tk.Label(
            self,
            text="Monitor and manage the editorial progress of manuscripts",
            font=("Segoe UI", 10),
            bg="#F4F6FA",
            fg="#64748B"
        ).pack(anchor="w", padx=25)

        # Status update section
        form = tk.LabelFrame(
            self,
            text=" Update Manuscript Status ",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#172B4D",
            padx=20,
            pady=20
        )

        form.pack(fill="x", padx=25, pady=20)

        self.isbn_var = tk.StringVar()
        self.title_var = tk.StringVar()
        self.author_var = tk.StringVar()
        self.status_var = tk.StringVar()

        # ISBN
        tk.Label(
            form,
            text="ISBN",
            font=("Segoe UI", 10, "bold"),
            bg="white"
        ).grid(row=0, column=0, sticky="w", padx=10, pady=5)

        ttk.Entry(
            form,
            textvariable=self.isbn_var,
            state="readonly",
            width=30
        ).grid(row=1, column=0, padx=10, pady=5, sticky="ew")

        # Book title
        tk.Label(
            form,
            text="Book Title",
            font=("Segoe UI", 10, "bold"),
            bg="white"
        ).grid(row=0, column=1, sticky="w", padx=10, pady=5)

        ttk.Entry(
            form,
            textvariable=self.title_var,
            state="readonly",
            width=30
        ).grid(row=1, column=1, padx=10, pady=5, sticky="ew")

        # Author
        tk.Label(
            form,
            text="Author",
            font=("Segoe UI", 10, "bold"),
            bg="white"
        ).grid(row=0, column=2, sticky="w", padx=10, pady=5)

        ttk.Entry(
            form,
            textvariable=self.author_var,
            state="readonly",
            width=30
        ).grid(row=1, column=2, padx=10, pady=5, sticky="ew")

        # Editorial status
        tk.Label(
            form,
            text="New Editorial Status",
            font=("Segoe UI", 10, "bold"),
            bg="white"
        ).grid(row=2, column=0, sticky="w", padx=10, pady=(15, 5))

        self.status_dropdown = ttk.Combobox(
            form,
            textvariable=self.status_var,
            state="readonly",
            values=VALID_STATUSES,
            width=27
        )

        self.status_dropdown.grid(
            row=3,
            column=0,
            padx=10,
            pady=5,
            sticky="ew"
        )

        # Update button
        ttk.Button(
            form,
            text="Update Status",
            command=self.update_status
        ).grid(
            row=3,
            column=1,
            padx=10,
            pady=5,
            sticky="w"
        )

        # Clear button
        ttk.Button(
            form,
            text="Clear Selection",
            command=self.clear_form
        ).grid(
            row=3,
            column=2,
            padx=10,
            pady=5,
            sticky="w"
        )

        for column in range(3):
            form.columnconfigure(column, weight=1)

        # Search section
        search_frame = tk.Frame(
            self,
            bg="#F4F6FA"
        )

        search_frame.pack(
            fill="x",
            padx=25,
            pady=5
        )

        tk.Label(
            search_frame,
            text="Search Manuscripts:",
            font=("Segoe UI", 10, "bold"),
            bg="#F4F6FA"
        ).pack(side="left", padx=5)

        self.search_var = tk.StringVar()

        ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=35
        ).pack(side="left", padx=5)

        ttk.Button(
            search_frame,
            text="Search",
            command=self.search_records
        ).pack(side="left", padx=5)

        ttk.Button(
            search_frame,
            text="Show All",
            command=self.load_manuscripts
        ).pack(side="left", padx=5)

        # Manuscript table
        table_frame = tk.Frame(
            self,
            bg="white"
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        columns = (
            "isbn",
            "title",
            "author",
            "genre",
            "status"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "isbn": "ISBN",
            "title": "Book Title",
            "author": "Author",
            "genre": "Genre",
            "status": "Editorial Status"
        }

        widths = {
            "isbn": 180,
            "title": 250,
            "author": 200,
            "genre": 160,
            "status": 180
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

        # Status row colours
        self.tree.tag_configure(
            "Review",
            foreground=COLORS["warning"]
        )

        self.tree.tag_configure(
            "Approved",
            foreground=COLORS["sage"]
        )

        self.tree.tag_configure(
            "Printing",
            foreground=COLORS["gold"]
        )

        self.tree.tag_configure(
            "Published",
            foreground=COLORS["success"]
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
            row=0,
            column=0,
            sticky="nsew"
        )

        scrollbar_y.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        scrollbar_x.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.select_manuscript
        )

    # ==========================================
    # DISPLAY MANUSCRIPTS
    # ==========================================

    def load_manuscripts(self):

        self.search_var.set("")

        records = get_all_manuscripts()

        self.display_records(records)

    def display_records(self, records):

        for item in self.tree.get_children():
            self.tree.delete(item)

        for record in records:

            status = record[4]

            self.tree.insert(
                "",
                "end",
                values=record,
                tags=(status,)
            )

    # ==========================================
    # SELECT MANUSCRIPT
    # ==========================================

    def select_manuscript(self, event):

        selected = self.tree.selection()

        if not selected:
            return

        values = self.tree.item(
            selected[0],
            "values"
        )

        self.selected_isbn = values[0]

        self.isbn_var.set(values[0])
        self.title_var.set(values[1])
        self.author_var.set(values[2])
        self.status_var.set(values[4])

    # ==========================================
    # UPDATE STATUS
    # ==========================================

    def update_status(self):

        if self.selected_isbn is None:

            messagebox.showwarning(
                "Selection Required",
                "Please select a manuscript from the table."
            )

            return

        new_status = self.status_var.get()

        if new_status not in VALID_STATUSES:

            messagebox.showwarning(
                "Validation Error",
                "Please select a valid editorial status."
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Status Update",
            f"Change the status of '{self.title_var.get()}' "
            f"to '{new_status}'?"
        )

        if not confirm:
            return

        try:

            updated = update_editorial_status(
                self.selected_isbn,
                new_status
            )

            if updated:

                record_activity_safely(
                    self.admin_username,
                    "MANUSCRIPT_STATUS_UPDATED",
                    f"Updated manuscript status for {self.title_var.get()} "
                    f"(ISBN: {self.selected_isbn}) to {new_status}"
                )

                messagebox.showinfo(
                    "Success",
                    "Manuscript status updated successfully!"
                )

                self.clear_form()
                self.load_manuscripts()

            else:

                messagebox.showwarning(
                    "Not Found",
                    "The selected manuscript could not be found."
                )

        except (sqlite3.Error, ValueError) as error:

            messagebox.showerror(
                "Update Error",
                str(error)
            )

    # ==========================================
    # SEARCH MANUSCRIPTS
    # ==========================================

    def search_records(self):

        search_text = self.search_var.get().strip()

        if not search_text:

            self.load_manuscripts()
            return

        records = search_manuscripts(search_text)

        self.display_records(records)

    # ==========================================
    # CLEAR FORM
    # ==========================================

    def clear_form(self):

        self.selected_isbn = None

        self.isbn_var.set("")
        self.title_var.set("")
        self.author_var.set("")
        self.status_var.set("")

        self.tree.selection_remove(
            self.tree.selection()
        )
