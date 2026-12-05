
import re
from database.db_connection import get_connection


def get_published_books():
    """Get books eligible for royalty calculations."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                isbn,
                title,
                mrp,
                royalty_rate,
                sold_copies,
                print_copies
            FROM books
            WHERE editorial_status = 'Published'
            ORDER BY title
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def add_royalty(isbn, quarter, quarter_copies):
    """Calculate and save quarterly royalty."""

    if not isinstance(quarter, str) or not re.fullmatch(
        r"[0-9]{4}-Q[1-4]",
        quarter
    ):
        raise ValueError("Quarter must use the format YYYY-Q1 through YYYY-Q4.")

    if (
        isinstance(quarter_copies, bool)
        or not isinstance(quarter_copies, int)
        or quarter_copies <= 0
    ):
        raise ValueError(
            "Quarterly copies sold must be a positive whole number."
        )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Begin transaction to protect sales and royalty records
        cursor.execute("BEGIN IMMEDIATE")

        cursor.execute("""
            SELECT mrp, royalty_rate, sold_copies,
                   print_copies, editorial_status
            FROM books
            WHERE isbn = ?
        """, (isbn,))

        book = cursor.fetchone()

        if book is None:
            raise ValueError("Book not found.")

        mrp, royalty_rate, sold_copies, print_copies, status = book

        if status != "Published":
            raise ValueError(
                "Only published books are eligible for royalties."
            )

        if sold_copies + quarter_copies > print_copies:
            raise ValueError(
                "Quarterly sales exceed the remaining printed copies."
            )

        # Calculate royalty
        amount_due = round(
            mrp * (royalty_rate / 100) * quarter_copies,
            2
        )

        # Insert royalty record
        cursor.execute("""
            INSERT INTO royalties (
                isbn,
                quarter,
                quarter_copies,
                amount_due,
                payment_status
            )
            VALUES (?, ?, ?, ?, 'Pending')
        """, (
            isbn,
            quarter,
            quarter_copies,
            amount_due
        ))

        # Update cumulative book sales
        cursor.execute("""
            UPDATE books
            SET sold_copies = sold_copies + ?
            WHERE isbn = ?
        """, (quarter_copies, isbn))

        connection.commit()

        return amount_due

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_all_royalties():
    """Retrieve all royalty records."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                r.royalty_id,
                r.isbn,
                b.title,
                a.name,
                r.quarter,
                r.quarter_copies,
                r.amount_due,
                r.payment_status
            FROM royalties r
            INNER JOIN books b
                ON r.isbn = b.isbn
            INNER JOIN authors a
                ON b.author_id = a.author_id
            ORDER BY r.royalty_id DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def update_payment_status(royalty_id, new_status):
    """Update royalty payment status."""

    if new_status not in ("Pending", "Paid"):
        raise ValueError("Invalid payment status.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE royalties
            SET payment_status = ?
            WHERE royalty_id = ?
        """, (new_status, royalty_id))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def search_royalties(search_text):
    """Search royalty records."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        value = f"%{search_text}%"

        cursor.execute("""
            SELECT
                r.royalty_id,
                r.isbn,
                b.title,
                a.name,
                r.quarter,
                r.quarter_copies,
                r.amount_due,
                r.payment_status
            FROM royalties r
            INNER JOIN books b
                ON r.isbn = b.isbn
            INNER JOIN authors a
                ON b.author_id = a.author_id
            WHERE r.isbn LIKE ?
               OR b.title LIKE ?
               OR a.name LIKE ?
               OR r.quarter LIKE ?
               OR r.payment_status LIKE ?
            ORDER BY r.royalty_id DESC
        """, (value, value, value, value, value))

        return cursor.fetchall()

    finally:
        connection.close()


def get_royalty_summary():
    """Calculate overall royalty statistics."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COALESCE(SUM(amount_due), 0),
                COALESCE(SUM(
                    CASE WHEN payment_status = 'Paid'
                    THEN amount_due ELSE 0 END
                ), 0),
                COALESCE(SUM(
                    CASE WHEN payment_status = 'Pending'
                    THEN amount_due ELSE 0 END
                ), 0),
                COUNT(*)
            FROM royalties
        """)

        return cursor.fetchone()

    finally:
        connection.close()
