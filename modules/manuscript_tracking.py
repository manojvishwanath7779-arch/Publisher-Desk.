
from database.db_connection import get_connection


VALID_STATUSES = [
    "Review",
    "Approved",
    "Printing",
    "Published"
]


def get_all_manuscripts():
    """Retrieve all books with their author details and status."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                b.isbn,
                b.title,
                a.name,
                b.genre,
                b.editorial_status
            FROM books b
            INNER JOIN authors a
                ON b.author_id = a.author_id
            ORDER BY b.title
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def update_editorial_status(isbn, new_status):
    """Update the editorial status of an existing book."""

    if new_status not in VALID_STATUSES:
        raise ValueError("Invalid editorial status.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE books
            SET editorial_status = ?
            WHERE isbn = ?
        """, (new_status, isbn))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def search_manuscripts(search_text):
    """Search manuscripts by ISBN, title, author or status."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        search_value = f"%{search_text}%"

        cursor.execute("""
            SELECT
                b.isbn,
                b.title,
                a.name,
                b.genre,
                b.editorial_status
            FROM books b
            INNER JOIN authors a
                ON b.author_id = a.author_id
            WHERE b.isbn LIKE ?
               OR b.title LIKE ?
               OR a.name LIKE ?
               OR b.editorial_status LIKE ?
            ORDER BY b.title
        """, (
            search_value,
            search_value,
            search_value,
            search_value
        ))

        return cursor.fetchall()

    finally:
        connection.close()


def get_manuscript_by_isbn(isbn):
    """Retrieve one manuscript using its ISBN."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                b.isbn,
                b.title,
                a.name,
                b.genre,
                b.editorial_status
            FROM books b
            INNER JOIN authors a
                ON b.author_id = a.author_id
            WHERE b.isbn = ?
        """, (isbn,))

        return cursor.fetchone()

    finally:
        connection.close()
