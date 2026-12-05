
import hashlib
import hmac
import secrets

from datetime import datetime
from database.db_connection import get_connection


# Password hashing configuration
HASH_ALGORITHM = "sha256"
HASH_ITERATIONS = 310000
SALT_LENGTH = 32


# ==========================================
# CREATE ADMIN TABLE
# ==========================================

def initialize_auth_table():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admin_users (
                admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


# ==========================================
# HASH PASSWORD
# ==========================================

def hash_password(password, salt):

    password_bytes = password.encode("utf-8")
    salt_bytes = bytes.fromhex(salt)

    password_hash = hashlib.pbkdf2_hmac(
        HASH_ALGORITHM,
        password_bytes,
        salt_bytes,
        HASH_ITERATIONS
    )

    return password_hash.hex()


# ==========================================
# CREATE ADMIN ACCOUNT
# ==========================================

def create_admin(username, password):

    username = username.strip()

    if not username:
        raise ValueError("Username cannot be empty.")

    if len(username) < 4:
        raise ValueError(
            "Username must contain at least 4 characters."
        )

    if len(username) > 50:
        raise ValueError(
            "Username cannot exceed 50 characters."
        )

    if len(password) < 8:
        raise ValueError(
            "Password must contain at least 8 characters."
        )

    if len(password) > 128:
        raise ValueError(
            "Password cannot exceed 128 characters."
        )

    if "\x00" in username or "\x00" in password:
        raise ValueError("Invalid username or password.")

    salt = secrets.token_hex(SALT_LENGTH)
    password_hash = hash_password(password, salt)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO admin_users
            (username, password_hash, salt, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            username,
            password_hash,
            salt,
            datetime.now().isoformat(timespec="seconds")
        ))

        connection.commit()

        return True

    except Exception as error:

        connection.rollback()

        if "UNIQUE constraint failed" in str(error):
            raise ValueError(
                "This username already exists. Choose another username."
            )

        raise

    finally:
        connection.close()


# ==========================================
# CHECK WHETHER AN ADMIN EXISTS
# ==========================================

def admin_exists():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM admin_users
        """)

        return cursor.fetchone()[0] > 0

    finally:
        connection.close()


# ==========================================
# AUTHENTICATE ADMIN
# ==========================================

def authenticate_admin(username, password):

    username = username.strip()

    if not username or not password:
        return False

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT password_hash, salt
            FROM admin_users
            WHERE username = ?
        """, (username,))

        admin = cursor.fetchone()

        if admin is None:
            return False

        stored_hash, salt = admin

        entered_hash = hash_password(password, salt)

        return hmac.compare_digest(
            stored_hash,
            entered_hash
        )

    finally:
        connection.close()


# ==========================================
# CHANGE ADMIN PASSWORD
# ==========================================

def change_admin_password(username, current_password, new_password):

    username = username.strip()

    if not username or not current_password or not new_password:
        raise ValueError("All password fields are required.")

    if len(new_password) < 8:
        raise ValueError(
            "New password must contain at least 8 characters."
        )

    if len(new_password) > 128:
        raise ValueError(
            "New password cannot exceed 128 characters."
        )

    if "\x00" in new_password:
        raise ValueError("Invalid password.")

    if current_password == new_password:
        raise ValueError(
            "New password must be different from the current password."
        )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT password_hash, salt
            FROM admin_users
            WHERE username = ?
        """, (username,))

        admin = cursor.fetchone()

        if admin is None:
            raise ValueError("Administrator account not found.")

        stored_hash, old_salt = admin

        entered_hash = hash_password(
            current_password,
            old_salt
        )

        if not hmac.compare_digest(stored_hash, entered_hash):
            raise ValueError("Current password is incorrect.")

        # Generate a new salt and password hash
        new_salt = secrets.token_hex(SALT_LENGTH)

        new_hash = hash_password(
            new_password,
            new_salt
        )

        cursor.execute("""
            UPDATE admin_users
            SET password_hash = ?, salt = ?
            WHERE username = ?
        """, (
            new_hash,
            new_salt,
            username
        ))

        connection.commit()

        return True

    except Exception:

        connection.rollback()
        raise

    finally:
        connection.close()
