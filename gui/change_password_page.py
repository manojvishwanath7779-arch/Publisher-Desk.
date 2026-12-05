
import tkinter as tk
from tkinter import messagebox

from modules.auth_management import change_admin_password
from modules.activity_log import record_activity_safely
from gui.theme import apply_widget_theme, configure_styles


class ChangePasswordPage(tk.Toplevel):

    def __init__(self, parent, admin_username):

        super().__init__(parent)

        self.admin_username = admin_username

        self.title("Change Password | Publisher Desk")
        self.geometry("500x570")
        self.resizable(False, False)
        self.configure(bg="#F1F5F9")

        self.transient(parent)
        self.grab_set()

        self.show_password = False

        configure_styles(self)
        self.create_widgets()
        apply_widget_theme(self)

    def create_widgets(self):

        container = tk.Frame(
            self,
            bg="white",
            padx=40,
            pady=35
        )

        container.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        tk.Label(
            container,
            text="Change Password",
            font=("Segoe UI", 21, "bold"),
            bg="white",
            fg="#0F172A"
        ).pack(anchor="w")

        tk.Label(
            container,
            text="Update your administrator account password.",
            font=("Segoe UI", 10),
            bg="white",
            fg="#64748B"
        ).pack(anchor="w", pady=(5, 25))

        self.create_password_field(
            container,
            "Current Password",
            "current_password"
        )

        self.create_password_field(
            container,
            "New Password",
            "new_password"
        )

        self.create_password_field(
            container,
            "Confirm New Password",
            "confirm_password"
        )

        self.show_var = tk.BooleanVar(value=False)

        tk.Checkbutton(
            container,
            text="Show passwords",
            variable=self.show_var,
            command=self.toggle_password_visibility,
            font=("Segoe UI", 9),
            bg="white",
            fg="#475569",
            activebackground="white",
            cursor="hand2"
        ).pack(anchor="w", pady=(5, 20))

        tk.Button(
            container,
            text="Update Password",
            command=self.update_password,
            font=("Segoe UI", 10, "bold"),
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            relief="flat",
            bd=0,
            padx=15,
            pady=12,
            cursor="hand2"
        ).pack(fill="x", pady=(5, 10))

        tk.Button(
            container,
            text="Cancel",
            command=self.destroy,
            font=("Segoe UI", 10, "bold"),
            bg="#E2E8F0",
            fg="#334155",
            activebackground="#CBD5E1",
            relief="flat",
            bd=0,
            pady=10,
            cursor="hand2"
        ).pack(fill="x")

    def create_password_field(self, parent, label, attribute):

        tk.Label(
            parent,
            text=label,
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#334155"
        ).pack(anchor="w", pady=(8, 6))

        entry = tk.Entry(
            parent,
            font=("Segoe UI", 11),
            show="*",
            relief="solid",
            bd=1,
            bg="#F8FAFC",
            fg="#0F172A",
            insertbackground="#0F172A"
        )

        entry.pack(fill="x", ipady=9)

        setattr(self, attribute, entry)

    def toggle_password_visibility(self):

        self.show_password = self.show_var.get()

        password_character = "" if self.show_password else "*"

        self.current_password.config(show=password_character)
        self.new_password.config(show=password_character)
        self.confirm_password.config(show=password_character)

    def update_password(self):

        current = self.current_password.get()
        new = self.new_password.get()
        confirm = self.confirm_password.get()

        if not current or not new or not confirm:

            messagebox.showwarning(
                "Missing Information",
                "Please fill in all password fields.",
                parent=self
            )

            return

        if len(new) < 8:

            messagebox.showwarning(
                "Weak Password",
                "Your new password must contain at least 8 characters.",
                parent=self
            )

            return

        if len(new) > 128:

            messagebox.showwarning(
                "Password Too Long",
                "Your new password cannot exceed 128 characters.",
                parent=self
            )

            return

        if new != confirm:

            messagebox.showerror(
                "Password Mismatch",
                "The new password and confirmation do not match.",
                parent=self
            )

            return

        if current == new:

            messagebox.showwarning(
                "Invalid Password",
                "Your new password must be different from your current password.",
                parent=self
            )

            return

        try:

            success = change_admin_password(
                self.admin_username,
                current,
                new
            )

            if success:

                # Record successful password change

                record_activity_safely(
                    self.admin_username,
                    "PASSWORD_CHANGE",
                    "Administrator changed account password"
                )

                messagebox.showinfo(
                    "Password Updated",
                    "Your administrator password has been updated successfully.",
                    parent=self
                )

                self.destroy()

        except ValueError as error:

            messagebox.showerror(
                "Password Update Failed",
                str(error),
                parent=self
            )

        except Exception as error:

            messagebox.showerror(
                "Unexpected Error",
                f"Unable to update password:\n\n{error}",
                parent=self
            )
