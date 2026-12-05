
import sqlite3
import re
import tkinter as tk
from tkinter import ttk, messagebox

from modules.author_management import (
    add_author,
    get_all_authors,
    update_author,
    delete_author,
    search_author
)

from modules.activity_log import record_activity_safely
from gui.theme import apply_widget_theme


class AuthorsPage(tk.Frame):

    def __init__(self, parent, admin_username=None):

        super().__init__(parent, bg="#F4F6FA")

        self.admin_username = admin_username
        self.selected_author_id = None

        self.create_widgets()
        apply_widget_theme(self)
        self.load_authors()

    # ==========================================
    # ACTIVITY LOGGING
    # ==========================================

    def log_activity(self, action, details):
        record_activity_safely(
            self.admin_username,
            action,
            details
        )

    # ==========================================
    # CREATE GUI
    # ==========================================

    def create_widgets(self):

        # Page heading
        heading = tk.Label(
            self,
            text="Author Management",
            font=("Segoe UI", 22, "bold"),
            bg="#F4F6FA",
            fg="#172B4D"
        )
        heading.pack(anchor="w", padx=25, pady=(20, 5))

        subtitle = tk.Label(
            self,
            text="Register and manage publishing house authors",
            font=("Segoe UI", 10),
            bg="#F4F6FA",
            fg="#64748B"
        )
        subtitle.pack(anchor="w", padx=25)

        # Main form
        form = tk.LabelFrame(
            self,
            text=" Author Details ",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#172B4D",
            padx=20,
            pady=15
        )
        form.pack(fill="x", padx=25, pady=20)

        self.name_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.bank_var = tk.StringVar()

        fields = [
            ("Author Name", self.name_var),
            ("Email Address", self.email_var),
            ("Phone Number", self.phone_var),
            ("Bank Account Reference", self.bank_var)
        ]

        for index, (label_text, variable) in enumerate(fields):

            row = index // 2
            column = (index % 2) * 2

            tk.Label(
                form,
                text=label_text,
                font=("Segoe UI", 10),
                bg="white"
            ).grid(
                row=row * 2,
                column=column,
                sticky="w",
                padx=10,
                pady=(8, 3)
            )

            ttk.Entry(
                form,
                textvariable=variable,
                width=35
            ).grid(
                row=row * 2 + 1,
                column=column,
                sticky="ew",
                padx=10,
                pady=5
            )

        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        # Action buttons
        buttons = tk.Frame(form, bg="white")

        buttons.grid(
            row=4,
            column=0,
            columnspan=4,
            sticky="w",
            padx=10,
            pady=15
        )

        ttk.Button(
            buttons,
            text="Add Author",
            command=self.add_record
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Update",
            command=self.update_record
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Delete",
            command=self.delete_record
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Clear",
            command=self.clear_form
        ).pack(side="left", padx=5)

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
            text="Search Authors:",
            font=("Segoe UI", 10, "bold"),
            bg="#F4F6FA"
        ).pack(side="left", padx=5)

        self.search_var = tk.StringVar()

        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=35
        )

        search_entry.pack(
            side="left",
            padx=5
        )

        ttk.Button(
            search_frame,
            text="Search",
            command=self.search_records
        ).pack(side="left", padx=5)

        ttk.Button(
            search_frame,
            text="Show All",
            command=self.load_authors
        ).pack(side="left", padx=5)

        # Author table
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
            "author_id",
            "name",
            "email",
            "phone",
            "bank_acc"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "author_id": "Author ID",
            "name": "Author Name",
            "email": "Email",
            "phone": "Phone",
            "bank_acc": "Bank Reference"
        }

        widths = {
            "author_id": 80,
            "name": 160,
            "email": 200,
            "phone": 120,
            "bank_acc": 150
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

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.select_author
        )

    # ==========================================
    # FORM VALIDATION
    # ==========================================

    def validate_form(self):

        name = self.name_var.get().strip()
        email = self.email_var.get().strip()
        phone = self.phone_var.get().strip()
        bank = self.bank_var.get().strip()

        if not name or not email:

            messagebox.showwarning(
                "Validation Error",
                "Author name and email are required."
            )

            return None

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):

            messagebox.showwarning(
                "Validation Error",
                "Please enter a valid email address."
            )

            return None

        if phone and not phone.isdigit():

            messagebox.showwarning(
                "Validation Error",
                "Phone number must contain digits only."
            )

            return None

        if phone and len(phone) != 10:

            messagebox.showwarning(
                "Validation Error",
                "Phone number must contain 10 digits."
            )

            return None

        return name, email, phone, bank

    # ==========================================
    # ADD AUTHOR
    # ==========================================

    def add_record(self):

        data = self.validate_form()

        if data is None:
            return

        try:

            add_author(*data)

            self.log_activity(
                "AUTHOR_ADDED",
                f"Registered author: {data[0]}"
            )

            messagebox.showinfo(
                "Success",
                "Author registered successfully!"
            )

            self.clear_form()
            self.load_authors()

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Database Error",
                "This email address is already registered."
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ==========================================
    # LOAD AUTHORS
    # ==========================================

    def load_authors(self):

        self.search_var.set("")

        records = get_all_authors()

        self.display_records(records)

    # ==========================================
    # DISPLAY AUTHORS
    # ==========================================

    def display_records(self, records):

        for item in self.tree.get_children():
            self.tree.delete(item)

        for record in records:

            self.tree.insert(
                "",
                "end",
                values=record
            )

    # ==========================================
    # SELECT AUTHOR
    # ==========================================

    def select_author(self, event):

        selected = self.tree.selection()

        if not selected:
            return

        values = self.tree.item(
            selected[0],
            "values"
        )

        self.selected_author_id = values[0]

        self.name_var.set(values[1])
        self.email_var.set(values[2])
        self.phone_var.set(values[3])
        self.bank_var.set(values[4])

    # ==========================================
    # UPDATE AUTHOR
    # ==========================================

    def update_record(self):

        if self.selected_author_id is None:

            messagebox.showwarning(
                "Selection Required",
                "Please select an author to update."
            )

            return

        data = self.validate_form()

        if data is None:
            return

        try:

            author_id = self.selected_author_id

            updated = update_author(
                author_id,
                *data
            )

            if updated:

                self.log_activity(
                    "AUTHOR_UPDATED",
                    f"Updated author ID {author_id}: {data[0]}"
                )

                messagebox.showinfo(
                    "Success",
                    "Author details updated successfully!"
                )

                self.clear_form()
                self.load_authors()
            else:
                messagebox.showwarning(
                    "Not Found",
                    "Author record was not found."
                )

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Database Error",
                "This email address is already in use."
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ==========================================
    # DELETE AUTHOR
    # ==========================================

    def delete_record(self):

        if self.selected_author_id is None:

            messagebox.showwarning(
                "Selection Required",
                "Please select an author to delete."
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this author?"
        )

        if not confirm:
            return

        try:

            author_id = self.selected_author_id
            author_name = self.name_var.get().strip()

            deleted = delete_author(author_id)

            if deleted:

                self.log_activity(
                    "AUTHOR_DELETED",
                    f"Deleted author ID {author_id}: {author_name}"
                )

                messagebox.showinfo(
                    "Success",
                    "Author deleted successfully!"
                )
            else:
                messagebox.showwarning(
                    "Not Found",
                    "Author record was not found."
                )

            self.clear_form()
            self.load_authors()

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Cannot Delete",
                "This author has books linked to their account."
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ==========================================
    # SEARCH AUTHORS
    # ==========================================

    def search_records(self):

        search_text = self.search_var.get().strip()

        if not search_text:

            self.load_authors()
            return

        records = search_author(search_text)

        self.display_records(records)

    # ==========================================
    # CLEAR FORM
    # ==========================================

    def clear_form(self):

        self.name_var.set("")
        self.email_var.set("")
        self.phone_var.set("")
        self.bank_var.set("")

        self.selected_author_id = None

        self.tree.selection_remove(
            self.tree.selection()
        )
