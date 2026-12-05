
import sqlite3
from database.db_connection import get_connection


def add_book(isbn, author_id, title, genre, mrp,
             royalty_rate, print_copies, sold_copies,
             editorial_status):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO books (
                isbn, author_id, title, genre, mrp,
                royalty_rate, print_copies, sold_copies,
                editorial_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            isbn, author_id, title, genre, mrp,
            royalty_rate, print_copies, sold_copies,
            editorial_status
        ))

        connection.commit()
        return True

    finally:
        connection.close()


def get_all_books():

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
            JOIN authors a
                ON b.author_id = a.author_id
            ORDER BY b.title
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def get_all_authors():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT author_id, name
            FROM authors
            ORDER BY name
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def update_book(isbn, author_id, title, genre, mrp,
                royalty_rate, print_copies, sold_copies,
                editorial_status):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE books
            SET
                author_id = ?,
                title = ?,
                genre = ?,
                mrp = ?,
                royalty_rate = ?,
                print_copies = ?,
                sold_copies = ?,
                editorial_status = ?
            WHERE isbn = ?
        """, (
            author_id, title, genre, mrp,
            royalty_rate, print_copies, sold_copies,
            editorial_status, isbn
        ))

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()


def delete_book(isbn):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM books
            WHERE isbn = ?
        """, (isbn,))

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()


def search_book(search_text):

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
                b.mrp,
                b.royalty_rate,
                b.print_copies,
                b.sold_copies,
                b.editorial_status
            FROM books b
            JOIN authors a
                ON b.author_id = a.author_id
            WHERE b.isbn LIKE ?
               OR b.title LIKE ?
               OR a.name LIKE ?
               OR b.genre LIKE ?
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
