
from database.db_connection import get_connection


def create_tables():

    connection = get_connection()
    cursor = connection.cursor()

    # TABLE 1: AUTHORS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS authors (
            author_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT,
            bank_acc TEXT
        )
    """)

    # TABLE 2: BOOKS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            isbn TEXT PRIMARY KEY,
            author_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            genre TEXT NOT NULL,
            mrp REAL NOT NULL CHECK(mrp > 0),
            royalty_rate REAL NOT NULL
                CHECK(royalty_rate >= 0 AND royalty_rate <= 100),
            print_copies INTEGER NOT NULL DEFAULT 0
                CHECK(print_copies >= 0),
            sold_copies INTEGER NOT NULL DEFAULT 0
                CHECK(sold_copies >= 0 AND sold_copies <= print_copies),
            editorial_status TEXT NOT NULL DEFAULT 'Review'
                CHECK(editorial_status IN (
                    'Review',
                    'Approved',
                    'Printing',
                    'Published'
                )),

            FOREIGN KEY (author_id)
                REFERENCES authors(author_id)
                ON DELETE RESTRICT
        )
    """)

    # TABLE 3: ROYALTIES
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS royalties (
            royalty_id INTEGER PRIMARY KEY AUTOINCREMENT,
            isbn TEXT NOT NULL,
            quarter TEXT NOT NULL,
            quarter_copies INTEGER NOT NULL
                CHECK(quarter_copies >= 0),
            amount_due REAL NOT NULL CHECK(amount_due >= 0),
            payment_status TEXT NOT NULL DEFAULT 'Pending'
                CHECK(payment_status IN ('Pending', 'Paid')),

            FOREIGN KEY (isbn)
                REFERENCES books(isbn)
                ON DELETE RESTRICT,

            UNIQUE(isbn, quarter)
        )
    """)

    # Create an index to speed up book searches by author
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_books_author
        ON books(author_id)
    """)

    connection.commit()
    connection.close()

    print("All database tables created successfully!")


if __name__ == "__main__":
    create_tables()
