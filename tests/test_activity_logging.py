import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from database.create_tables import create_tables
from gui.authors_page import AuthorsPage
from gui.books_page import BooksPage
from modules.activity_log import (
    get_all_activities,
    initialize_activity_log_table,
    record_activity_safely,
)
from modules.author_management import add_author, get_all_authors
from modules.book_management import add_book
from modules.royalty_management import add_royalty, get_all_royalties


class ApplicationRegressionTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_patcher = patch(
            "database.db_connection.DATABASE_PATH",
            Path(self.temp_dir.name) / "publishing.db"
        )
        self.database_patcher.start()
        create_tables()
        initialize_activity_log_table()

        self.page = object.__new__(AuthorsPage)
        self.page.admin_username = "publisher_admin"
        self.page.selected_author_id = None
        self.page.validate_form = Mock()
        self.page.clear_form = Mock()
        self.page.load_authors = Mock()
        self.page.name_var = Mock()

    def tearDown(self):
        self.database_patcher.stop()
        self.temp_dir.cleanup()

    def test_successful_author_crud_records_each_action(self):
        self.page.validate_form.return_value = (
            "Avery Author",
            "avery@example.com",
            "1234567890",
            "account-ref"
        )

        with (
            patch("gui.authors_page.messagebox.showinfo"),
            patch("gui.authors_page.messagebox.showwarning"),
            patch("gui.authors_page.messagebox.showerror"),
            patch("gui.authors_page.messagebox.askyesno", return_value=True),
        ):
            self.page.add_record()
            author_id = get_all_authors()[0][0]

            self.page.selected_author_id = author_id
            self.page.validate_form.return_value = (
                "Avery Updated",
                "avery.updated@example.com",
                "1234567890",
                "account-ref"
            )
            self.page.update_record()

            self.page.selected_author_id = author_id
            self.page.name_var.get.return_value = "Avery Updated"
            self.page.delete_record()

        activities = get_all_activities()
        self.assertEqual(
            [row[2] for row in reversed(activities)],
            ["AUTHOR_ADDED", "AUTHOR_UPDATED", "AUTHOR_DELETED"]
        )
        self.assertTrue(all(row[1] == "publisher_admin" for row in activities))
        self.assertIn("Avery Author", activities[-1][3])
        self.assertIn("Avery Updated", activities[1][3])
        self.assertIn(str(author_id), activities[0][3])
        for row in activities:
            self.assertTrue(row[4])

    def test_failed_or_missing_author_operations_do_not_log(self):
        add_author(
            "Existing Author",
            "existing@example.com",
            "",
            ""
        )
        existing_author_id = get_all_authors()[0][0]
        add_book(
            "ISBN-TEST-1",
            existing_author_id,
            "Linked Book",
            "Fiction",
            10.0,
            10.0,
            5,
            0,
            "Review"
        )

        with (
            patch("gui.authors_page.messagebox.showinfo"),
            patch("gui.authors_page.messagebox.showwarning") as showwarning,
            patch("gui.authors_page.messagebox.showerror"),
            patch("gui.authors_page.messagebox.askyesno", return_value=True),
        ):
            self.page.validate_form.return_value = None
            self.page.add_record()

            self.page.validate_form.return_value = (
                "Duplicate Author",
                "existing@example.com",
                "",
                ""
            )
            self.page.add_record()

            self.page.selected_author_id = 99999
            self.page.validate_form.return_value = (
                "Missing Author",
                "missing@example.com",
                "",
                ""
            )
            self.page.update_record()

            self.page.selected_author_id = 99999
            self.page.delete_record()

            self.page.selected_author_id = existing_author_id
            self.page.delete_record()

        self.assertEqual(get_all_activities(), [])
        self.assertGreaterEqual(showwarning.call_count, 2)

    def test_activity_logging_errors_do_not_escape(self):
        with (
            patch(
                "modules.activity_log.record_activity",
                side_effect=sqlite3.OperationalError("database unavailable")
            ),
            self.assertLogs("modules.activity_log", level="ERROR"),
        ):
            result = record_activity_safely(
                "publisher_admin",
                "AUTHOR_ADDED",
                "Registered author"
            )

        self.assertFalse(result)

    def test_book_form_rejects_non_finite_prices(self):
        page = object.__new__(BooksPage)
        page.isbn_var = Mock(get=lambda: "ISBN-TEST-2")
        page.author_var = Mock(get=lambda: "Avery Author")
        page.title_var = Mock(get=lambda: "Test Book")
        page.genre_var = Mock(get=lambda: "Fiction")
        page.mrp_var = Mock(get=lambda: "inf")
        page.royalty_var = Mock(get=lambda: "10")
        page.print_var = Mock(get=lambda: "5")
        page.sold_var = Mock(get=lambda: "0")
        page.status_var = Mock(get=lambda: "Review")

        with patch("gui.books_page.messagebox.showwarning"):
            self.assertIsNone(page.validate_form())

    def test_royalty_rejects_invalid_quarters_and_copy_counts(self):
        author_id = add_author(
            "Royalty Author",
            "royalty@example.com",
            "",
            ""
        )
        add_book(
            "ISBN-ROYALTY-1",
            author_id,
            "Published Book",
            "Fiction",
            10.0,
            10.0,
            5,
            0,
            "Published"
        )

        with self.assertRaises(ValueError):
            add_royalty("ISBN-ROYALTY-1", "2026-Q5", 1)

        with self.assertRaises(ValueError):
            add_royalty("ISBN-ROYALTY-1", "2026-Q1", "1")

        self.assertEqual(get_all_royalties(), [])
        self.assertEqual(
            add_royalty("ISBN-ROYALTY-1", "2026-Q1", 1),
            1.0
        )
        self.assertEqual(len(get_all_royalties()), 1)


if __name__ == "__main__":
    unittest.main()
