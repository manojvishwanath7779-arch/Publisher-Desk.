
import sqlite3
from pathlib import Path

# Get the location of the current database folder
DATABASE_PATH = Path(__file__).parent / "publishing.db"


def get_connection():
    """
    Creates and returns a connection to the SQLite database.
    """

    connection = sqlite3.connect(DATABASE_PATH)

    # Enable foreign key support
    connection.execute("PRAGMA foreign_keys = ON")

    return connection
