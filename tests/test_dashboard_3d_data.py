import os
import sqlite3
import tempfile
import unittest

from gui.dashboard_3d_data import format_compact, format_money, load_snapshot


class Dashboard3DDataTests(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        conn = sqlite3.connect(self.path)
        conn.executescript(
            """
            CREATE TABLE authors (author_id INTEGER PRIMARY KEY, name TEXT);
            CREATE TABLE books (book_id INTEGER PRIMARY KEY, title TEXT, genre TEXT, author_id INTEGER,
                                price REAL, printed_copies INTEGER, sold_copies INTEGER);
            CREATE TABLE manuscripts (id INTEGER PRIMARY KEY, title TEXT, status TEXT);
            CREATE TABLE royalties (id INTEGER PRIMARY KEY, book_id INTEGER, royalty_amount REAL,
                                    payment_status TEXT);
            INSERT INTO authors VALUES (1, 'A. Writer'), (2, 'B. Poet');
            INSERT INTO books VALUES (1, 'First', 'Fiction', 1, 100, 1000, 400),
                                     (2, 'Second', 'Poetry', 2, 200, 500, 500),
                                     (3, 'Third', NULL, NULL, NULL, 0, 0);
            INSERT INTO manuscripts (title, status) VALUES ('m1', 'Submitted'), ('m2', 'Submitted'),
                                                           ('m3', 'under_review');
            INSERT INTO royalties (book_id, royalty_amount, payment_status)
                VALUES (1, 50, 'Paid'), (2, 70, 'Pending'), (2, 30, 'Pending');
            """
        )
        conn.commit()
        conn.close()

    def tearDown(self):
        os.remove(self.path)

    def test_reads_live_database(self):
        snap = load_snapshot(self.path)
        self.assertEqual(snap.source, "database")
        self.assertEqual(snap.total_titles, 3)
        self.assertEqual(snap.total_authors, 2)
        self.assertEqual(snap.copies_sold, 900)
        self.assertEqual(snap.copies_printed, 1500)
        self.assertAlmostEqual(snap.sales_value, 100 * 400 + 200 * 500)
        self.assertEqual(snap.top_books(1)[0].title, "Second")
        self.assertEqual(snap.top_books(1)[0].author, "B. Poet")
        self.assertEqual(snap.manuscript_status, {"Submitted": 2, "Under Review": 1})
        self.assertEqual(snap.royalty_status, {"Paid": 1, "Pending": 2})
        self.assertAlmostEqual(snap.royalties_paid, 50)
        self.assertAlmostEqual(snap.royalties_pending, 100)

    def test_never_writes(self):
        before = os.path.getmtime(self.path)
        load_snapshot(self.path)
        self.assertEqual(before, os.path.getmtime(self.path))

    def test_alternative_column_names(self):
        conn = sqlite3.connect(self.path)
        conn.executescript(
            "DROP TABLE books; CREATE TABLE books (id INTEGER, book_title TEXT, category TEXT, copies_sold INT);"
            "INSERT INTO books VALUES (1, 'Alt', 'Essays', 7);"
        )
        conn.close()
        snap = load_snapshot(self.path)
        self.assertEqual(snap.books[0].title, "Alt")
        self.assertEqual(snap.books[0].genre, "Essays")
        self.assertEqual(snap.copies_sold, 7)
        self.assertIsNone(snap.sales_value)

    def test_empty_database(self):
        conn = sqlite3.connect(self.path)
        conn.executescript("DROP TABLE books; DROP TABLE manuscripts; DROP TABLE royalties;")
        conn.close()
        snap = load_snapshot(self.path)
        self.assertEqual(snap.books, [])
        self.assertEqual(snap.manuscript_status, {})

    def test_missing_database_uses_sample(self):
        self.assertEqual(load_snapshot(self.path + ".missing").source, "sample")

    def test_formatting(self):
        self.assertEqual(format_compact(18420), "18.4k")
        self.assertEqual(format_money(28400000), "₹2.84 Cr")
        self.assertEqual(format_money(412000), "₹4.12 L")
        self.assertEqual(format_money(None), "—")


if __name__ == "__main__":
    unittest.main()
