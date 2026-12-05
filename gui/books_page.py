
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import math

from modules.book_management import (
    add_book,
    get_all_books,
    get_all_authors,
    update_book,
    delete_book,
    search_book
)

from modules.activity_log import record_activity_safely
from gui.theme import apply_widget_theme


class BooksPage(tk.Frame):

    def __init__(self, parent, admin_username=None):

        super().__init__(parent, bg="#F4F6FA")

        self.admin_username = admin_username
        self.selected_isbn = None
        self.author_map = {}

        self.create_widgets()
        apply_widget_theme(self)
        self.load_authors()
        self.load_books()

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
    # CREATE GUI COMPONENTS
    # ==========================================

    def create_widgets(self):

        # Page heading

        tk.Label(
            self,
            text="Book Management",
            font=("Segoe UI", 22, "bold"),
            bg="#F4F6FA",
            fg="#172B4D"
        ).pack(anchor="w", padx=25, pady=(20, 5))

        tk.Label(
            self,
            text="Register, manage and monitor publishing house books",
            font=("Segoe UI", 10),
            bg="#F4F6FA",
            fg="#64748B"
        ).pack(anchor="w", padx=25)

        # Book information form

        form = tk.LabelFrame(
            self,
            text=" Book Information ",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#172B4D",
            padx=15,
            pady=15
        )

        form.pack(fill="x", padx=25, pady=20)

        # Variables

        self.isbn_var = tk.StringVar()
        self.author_var = tk.StringVar()
        self.title_var = tk.StringVar()
        self.genre_var = tk.StringVar()
        self.mrp_var = tk.StringVar()
        self.royalty_var = tk.StringVar(value="10")
        self.print_var = tk.StringVar(value="0")
        self.sold_var = tk.StringVar(value="0")
        self.status_var = tk.StringVar(value="Review")

        # Form fields

        fields = [
            ("ISBN", self.isbn_var, "entry"),
            ("Author", self.author_var, "author"),
            ("Book Title", self.title_var, "entry"),
            ("Genre", self.genre_var, "genre"),
            ("MRP (₹)", self.mrp_var, "entry"),
            ("Royalty (%)", self.royalty_var, "royalty"),
            ("Print Copies", self.print_var, "entry"),
            ("Copies Sold", self.sold_var, "sold"),
            ("Editorial Status", self.status_var, "status")
        ]

        for index, (label, variable, field_type) in enumerate(fields):

            row = index // 3
            column = (index % 3) * 2

            tk.Label(
                form,
                text=label,
                font=("Segoe UI", 9, "bold"),
                bg="white",
                fg="#334155"
            ).grid(
                row=row * 2,
                column=column,
                sticky="w",
                padx=8,
                pady=(8, 3)
            )

            # Entry

            if field_type == "entry":

                widget = ttk.Entry(
                    form,
                    textvariable=variable,
                    width=25
                )

                if label == "ISBN":
                    self.isbn_entry = widget

            # Author dropdown

            elif field_type == "author":

                widget = ttk.Combobox(
                    form,
                    textvariable=variable,
                    state="readonly",
                    width=23
                )

                self.author_dropdown = widget

            # Genre dropdown

            elif field_type == "genre":

                widget = ttk.Combobox(
                    form,
                    textvariable=variable,
                    state="readonly",
                    values=[
                        "Fiction",
                        "Non-Fiction",
                        "Mystery",
                        "Romance",
                        "Science Fiction",
                        "Fantasy",
                        "Biography",
                        "Education",
                        "Children",
                        "Self-Help"
                    ],
                    width=23
                )

            # Royalty percentage

            elif field_type == "royalty":

                widget = ttk.Spinbox(
                    form,
                    textvariable=variable,
                    from_=0,
                    to=100,
                    increment=0.5,
                    width=23
                )

            # Copies sold

            elif field_type == "sold":

                widget = ttk.Spinbox(
                    form,
                    textvariable=variable,
                    from_=0,
                    to=1000000,
                    increment=1,
                    width=23
                )

            # Editorial status

            else:

                widget = ttk.Combobox(
                    form,
                    textvariable=variable,
                    state="readonly",
                    values=[
                        "Review",
                        "Approved",
                        "Printing",
                        "Published"
                    ],
                    width=23
                )

            widget.grid(
                row=row * 2 + 1,
                column=column,
                sticky="ew",
                padx=8,
                pady=5
            )

        for column in (1, 3, 5):
            form.columnconfigure(column, weight=1)

        # Action buttons

        buttons = tk.Frame(form, bg="white")

        buttons.grid(
            row=6,
            column=0,
            columnspan=6,
            sticky="w",
            padx=8,
            pady=15
        )

        ttk.Button(
            buttons,
            text="Add Book",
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
            padx=25
        )

        tk.Label(
            search_frame,
            text="Search Books:",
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
            command=self.load_books
        ).pack(side="left", padx=5)

        # Book catalog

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
            "mrp",
            "royalty",
            "printed",
            "sold",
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
            "mrp": "MRP (₹)",
            "royalty": "Royalty %",
            "printed": "Printed",
            "sold": "Sold",
            "status": "Editorial Status"
        }

        widths = {
            "isbn": 115,
            "title": 155,
            "author": 130,
            "genre": 105,
            "mrp": 85,
            "royalty": 85,
            "printed": 75,
            "sold": 65,
            "status": 120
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
            self.select_book
        )

    # ==========================================
    # LOAD AUTHORS INTO COMBOBOX
    # ==========================================

    def load_authors(self):

        authors = get_all_authors()

        self.author_map = {
            name: author_id
            for author_id, name in authors
        }

        self.author_dropdown["values"] = list(
            self.author_map.keys()
        )

    # ==========================================
    # FORM VALIDATION
    # ==========================================

    def validate_form(self):

        isbn = self.isbn_var.get().strip()
        author = self.author_var.get()
        title = self.title_var.get().strip()
        genre = self.genre_var.get()
        status = self.status_var.get()

        try:

            mrp = float(self.mrp_var.get())
            royalty = float(self.royalty_var.get())
            printed = int(self.print_var.get())
            sold = int(self.sold_var.get())

        except ValueError:

            messagebox.showwarning(
                "Validation Error",
                "Enter valid numeric values for all price and copy fields."
            )

            return None

        if not all(math.isfinite(value) for value in (mrp, royalty)):
            messagebox.showwarning(
                "Validation Error",
                "Price and royalty values must be finite numbers."
            )
            return None

        if not all([
            isbn,
            author,
            title,
            genre,
            status
        ]):

            messagebox.showwarning(
                "Validation Error",
                "Please complete all required fields."
            )

            return None

        if mrp <= 0:

            messagebox.showwarning(
                "Validation Error",
                "MRP must be greater than zero."
            )

            return None

        if not 0 <= royalty <= 100:

            messagebox.showwarning(
                "Validation Error",
                "Royalty must be between 0 and 100."
            )

            return None

        if printed < 0 or sold < 0 or sold > printed:

            messagebox.showwarning(
                "Validation Error",
                "Check printed and sold copies."
            )

            return None

        if status != "Published" and sold > 0:

            messagebox.showwarning(
                "Validation Error",
                "Sales can only be recorded for published books."
            )

            return None

        author_id = self.author_map.get(author)

        if author_id is None:

            messagebox.showwarning(
                "Validation Error",
                "Please select a valid author."
            )

            return None

        return (
            isbn,
            author_id,
            title,
            genre,
            mrp,
            royalty,
            printed,
            sold,
            status
        )

    # ==========================================
    # ADD BOOK
    # ==========================================

    def add_record(self):

        data = self.validate_form()

        if data is None:
            return

        try:

            add_book(*data)

            # Record successful book registration.

            self.log_activity(
                "BOOK_ADDED",
                f"Registered book: {data[2]} (ISBN: {data[0]})"
            )

            messagebox.showinfo(
                "Success",
                "Book registered successfully!"
            )

            self.clear_form()
            self.load_books()

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Database Error",
                "Duplicate ISBN or invalid author selection."
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ==========================================
    # DISPLAY BOOKS
    # ==========================================

    def load_books(self):

        self.search_var.set("")
        self.display_records(get_all_books())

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
    # SELECT BOOK
    # ==========================================

    def select_book(self, event):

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
        self.genre_var.set(values[3])
        self.mrp_var.set(values[4])
        self.royalty_var.set(values[5])
        self.print_var.set(values[6])
        self.sold_var.set(values[7])
        self.status_var.set(values[8])

        self.isbn_entry.configure(state="readonly")

    # ==========================================
    # UPDATE BOOK
    # ==========================================

    def update_record(self):

        if self.selected_isbn is None:

            messagebox.showwarning(
                "Selection Required",
                "Select a book to update."
            )

            return

        data = self.validate_form()

        if data is None:
            return

        try:

            updated = update_book(*data)

            if updated:

                # Record successful book update.

                self.log_activity(
                    "BOOK_UPDATED",
                    f"Updated book: {data[2]} (ISBN: {self.selected_isbn})"
                )

                messagebox.showinfo(
                    "Success",
                    "Book updated successfully!"
                )

                self.clear_form()
                self.load_books()

            else:

                messagebox.showwarning(
                    "Not Found",
                    "Book record was not found."
                )

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Database Error",
                "Invalid book or author information."
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ==========================================
    # DELETE BOOK
    # ==========================================

    def delete_record(self):

        if self.selected_isbn is None:

            messagebox.showwarning(
                "Selection Required",
                "Select a book to delete."
            )

            return

        book_isbn = self.selected_isbn
        book_title = self.title_var.get().strip()

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this book?"
        )

        if not confirm:
            return

        try:

            deleted = delete_book(book_isbn)

            if deleted:

                # Record successful book deletion.

                self.log_activity(
                    "BOOK_DELETED",
                    f"Deleted book: {book_title} (ISBN: {book_isbn})"
                )

                messagebox.showinfo(
                    "Success",
                    "Book deleted successfully!"
                )

            else:

                messagebox.showwarning(
                    "Not Found",
                    "Book record was not found."
                )

            self.clear_form()
            self.load_books()

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Cannot Delete",
                "This book has royalty records linked to it."
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ==========================================
    # SEARCH BOOK
    # ==========================================

    def search_records(self):

        search_text = self.search_var.get().strip()

        if not search_text:

            self.load_books()
            return

        records = search_book(search_text)

        self.display_records(records)

    # ==========================================
    # CLEAR FORM
    # ==========================================

    def clear_form(self):

        self.isbn_var.set("")
        self.author_var.set("")
        self.title_var.set("")
        self.genre_var.set("")
        self.mrp_var.set("")
        self.royalty_var.set("10")
        self.print_var.set("0")
        self.sold_var.set("0")
        self.status_var.set("Review")

        self.selected_isbn = None

        self.isbn_entry.configure(state="normal")

        self.tree.selection_remove(
            self.tree.selection()
        )
