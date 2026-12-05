
import csv
from database.db_connection import get_connection


def get_book_report():
    """Retrieve complete book inventory report."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                b.isbn,
                b.title,
                a.name,
                b.genre,
                b.mrp,
                b.royalty_rate,
                b.print_copies,
                b.sold_copies,
                b.editorial_status
            FROM books b
            INNER JOIN authors a
                ON b.author_id = a.author_id
            ORDER BY b.title
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def get_author_report():
    """Retrieve author details and book counts."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                a.author_id,
                a.name,
                a.email,
                a.phone,
                COUNT(b.isbn) AS total_books
            FROM authors a
            LEFT JOIN books b
                ON a.author_id = b.author_id
            GROUP BY
                a.author_id,
                a.name,
                a.email,
                a.phone
            ORDER BY a.name
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def get_royalty_report():
    """Retrieve detailed royalty payment report."""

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


def get_financial_report():
    """Calculate overall royalty financial summary."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COALESCE(SUM(amount_due), 0),
                COALESCE(SUM(
                    CASE
                        WHEN payment_status = 'Paid'
                        THEN amount_due ELSE 0
                    END
                ), 0),
                COALESCE(SUM(
                    CASE
                        WHEN payment_status = 'Pending'
                        THEN amount_due ELSE 0
                    END
                ), 0)
            FROM royalties
        """)

        return cursor.fetchone()

    finally:
        connection.close()


def export_to_csv(file_path, headers, records):
    """Export report data to a CSV file."""

    with open(
        file_path,
        mode="w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file)

        writer.writerow(headers)
        writer.writerows(records)

    return True
