
import sqlite3
import shutil
from pathlib import Path
from datetime import datetime

from database.db_connection import DATABASE_PATH


def create_backup(destination_path):
    """
    Creates a backup of the publishing database.
    """

    source = Path(DATABASE_PATH)
    destination = Path(destination_path)

    if not source.exists():
        raise FileNotFoundError(
            "The publishing database was not found."
        )

    if source.resolve() == destination.resolve():
        raise ValueError(
            "Backup destination cannot be the original database."
        )

    # Use SQLite's backup API for a consistent database copy.
    source_connection = sqlite3.connect(source)
    backup_connection = None

    try:
        backup_connection = sqlite3.connect(destination)
        source_connection.backup(backup_connection)

    finally:
        if backup_connection:
            backup_connection.close()

        source_connection.close()

    return True


def restore_backup(backup_path):
    """
    Restores the publishing database from a backup.
    """

    source = Path(backup_path)
    destination = Path(DATABASE_PATH)

    if not source.exists():
        raise FileNotFoundError(
            "The selected backup file does not exist."
        )

    if source.resolve() == destination.resolve():
        raise ValueError(
            "The selected file is already the active database."
        )

    # Verify that the selected file is a valid SQLite database.
    check_connection = sqlite3.connect(
        f"{source.resolve().as_uri()}?mode=ro",
        uri=True
    )

    try:
        result = check_connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()

        if not result or result[0] != "ok":
            raise ValueError(
                "The selected backup is not a valid database."
            )

        # Check that the expected project tables exist.
        tables = {
            row[0]
            for row in check_connection.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
            """).fetchall()
        }

        required_tables = {
            "authors",
            "books",
            "royalties"
        }

        if not required_tables.issubset(tables):
            raise ValueError(
                "The backup does not contain the required "
                "publishing-house tables."
            )

    finally:
        check_connection.close()

    # Create a safety backup before replacing the active database.
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    safety_backup = destination.with_name(
        f"publishing_before_restore_{timestamp}.db"
    )

    if destination.exists():
        create_backup(safety_backup)

    # Restore through SQLite's backup API.
    backup_connection = sqlite3.connect(
        f"{source.resolve().as_uri()}?mode=ro",
        uri=True
    )

    destination_connection = None

    try:
        destination_connection = sqlite3.connect(destination)

        backup_connection.backup(destination_connection)

        destination_connection.execute(
            "PRAGMA integrity_check"
        )

        destination_connection.commit()

    finally:
        if destination_connection:
            destination_connection.close()

        backup_connection.close()

    return True
