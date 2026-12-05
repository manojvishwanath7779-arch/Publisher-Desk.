
import sqlite3
from database.db_connection import get_connection


def add_author(name, email, phone, bank_acc):
    """Register a new author."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO authors (name, email, phone, bank_acc)
            VALUES (?, ?, ?, ?)
        """, (name, email, phone, bank_acc))

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_all_authors():
    """Retrieve all registered authors."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT author_id, name, email, phone, bank_acc
            FROM authors
            ORDER BY author_id DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def update_author(author_id, name, email, phone, bank_acc):
    """Update an existing author's details."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE authors
            SET name = ?, email = ?, phone = ?, bank_acc = ?
            WHERE author_id = ?
        """, (name, email, phone, bank_acc, author_id))

        connection.commit()
        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete_author(author_id):
    """Delete an author if no books are linked to them."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM authors
            WHERE author_id = ?
        """, (author_id,))

        deleted = cursor.rowcount > 0

        connection.commit()
        return deleted

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def search_author(search_text):
    """Search authors by name, email or phone."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        search_value = f"%{search_text}%"

        cursor.execute("""
            SELECT author_id, name, email, phone, bank_acc
            FROM authors
            WHERE name LIKE ?
               OR email LIKE ?
               OR phone LIKE ?
            ORDER BY author_id DESC
        """, (search_value, search_value, search_value))

        return cursor.fetchall()

    finally:
        connection.close()
