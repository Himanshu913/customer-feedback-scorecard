import os
import sqlite3
from pathlib import Path

# Project database location
BASE_DIR = Path(__file__).resolve().parent
DB_FOLDER = BASE_DIR / "database"

# Tests can provide a separate database path through environment variable
DB_PATH = Path(os.environ.get("CUSTOMER_FEEDBACK_DB", str(DB_FOLDER / "feedback.db")))


def get_connection():

    # Create database parent folder if it does not exist
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Connect to SQLite database
    conn = sqlite3.connect(DB_PATH)

    # Return dictionary-like rows
    conn.row_factory = sqlite3.Row

    # Enable foreign key checking
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def initialize_database():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        # Customers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id TEXT PRIMARY KEY,
                customer_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            )
        """)

        # Feedback table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id TEXT NOT NULL,
                rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
                feedback_date TEXT NOT NULL,
                channel TEXT NOT NULL,
                comment TEXT NOT NULL,
                review_status TEXT DEFAULT 'Pending',

                FOREIGN KEY(customer_id)
                REFERENCES customers(customer_id)
            )
        """)

        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_unique_feedback_submission
            ON feedback (
                customer_id,
                rating,
                feedback_date,
                channel,
                LOWER(comment)
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_feedback_date
            ON feedback(feedback_date)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_feedback_channel
            ON feedback(channel)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_feedback_customer
            ON feedback(customer_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_feedback_rating_status
            ON feedback(rating, review_status)
        """)

        # CSV import log table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS import_logs (
                import_id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                total_rows INTEGER NOT NULL,
                valid_rows INTEGER NOT NULL,
                invalid_rows INTEGER NOT NULL,
                duplicate_rows INTEGER NOT NULL,
                imported_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()

    finally:
        conn.close()

    print("Database initialized successfully!")


def insert_sample_customers():

    conn = get_connection()

    customers = [
        ("C101", "Rahul Sharma", "rahul@example.com"),
        ("C102", "Aman Verma", "aman@example.com"),
        ("C103", "Priya Singh", "priya@example.com"),
        ("C104", "Neha Gupta", "neha@example.com"),
        ("C105", "Arjun Kumar", "arjun@example.com"),
    ]

    try:
        cursor = conn.cursor()

        cursor.executemany(
            """
            INSERT OR IGNORE INTO customers
            (customer_id, customer_name, email)
            VALUES (?, ?, ?)
        """,
            customers,
        )

        conn.commit()

    finally:
        conn.close()

    print("Sample customers inserted!")


if __name__ == "__main__":
    initialize_database()
    insert_sample_customers()
