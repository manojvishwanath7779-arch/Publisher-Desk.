
import tkinter as tk

from gui.login_page import LoginPage
from gui.dashboard import Dashboard
from gui.theme import COLORS, configure_styles


def main():

    root = tk.Tk()

    root.title("Publisher Desk | Book Publishing House Management")
    root.geometry("1400x850")
    root.minsize(1100, 700)
    root.configure(bg=COLORS["background"])
    configure_styles(root)

    def clear_window():
        for widget in root.winfo_children():
            widget.destroy()

    def show_login():
        clear_window()

        login_page = LoginPage(
            root,
            on_login_success=show_dashboard
        )

        login_page.pack(
            fill="both",
            expand=True
        )

    def show_dashboard(admin_username):
        clear_window()

        application = Dashboard(
            root,
            on_logout=show_login,
            admin_username=admin_username
        )

        application.pack(
            fill="both",
            expand=True
        )

    show_login()

    root.mainloop()


if __name__ == "__main__":
    main()
