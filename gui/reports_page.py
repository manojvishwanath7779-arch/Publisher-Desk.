
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from modules.report_management import (
    get_book_report,
    get_author_report,
    get_royalty_report,
    get_financial_report,
    export_to_csv
)
from gui.theme import apply_widget_theme


class ReportsPage(tk.Frame):

    def __init__(self, parent):
        super().__init__(parent, bg="#F1F5F9")

        self.report_data = []
        self.report_headers = []
        self.report_title = ""

        self.create_widgets()
        apply_widget_theme(self)
        self.load_report()

    # ==========================================
    # CREATE GUI
    # ==========================================

    def create_widgets(self):

        tk.Label(
            self,
            text="Reports & Analytics",
            font=("Segoe UI", 22, "bold"),
            bg="#F1F5F9",
            fg="#172B4D"
        ).pack(anchor="w", padx=25, pady=(20, 5))

        tk.Label(
            self,
            text="View publishing records and export management reports",
            font=("Segoe UI", 10),
            bg="#F1F5F9",
            fg="#64748B"
        ).pack(anchor="w", padx=25)

        # Financial summary cards
        summary_frame = tk.Frame(
            self,
            bg="#F1F5F9"
        )

        summary_frame.pack(
            fill="x",
            padx=25,
            pady=20
        )

        self.total_var = tk.StringVar(value="₹0.00")
        self.paid_var = tk.StringVar(value="₹0.00")
        self.pending_var = tk.StringVar(value="₹0.00")

        cards = [
            ("Total Royalty", self.total_var, "#172B4D"),
            ("Paid Amount", self.paid_var, "#15803D"),
            ("Pending Amount", self.pending_var, "#B45309")
        ]

        for index, (title, variable, color) in enumerate(cards):

            card = tk.Frame(
                summary_frame,
                bg="white",
                padx=18,
                pady=15,
                highlightbackground="#E2E8F0",
                highlightthickness=1
            )

            card.grid(
                row=0,
                column=index,
                padx=6,
                sticky="nsew"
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
                font=("Segoe UI", 19, "bold"),
                bg="white",
                fg=color
            ).pack(anchor="w", pady=(6, 0))

            summary_frame.columnconfigure(
                index,
                weight=1
            )

        # Report selection
        controls = tk.LabelFrame(
            self,
            text=" Report Selection ",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#172B4D",
            padx=15,
            pady=15
        )

        controls.pack(
            fill="x",
            padx=25,
            pady=5
        )

        tk.Label(
            controls,
            text="Select Report:",
            font=("Segoe UI", 9, "bold"),
            bg="white"
        ).pack(side="left", padx=8)

        self.report_var = tk.StringVar(
            value="Book Inventory"
        )

        self.report_dropdown = ttk.Combobox(
            controls,
            textvariable=self.report_var,
            state="readonly",
            values=[
                "Book Inventory",
                "Author Report",
                "Royalty Report"
            ],
            width=25
        )

        self.report_dropdown.pack(
            side="left",
            padx=8
        )

        ttk.Button(
            controls,
            text="View Report",
            command=self.load_report
        ).pack(side="left", padx=8)

        ttk.Button(
            controls,
            text="Export CSV",
            command=self.export_report
        ).pack(side="left", padx=8)

        ttk.Button(
            controls,
            text="Refresh",
            command=self.refresh_all
        ).pack(side="left", padx=8)

        # Report title
        self.table_title = tk.Label(
            self,
            text="Book Inventory Report",
            font=("Segoe UI", 13, "bold"),
            bg="#F1F5F9",
            fg="#172B4D"
        )

        self.table_title.pack(
            anchor="w",
            padx=28,
            pady=(15, 5)
        )

        # Report table
        table_frame = tk.Frame(
            self,
            bg="white"
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(5, 20)
        )

        self.tree = ttk.Treeview(
            table_frame,
            show="headings"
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

    # ==========================================
    # LOAD SELECTED REPORT
    # ==========================================

    def load_report(self):

        selected = self.report_var.get()

        try:

            if selected == "Book Inventory":

                self.report_title = "Book Inventory Report"

                self.report_headers = [
                    "ISBN",
                    "Book Title",
                    "Author",
                    "Genre",
                    "MRP",
                    "Royalty %",
                    "Printed Copies",
                    "Sold Copies",
                    "Editorial Status"
                ]

                self.report_data = get_book_report()

            elif selected == "Author Report":

                self.report_title = "Author Report"

                self.report_headers = [
                    "Author ID",
                    "Author Name",
                    "Email",
                    "Phone",
                    "Total Books"
                ]

                self.report_data = get_author_report()

            elif selected == "Royalty Report":

                self.report_title = "Royalty Report"

                self.report_headers = [
                    "Royalty ID",
                    "ISBN",
                    "Book Title",
                    "Author",
                    "Quarter",
                    "Copies Sold",
                    "Amount Due",
                    "Payment Status"
                ]

                self.report_data = get_royalty_report()

            self.display_report()
            self.refresh_summary()

        except Exception as error:

            messagebox.showerror(
                "Report Loading Error",
                f"Unable to load report:\n{error}"
            )

    # ==========================================
    # DISPLAY REPORT
    # ==========================================

    def display_report(self):

        self.table_title.config(
            text=self.report_title
        )

        self.tree.delete(
            *self.tree.get_children()
        )

        self.tree["columns"] = self.report_headers

        for heading in self.report_headers:

            self.tree.heading(
                heading,
                text=heading
            )

            self.tree.column(
                heading,
                width=145,
                minwidth=100,
                anchor="center"
            )

        for record in self.report_data:

            self.tree.insert(
                "",
                "end",
                values=record
            )

    # ==========================================
    # REFRESH FINANCIAL SUMMARY
    # ==========================================

    def refresh_summary(self):

        total, paid, pending = get_financial_report()

        self.total_var.set(f"₹{total:,.2f}")
        self.paid_var.set(f"₹{paid:,.2f}")
        self.pending_var.set(f"₹{pending:,.2f}")

    # ==========================================
    # EXPORT CSV
    # ==========================================

    def export_report(self):

        if not self.report_data:

            messagebox.showwarning(
                "No Data",
                "There are no records available to export."
            )

            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[
                ("CSV Files", "*.csv")
            ],
            initialfile=self.report_title.replace(
                " ", "_"
            ) + ".csv"
        )

        if not file_path:
            return

        try:

            export_to_csv(
                file_path,
                self.report_headers,
                self.report_data
            )

            messagebox.showinfo(
                "Export Successful",
                "Report exported successfully!\n\n"
                + file_path
            )

        except OSError as error:

            messagebox.showerror(
                "Export Error",
                str(error)
            )

    # ==========================================
    # REFRESH EVERYTHING
    # ==========================================

    def refresh_all(self):

        self.load_report()
