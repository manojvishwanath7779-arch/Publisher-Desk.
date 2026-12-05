import csv
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.colors import to_rgba

from database.create_tables import create_tables
from gui.books_page import BooksPage
from gui.dashboard import Dashboard
from gui.login_page import LoginPage
from gui.manuscripts_page import ManuscriptsPage
from gui.royalties_page import RoyaltiesPage
from gui.theme import COLORS, _install_card_surface
from modules.activity_log import (
    get_all_activities,
    initialize_activity_log_table,
)
from modules.auth_management import (
    authenticate_admin,
    change_admin_password,
    create_admin,
    initialize_auth_table,
)
from modules.author_management import add_author, get_all_authors
from modules.backup_management import create_backup, restore_backup
from modules.book_management import (
    add_book,
    delete_book,
    get_all_books,
    search_book,
    update_book,
)
from modules.manuscript_tracking import (
    get_all_manuscripts,
    get_manuscript_by_isbn,
    search_manuscripts,
    update_editorial_status,
)
from modules.report_management import (
    export_to_csv,
    get_author_report,
    get_book_report,
    get_financial_report,
    get_royalty_report,
)
from modules.royalty_management import (
    add_royalty,
    get_all_royalties,
    get_royalty_summary,
    search_royalties,
    update_payment_status,
)


class ProjectAuditTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_patcher = patch(
            "database.db_connection.DATABASE_PATH",
            Path(self.temp_dir.name) / "publishing.db"
        )
        self.backup_path_patcher = patch(
            "modules.backup_management.DATABASE_PATH",
            Path(self.temp_dir.name) / "publishing.db"
        )
        self.database_patcher.start()
        self.backup_path_patcher.start()
        create_tables()
        initialize_auth_table()
        initialize_activity_log_table()

    def tearDown(self):
        self.backup_path_patcher.stop()
        self.database_patcher.stop()
        self.temp_dir.cleanup()

    def create_author(self, name="Test Author", email="test@example.com"):
        add_author(name, email, "1234567890", "test-account")
        return get_all_authors()[0][0]

    def create_book(
        self,
        author_id,
        isbn="ISBN-AUDIT-1",
        title="Audit Book",
        price=25.5,
        rate=8.0,
        printed=100,
        sold=0,
        genre="Fiction",
        status="Published",
    ):
        add_book(
            isbn,
            author_id,
            title,
            genre,
            price,
            rate,
            printed,
            sold,
            status,
        )

    def test_book_crud_and_search(self):
        author_id = self.create_author()
        page = object.__new__(BooksPage)
        page.admin_username = "audit-admin"
        page.selected_isbn = None
        page.validate_form = Mock(return_value=(
            "ISBN-AUDIT-1",
            author_id,
            "Audit Book",
            "Fiction",
            25.5,
            8.0,
            100,
            0,
            "Review",
        ))
        page.clear_form = Mock()
        page.load_books = Mock()
        page.title_var = Mock(get=lambda: "Audit Book")

        with (
            patch("gui.books_page.messagebox.showinfo"),
            patch("gui.books_page.messagebox.showwarning"),
            patch("gui.books_page.messagebox.showerror"),
            patch("gui.books_page.messagebox.askyesno", return_value=True),
        ):
            page.add_record()
            self.assertEqual(len(get_all_books()), 1)
            self.assertEqual(len(search_book("Audit Book")), 1)

            page.selected_isbn = "ISBN-AUDIT-1"
            page.validate_form.return_value = (
                "ISBN-AUDIT-1",
                author_id,
                "Updated Audit Book",
                "Fiction",
                30.0,
                7.5,
                120,
                0,
                "Review",
            )
            page.update_record()
            self.assertEqual(get_all_books()[0][1], "Updated Audit Book")

            page.delete_record()
            self.assertEqual(get_all_books(), [])

        actions = [row[2] for row in reversed(get_all_activities())]
        self.assertEqual(actions, ["BOOK_ADDED", "BOOK_UPDATED", "BOOK_DELETED"])

    def test_manuscript_status_search_and_activity(self):
        author_id = self.create_author()
        self.create_book(author_id, status="Review")
        page = object.__new__(ManuscriptsPage)
        page.admin_username = "audit-admin"
        page.selected_isbn = "ISBN-AUDIT-1"
        page.title_var = Mock(get=lambda: "Audit Book")
        page.status_var = Mock(get=lambda: "Approved")
        page.clear_form = Mock()
        page.load_manuscripts = Mock()

        self.assertEqual(len(get_all_manuscripts()), 1)
        self.assertEqual(len(search_manuscripts("Audit Book")), 1)

        with (
            patch("gui.manuscripts_page.messagebox.showinfo"),
            patch("gui.manuscripts_page.messagebox.showwarning"),
            patch("gui.manuscripts_page.messagebox.showerror"),
            patch(
                "gui.manuscripts_page.messagebox.askyesno",
                return_value=True
            ),
        ):
            page.update_status()

        self.assertEqual(
            get_manuscript_by_isbn("ISBN-AUDIT-1")[4],
            "Approved"
        )
        self.assertEqual(get_all_activities()[0][2], "MANUSCRIPT_STATUS_UPDATED")
        with self.assertRaises(ValueError):
            update_editorial_status("ISBN-AUDIT-1", "Invalid")
        self.assertFalse(update_editorial_status("missing-isbn", "Approved"))

    def test_royalty_calculations_inventory_and_payment(self):
        author_id = self.create_author()
        self.create_book(author_id)
        page = object.__new__(RoyaltiesPage)
        page.admin_username = "audit-admin"
        page.book_map = {
            "ISBN-AUDIT-1 - Audit Book": (
                "ISBN-AUDIT-1",
                "Audit Book",
                25.5,
                8.0,
                0,
                100,
            )
        }
        page.book_var = Mock(get=lambda: "ISBN-AUDIT-1 - Audit Book")
        page.quarter_var = Mock(get=lambda: "2026-Q1")
        page.copies_var = Mock(get=lambda: "1")
        page.clear_form = Mock()
        page.load_books = Mock()
        page.load_royalties = Mock()
        page.refresh_summary = Mock()

        with (
            patch("gui.royalties_page.messagebox.showinfo"),
            patch("gui.royalties_page.messagebox.showwarning"),
            patch("gui.royalties_page.messagebox.showerror"),
            patch(
                "gui.royalties_page.messagebox.askyesno",
                return_value=True
            ),
        ):
            page.generate_royalty()
            self.assertEqual(get_all_royalties()[0][6], 2.04)

            self.assertEqual(
                add_royalty("ISBN-AUDIT-1", "2026-Q2", 10),
                20.4
            )
            with self.assertRaises(sqlite3.IntegrityError):
                add_royalty("ISBN-AUDIT-1", "2026-Q1", 1)
            with self.assertRaises(ValueError):
                add_royalty("ISBN-AUDIT-1", "2026-Q3", 90)

            records = get_all_royalties()
            page.selected_royalty_id = records[1][0]
            page.change_payment_status("Paid")

        self.assertEqual(search_royalties("2026-Q2")[0][6], 20.4)
        total, paid, pending, count = get_royalty_summary()
        self.assertAlmostEqual(total, 22.44)
        self.assertEqual((paid, pending, count), (2.04, 20.4, 2))
        activities = get_all_activities()
        self.assertEqual(
            [row[2] for row in reversed(activities)],
            ["ROYALTY_ADDED", "ROYALTY_PAYMENT_UPDATED"]
        )

    def test_reports_financial_summary_and_csv_export(self):
        author_id = self.create_author()
        self.create_book(author_id)
        add_royalty("ISBN-AUDIT-1", "2026-Q1", 4)

        books = get_book_report()
        authors = get_author_report()
        royalties = get_royalty_report()
        self.assertEqual(len(books), 1)
        self.assertEqual(books[0][1], "Audit Book")
        self.assertEqual(authors[0][-1], 1)
        self.assertEqual(royalties[0][5], 4)
        self.assertEqual(get_financial_report(), (8.16, 0, 8.16))

        csv_path = Path(self.temp_dir.name) / "book_report.csv"
        export_to_csv(csv_path, ["ISBN", "Title"], books)
        with csv_path.open(encoding="utf-8-sig", newline="") as file:
            exported = list(csv.reader(file))
        self.assertEqual(exported[0], ["ISBN", "Title"])
        self.assertEqual(exported[1][0:2], ["ISBN-AUDIT-1", "Audit Book"])

    def test_backup_restore_round_trip_preserves_backup_data(self):
        author_id = self.create_author()
        self.create_book(author_id)
        backup_path = Path(self.temp_dir.name) / "publishing-backup.db"
        create_backup(backup_path)

        add_author("Added Later", "later@example.com", "", "")
        self.assertEqual(len(get_all_authors()), 2)

        restore_backup(backup_path)
        self.assertEqual(len(get_all_authors()), 1)
        self.assertEqual(len(get_all_books()), 1)
        self.assertTrue(
            list(Path(self.temp_dir.name).glob("publishing_before_restore_*.db"))
        )

    def test_authentication_and_password_change(self):
        create_admin("audit-admin", "OriginalPass123")
        self.assertTrue(authenticate_admin("audit-admin", "OriginalPass123"))
        self.assertFalse(authenticate_admin("audit-admin", "WrongPass123"))

        self.assertTrue(change_admin_password(
            "audit-admin",
            "OriginalPass123",
            "UpdatedPass456"
        ))
        self.assertFalse(authenticate_admin("audit-admin", "OriginalPass123"))
        self.assertTrue(authenticate_admin("audit-admin", "UpdatedPass456"))

    def test_login_and_logout_handlers_record_only_confirmed_actions(self):
        create_admin("audit-admin", "OriginalPass123")
        login_page = object.__new__(LoginPage)
        login_page.on_login_success = Mock()
        login_page.password_var = Mock()
        login_page.password_entry = Mock()

        with (
            patch("gui.login_page.messagebox.showinfo"),
            patch("gui.login_page.messagebox.showerror"),
        ):
            login_page.login_admin("audit-admin", "OriginalPass123")
            login_page.login_admin("audit-admin", "IncorrectPass123")

        self.assertEqual(
            [row[2] for row in get_all_activities()],
            ["LOGIN"]
        )
        login_page.on_login_success.assert_called_once_with("audit-admin")

        dashboard = object.__new__(Dashboard)
        dashboard.admin_username = "audit-admin"
        dashboard.on_logout = Mock()
        with patch(
            "gui.dashboard.messagebox.askyesno",
            return_value=True
        ):
            dashboard.logout()

        self.assertEqual(
            [row[2] for row in get_all_activities()],
            ["LOGOUT", "LOGIN"]
        )
        dashboard.on_logout.assert_called_once_with()

    def test_dashboard_cards_and_chart_aggregates(self):
        author_id = self.create_author()
        self.create_book(author_id, status="Published", sold=1)
        add_author(
            "Second Author",
            "second@example.com",
            "",
            ""
        )
        second_author_id = get_all_authors()[0][0]
        self.create_book(
            second_author_id,
            isbn="ISBN-AUDIT-2",
            title="Second Book",
            genre="Education",
            status="Approved"
        )
        add_royalty("ISBN-AUDIT-1", "2026-Q1", 1)

        dashboard = object.__new__(Dashboard)
        data = dashboard.get_analytics_data()

        self.assertEqual(data["authors"], 2)
        self.assertEqual(data["books"], 2)
        self.assertEqual(data["published"], 1)
        self.assertEqual(data["pending_royalty"], 2.04)
        self.assertEqual(set(data["genres"]), {("Fiction", 1), ("Education", 1)})
        self.assertEqual(
            set(data["manuscript_status"]),
            {("Published", 1), ("Approved", 1)}
        )
        self.assertEqual(data["royalty_status"], [("Pending", 1)])
        self.assertEqual((data["printed"], data["sold"]), (200, 2))

        def new_canvas():
            figure = Figure()
            figure.add_subplot(111)
            return FigureCanvasAgg(figure)

        dashboard.stat_variables = {
            key: Mock()
            for key in ("authors", "books", "published", "pending_royalty")
        }
        dashboard.genre_chart = new_canvas()
        dashboard.manuscript_chart = new_canvas()
        dashboard.royalty_chart = new_canvas()
        dashboard.sales_chart = new_canvas()

        with patch("gui.dashboard.messagebox.showerror") as showerror:
            dashboard.refresh_analytics()

        showerror.assert_not_called()
        self.assertEqual(
            {tick.get_text() for tick in dashboard.genre_chart.figure.axes[0].get_yticklabels()},
            {"Fiction", "Education"}
        )
        self.assertEqual(
            {tick.get_text() for tick in dashboard.manuscript_chart.figure.axes[0].get_yticklabels()},
            {"Published", "Approved"}
        )
        self.assertEqual(
            [patch.get_width() for patch in dashboard.sales_chart.figure.axes[0].patches],
            [200, 2]
        )

    def test_dashboard_matplotlib_charts_render_data_and_empty_states(self):
        dashboard = object.__new__(Dashboard)

        def new_canvas():
            figure = Figure()
            figure.add_subplot(111)
            return FigureCanvasAgg(figure)

        chart_groups = (
            [("Fiction", 3), ("History", 1)],
            [("Review", 2)],
            [("Paid", 2), ("Pending", 1)],
        )

        for records in chart_groups:
            canvas = new_canvas()
            dashboard.draw_bar_chart(canvas, records)
            canvas.draw()
            axis = canvas.figure.axes[0]
            self.assertEqual(
                canvas.figure.get_facecolor(),
                to_rgba(COLORS["surface"])
            )
            self.assertEqual(
                axis.get_facecolor(),
                to_rgba(COLORS["surface_raised"])
            )
            self.assertEqual(len(axis.patches), len(records))
            self.assertEqual(
                axis.patches[0].get_facecolor(),
                to_rgba(COLORS["gold"])
            )
            self.assertEqual(
                [tick.get_text() for tick in axis.get_yticklabels()],
                [label for label, _ in records]
            )

        empty_canvas = new_canvas()
        dashboard.draw_bar_chart(empty_canvas, [])
        empty_canvas.draw()
        self.assertIn(
            "No data available",
            [text.get_text() for text in empty_canvas.figure.axes[0].texts]
        )

        copies_canvas = new_canvas()
        dashboard.draw_copies_chart(copies_canvas, 500, 120)
        copies_canvas.draw()
        self.assertEqual(len(copies_canvas.figure.axes[0].patches), 2)
        self.assertEqual(
            [patch.get_facecolor() for patch in copies_canvas.figure.axes[0].patches],
            [to_rgba(COLORS["forest"]), to_rgba(COLORS["mustard"])]
        )

        empty_copies_canvas = new_canvas()
        dashboard.draw_copies_chart(empty_copies_canvas, 0, 0)
        empty_copies_canvas.draw()
        self.assertIn(
            "No copy data available",
            [text.get_text() for text in empty_copies_canvas.figure.axes[0].texts]
        )


class ThemeRegressionTests(unittest.TestCase):

    def test_card_surface_uses_window_stacking_api(self):
        widget = Mock()
        widget._publisher_theme_card_installed = False
        canvas = Mock()

        with (
            patch("gui.theme.tk.Canvas", return_value=canvas),
            patch("gui.theme.tk.Misc.lower") as lower_window,
        ):
            _install_card_surface(widget, COLORS["surface"])

        lower_window.assert_called_once_with(canvas)
        canvas.lower.assert_not_called()


if __name__ == "__main__":
    unittest.main()
