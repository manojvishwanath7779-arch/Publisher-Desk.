
import tkinter as tk
from tkinter import ttk, messagebox

from modules.auth_management import (
    initialize_auth_table,
    admin_exists,
    create_admin,
    authenticate_admin
)

from modules.activity_log import (
    initialize_activity_log_table,
    record_activity_safely,
)

from gui.theme import COLORS, apply_widget_theme, configure_styles


class LoginPage(tk.Frame):

    def __init__(self, parent, on_login_success):

        super().__init__(
            parent,
            bg=COLORS["background"]
        )

        self.on_login_success = on_login_success

        initialize_auth_table()
        initialize_activity_log_table()

        self.setup_styles()
        self.create_widgets()
        apply_widget_theme(self)

    # ==========================================
    # STYLES
    # ==========================================

    def setup_styles(self):
        configure_styles(self)

    # ==========================================
    # MAIN GUI
    # ==========================================

    def create_widgets(self):
        self.configure(bg=COLORS["background"])

        outer_frame = tk.Frame(self, bg=COLORS["background"])
        outer_frame.place(
            relx=0.5,
            rely=0.5,
            relwidth=0.94,
            relheight=0.9,
            anchor="center",
        )
        outer_frame.columnconfigure(0, weight=1, uniform="login_columns")
        outer_frame.columnconfigure(1, weight=1, uniform="login_columns")
        outer_frame.rowconfigure(0, weight=1)

        brand_panel = tk.Frame(outer_frame, bg=COLORS["background"])
        brand_panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(24, 24),
            pady=28,
        )

        tk.Label(
            brand_panel,
            text="PUBLISHER DESK",
            font=("Segoe UI", 12, "bold"),
            bg=COLORS["background"],
            fg=COLORS["gold"],
        ).pack(anchor="w", pady=(8, 0))

        tk.Label(
            brand_panel,
            text="A brighter future for every story.",
            font=("Segoe UI", 22, "bold"),
            bg=COLORS["background"],
            fg=COLORS["text"],
        ).pack(anchor="w", pady=(9, 0))

        tk.Label(
            brand_panel,
            text="Publishing intelligence, from first draft to final royalty.",
            font=("Segoe UI", 10),
            bg=COLORS["background"],
            fg=COLORS["text_muted"],
        ).pack(anchor="w", pady=(7, 0))

        self._create_publishing_art(brand_panel)

        tk.Label(
            brand_panel,
            text="Where Stories Become Success.",
            font=("Segoe UI", 12, "bold"),
            bg=COLORS["background"],
            fg=COLORS["text"],
        ).pack(anchor="w", pady=(3, 0))

        self.login_card = tk.Frame(
            outer_frame,
            bg=COLORS["surface"],
            width=500,
            height=470,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["gold"],
            highlightthickness=1,
        )
        self.login_card.grid_propagate(False)
        self.login_card.grid(
            row=0,
            column=1,
            sticky="",
            padx=6,
        )

        self.form_content = tk.Frame(
            self.login_card,
            bg=COLORS["surface"],
        )
        self.form_content.place(
            relx=0.5,
            rely=0.5,
            relwidth=0.84,
            anchor="center",
        )

        tk.Label(
            self.form_content,
            text="PUBLISHER DESK",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["surface"],
            fg=COLORS["gold"],
        ).pack(anchor="w", pady=(0, 12))

        # Form title

        self.form_title = tk.Label(
            self.form_content,
            text="Administrator Login",
            font=("Segoe UI", 17, "bold"),
            bg=COLORS["surface"],
            fg=COLORS["text"],
        )

        self.form_title.pack(anchor="w", pady=(0, 6))

        self.description = tk.Label(
            self.form_content,
            text="Sign in to access your publishing dashboard",
            font=("Segoe UI", 9),
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
        )

        self.description.pack(anchor="w", pady=(0, 17))

        # Username

        tk.Label(
            self.form_content,
            text="Username",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w")

        self.username_var = tk.StringVar()

        self.username_entry = ttk.Entry(
            self.form_content,
            textvariable=self.username_var,
            width=36,
            style="Login.TEntry",
        )

        self.username_entry.pack(
            fill="x",
            pady=(6, 14)
        )

        # Password

        tk.Label(
            self.form_content,
            text="Password",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w")

        self.password_var = tk.StringVar()

        self.password_entry = ttk.Entry(
            self.form_content,
            textvariable=self.password_var,
            show="*",
            width=36,
            style="Login.TEntry",
        )

        self.password_entry.pack(
            fill="x",
            pady=(6, 8)
        )

        # Confirm password (used only during setup)

        self.confirm_label = tk.Label(
            self.form_content,
            text="Confirm Password",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["surface"],
            fg=COLORS["text"],
        )

        self.confirm_var = tk.StringVar()

        self.confirm_entry = ttk.Entry(
            self.form_content,
            textvariable=self.confirm_var,
            show="*",
            width=36,
            style="Login.TEntry",
        )

        # Show password

        self.show_password_var = tk.BooleanVar(value=False)

        self.show_password_check = ttk.Checkbutton(
            self.form_content,
            text="Show Password",
            variable=self.show_password_var,
            command=self.toggle_password
        )

        self.show_password_check.pack(
            anchor="w",
            pady=(0, 14)
        )

        # Action button

        self.action_button = ttk.Button(
            self.form_content,
            text="Sign In",
            style="Login.TButton",
            command=self.handle_action
        )

        self.action_button.pack(
            fill="x",
            pady=(0, 12)
        )

        # Footer information

        self.footer_label = tk.Label(
            self.form_content,
            text="Authorized administrator access only",
            font=("Segoe UI", 8),
            bg=COLORS["surface"],
            fg=COLORS["text_subtle"],
        )

        self.footer_label.pack(anchor="center")

        # Enter key support

        self.password_entry.bind(
            "<Return>",
            lambda event: self.handle_action()
        )

        self.confirm_entry.bind(
            "<Return>",
            lambda event: self.handle_action()
        )

        # Determine whether setup or login is required

        if admin_exists():
            self.show_login_mode()
        else:
            self.show_setup_mode()

    def _create_publishing_art(self, parent):
        art_holder = tk.Frame(parent, bg=COLORS["background"])
        art_holder.pack(fill="both", expand=True, pady=(18, 12))

        art = tk.Canvas(
            art_holder,
            width=520,
            height=330,
            bg=COLORS["background"],
            highlightthickness=0,
            bd=0,
        )
        art.place(relx=0.5, rely=0.5, anchor="center")

        for radius, color, width in (
            (142, COLORS["sidebar_deep"], 2),
            (122, COLORS["sidebar"], 2),
            (102, COLORS["forest_hover"], 1),
        ):
            art.create_oval(
                260 - radius,
                162 - radius,
                260 + radius,
                162 + radius,
                outline=color,
                width=width,
            )

        art.create_oval(
            125,
            245,
            395,
            288,
            fill=COLORS["shadow"],
            outline="",
        )
        art.create_polygon(
            108, 116, 255, 153, 255, 302, 108, 267,
            96, 253, 96, 107,
            fill=COLORS["forest"],
            outline=COLORS["gold"],
            width=3,
        )
        art.create_polygon(
            265, 153, 412, 116, 424, 107, 424, 253,
            412, 267, 265, 302,
            fill=COLORS["sidebar"],
            outline=COLORS["gold"],
            width=3,
        )
        art.create_polygon(
            113, 123, 253, 158, 253, 291, 113, 259,
            fill="#F8F1E3",
            outline=COLORS["gold_light"],
            width=2,
        )
        art.create_polygon(
            267, 158, 407, 123, 407, 259, 267, 291,
            fill="#EFE5D0",
            outline=COLORS["sage"],
            width=2,
        )
        art.create_line(
            260, 154, 260, 300,
            fill=COLORS["gold_light"],
            width=4,
        )

        for offset in range(3):
            y = 174 + offset * 14
            art.create_line(
                137, y, 225, y + 22,
                fill=COLORS["gold"],
                width=1,
            )
            art.create_line(
                295, y + 22, 383, y,
                fill=COLORS["sage"],
                width=1,
            )

        art.create_line(
            112, 95, 165, 79, 205, 89,
            fill=COLORS["gold"],
            width=2,
            smooth=True,
        )
        art.create_line(
            315, 88, 356, 76, 405, 94,
            fill=COLORS["sage"],
            width=2,
            smooth=True,
        )

    # ==========================================
    # FIRST-TIME ADMIN SETUP
    # ==========================================

    def show_setup_mode(self):

        self.is_setup_mode = True

        self.form_title.config(
            text="Create Administrator Account"
        )

        self.description.config(
            text="Set up your first administrator account"
        )

        self.action_button.config(
            text="Create Admin Account"
        )

        self.confirm_label.pack(
            anchor="w",
            before=self.show_password_check
        )

        self.confirm_entry.pack(
            fill="x",
            pady=(6, 16),
            before=self.show_password_check
        )

        self.footer_label.config(
            text="Create a secure administrator account to continue"
        )

        self.username_entry.focus_set()

    # ==========================================
    # NORMAL LOGIN MODE
    # ==========================================

    def show_login_mode(self):

        self.is_setup_mode = False

        self.form_title.config(
            text="Administrator Login"
        )

        self.description.config(
            text="Sign in to access your publishing dashboard"
        )

        self.action_button.config(
            text="Sign In"
        )

        self.confirm_label.pack_forget()
        self.confirm_entry.pack_forget()

        self.confirm_var.set("")

        self.footer_label.config(
            text="Authorized administrator access only"
        )

        self.username_entry.focus_set()

    # ==========================================
    # SHOW / HIDE PASSWORD
    # ==========================================

    def toggle_password(self):

        if self.show_password_var.get():

            self.password_entry.config(show="")
            self.confirm_entry.config(show="")

        else:

            self.password_entry.config(show="*")
            self.confirm_entry.config(show="*")

    # ==========================================
    # HANDLE LOGIN OR ACCOUNT CREATION
    # ==========================================

    def handle_action(self):

        username = self.username_var.get().strip()
        password = self.password_var.get()

        if not username or not password:

            messagebox.showwarning(
                "Missing Information",
                "Please enter both username and password."
            )

            return

        if self.is_setup_mode:

            confirm_password = self.confirm_var.get()

            if password != confirm_password:

                messagebox.showerror(
                    "Password Mismatch",
                    "The passwords do not match."
                )

                return

            self.create_first_admin(
                username,
                password
            )

        else:

            self.login_admin(
                username,
                password
            )

    # ==========================================
    # CREATE ADMINISTRATOR
    # ==========================================

    def create_first_admin(self, username, password):

        try:

            create_admin(
                username,
                password
            )

            messagebox.showinfo(
                "Account Created",
                "Administrator account created successfully!\n\n"
                "You can now log in using your credentials."
            )

            self.password_var.set("")
            self.confirm_var.set("")

            self.show_login_mode()

        except ValueError as error:

            messagebox.showerror(
                "Account Creation Error",
                str(error)
            )

        except Exception as error:

            messagebox.showerror(
                "Unexpected Error",
                str(error)
            )

    # ==========================================
    # ADMIN LOGIN
    # ==========================================

    def login_admin(self, username, password):

        try:

            authenticated = authenticate_admin(
                username,
                password
            )

            if authenticated:

                # Record successful administrator login

                record_activity_safely(
                    username,
                    "LOGIN",
                    "Administrator logged into Publisher Desk"
                )

                messagebox.showinfo(
                    "Login Successful",
                    f"Welcome, {username}!"
                )

                self.password_var.set("")

                self.on_login_success(username)

            else:

                messagebox.showerror(
                    "Login Failed",
                    "Invalid username or password."
                )

                self.password_var.set("")
                self.password_entry.focus_set()

        except Exception as error:

            messagebox.showerror(
                "Login Error",
                str(error)
            )
