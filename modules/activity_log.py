
import logging
from datetime import datetime
from database.db_connection import get_connection


ACTIVITY_TYPES = (
    "LOGIN",
    "LOGOUT",
    "PASSWORD_CHANGE",
    "AUTHOR_ADDED",
    "AUTHOR_UPDATED",
    "AUTHOR_DELETED",
    "BOOK_ADDED",
    "BOOK_UPDATED",
    "BOOK_DELETED",
    "MANUSCRIPT_STATUS_UPDATED",
    "ROYALTY_ADDED",
    "ROYALTY_PAYMENT_UPDATED",
    "BACKUP_CREATED",
    "BACKUP_RESTORED",
)

logger = logging.getLogger(__name__)


# ==========================================
# INITIALIZE ACTIVITY LOG TABLE
# ==========================================

def initialize_activity_log_table():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admin_activity_logs (

                log_id INTEGER PRIMARY KEY AUTOINCREMENT,

                username TEXT NOT NULL,

                action TEXT NOT NULL,

                details TEXT,

                activity_time TEXT NOT NULL

            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_activity_username
            ON admin_activity_logs(username)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_activity_time
            ON admin_activity_logs(activity_time)
        """)

        connection.commit()

    finally:
        connection.close()


# ==========================================
# RECORD ADMIN ACTIVITY
# ==========================================

def record_activity(username, action, details=""):

    if not username or not action:
        raise ValueError(
            "Username and activity action are required."
        )

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO admin_activity_logs
            (
                username,
                action,
                details,
                activity_time
            )
            VALUES (?, ?, ?, ?)
        """, (
            username,
            action,
            details,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        connection.commit()

        return True

    except Exception:

        connection.rollback()
        raise

    finally:
        connection.close()


def record_activity_safely(username, action, details=""):
    """Record an activity without interrupting the operation being audited."""

    if not username:
        return False

    try:
        return record_activity(username, action, details)
    except Exception:
        logger.exception("Unable to record administrator activity (%s).", action)
        return False


# ==========================================
# FETCH ALL ACTIVITY RECORDS
# ==========================================

def get_all_activities():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                log_id,
                username,
                action,
                details,
                activity_time

            FROM admin_activity_logs

            ORDER BY log_id DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()
