
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path

from modules.activity_log import record_activity_safely
from modules.backup_management import (
    create_backup,
    restore_backup
)
from gui.theme import apply_widget_theme


class BackupPage(tk.Frame):

    def __init__(self, parent, admin_username=None):
        super().__init__(parent, bg="#F1F5F9")

        self.admin_username = admin_username
        self.selected_backup = None

        self.create_widgets()
        apply_widget_theme(self)

    # ==========================================
    # CREATE GUI
    # ==========================================

    def create_widgets(self):

        # Page heading

        tk.Label(
            self,
            text="Database Backup & Restore",
            font=("Segoe UI", 22, "bold"),
            bg="#F1F5F9",
            fg="#172B4D"
        ).pack(
            anchor="w",
            padx=30,
            pady=(25, 5)
        )

        tk.Label(
            self,
            text="Protect and manage your publishing house database",
            font=("Segoe UI", 10),
            bg="#F1F5F9",
            fg="#64748B"
        ).pack(
            anchor="w",
            padx=30
        )

        # Main content

        content = tk.Frame(
            self,
            bg="#F1F5F9"
        )

        content.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=25
        )

        # Backup section

        backup_card = tk.LabelFrame(
            content,
            text=" Create Database Backup ",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg="#172B4D",
            padx=25,
            pady=25
        )

        backup_card.pack(
            fill="x",
            pady=(0, 20)
        )

        tk.Label(
            backup_card,
            text=(
                "Create a copy of your current publishing database. "
                "The backup includes authors, books, manuscripts "
                "and royalty records."
            ),
            font=("Segoe UI", 10),
            bg="white",
            fg="#475569",
            wraplength=850,
            justify="left"
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

        ttk.Button(
            backup_card,
            text="Create Database Backup",
            command=self.create_database_backup
        ).pack(
            anchor="w"
        )

        # Restore section

        restore_card = tk.LabelFrame(
            content,
            text=" Restore Database ",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg="#172B4D",
            padx=25,
            pady=25
        )

        restore_card.pack(
            fill="x",
            pady=(0, 20)
        )

        tk.Label(
            restore_card,
            text=(
                "Select a previously created database backup "
                "to restore your publishing house records."
            ),
            font=("Segoe UI", 10),
            bg="white",
            fg="#475569",
            wraplength=850,
            justify="left"
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

        selection_frame = tk.Frame(
            restore_card,
            bg="white"
        )

        selection_frame.pack(
            fill="x",
            pady=5
        )

        self.backup_path_var = tk.StringVar()

        ttk.Entry(
            selection_frame,
            textvariable=self.backup_path_var,
            state="readonly"
        ).pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        ttk.Button(
            selection_frame,
            text="Browse Backup",
            command=self.select_backup
        ).pack(side="right")

        ttk.Button(
            restore_card,
            text="Restore Selected Backup",
            command=self.restore_database
        ).pack(
            anchor="w",
            pady=(15, 0)
        )

        # Information section

        info_card = tk.Frame(
            content,
            bg="#E0EAF5",
            padx=22,
            pady=20
        )

        info_card.pack(
            fill="x",
            pady=5
        )

        tk.Label(
            info_card,
            text="IMPORTANT BACKUP INFORMATION",
            font=("Segoe UI", 11, "bold"),
            bg="#E0EAF5",
            fg="#172B4D"
        ).pack(anchor="w")

        information = (
            "• Save backups in a safe location outside the project folder.\n"
            "• Restoring a backup replaces the current database records.\n"
            "• A safety copy of the current database is created before restoration.\n"
            "• Close other application windows before restoring a backup."
        )

        tk.Label(
            info_card,
            text=information,
            font=("Segoe UI", 9),
            bg="#E0EAF5",
            fg="#334155",
            justify="left"
        ).pack(
            anchor="w",
            pady=(10, 0)
        )

    # ==========================================
    # CREATE BACKUP
    # ==========================================

    def create_database_backup(self):

        file_path = filedialog.asksaveasfilename(
            title="Save Database Backup",
            defaultextension=".db",
            initialfile="publishing_backup.db",
            filetypes=[
                ("SQLite Database", "*.db"),
                ("All Files", "*.*")
            ]
        )

        if not file_path:
            return

        try:

            create_backup(file_path)
            record_activity_safely(
                self.admin_username,
                "BACKUP_CREATED",
                "Created database backup"
            )

            messagebox.showinfo(
                "Backup Successful",
                f"Database backup created successfully!\n\n"
                f"Location:\n{file_path}"
            )

        except Exception as error:

            messagebox.showerror(
                "Backup Failed",
                str(error)
            )

    # ==========================================
    # SELECT BACKUP
    # ==========================================

    def select_backup(self):

        file_path = filedialog.askopenfilename(
            title="Select Database Backup",
            filetypes=[
                ("SQLite Database", "*.db"),
                ("All Files", "*.*")
            ]
        )

        if file_path:

            self.selected_backup = file_path
            self.backup_path_var.set(file_path)

    # ==========================================
    # RESTORE DATABASE
    # ==========================================

    def restore_database(self):

        if not self.selected_backup:

            messagebox.showwarning(
                "Backup Required",
                "Please select a database backup first."
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Database Restoration",
            "Restoring this backup will replace the current "
            "database records.\n\n"
            "A safety backup will be created first.\n\n"
            "Do you want to continue?"
        )

        if not confirm:
            return

        try:

            restore_backup(self.selected_backup)
            record_activity_safely(
                self.admin_username,
                "BACKUP_RESTORED",
                f"Restored database backup: "
                f"{Path(self.selected_backup).name}"
            )

            messagebox.showinfo(
                "Restore Successful",
                "Database restored successfully!\n\n"
                "Please restart the application to ensure "
                "all screens display the restored records."
            )

            self.selected_backup = None
            self.backup_path_var.set("")

        except Exception as error:

            messagebox.showerror(
                "Restore Failed",
                str(error)
            )
