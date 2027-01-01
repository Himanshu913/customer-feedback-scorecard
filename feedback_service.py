import re
import sqlite3

from database import get_connection
from validators import ALLOWED_CHANNELS, validate_feedback


def generate_customer_id(conn):
    """
    Generate the next available customer ID.

    Example:
    C101, C102, C103 ... C106
    """

    existing_ids = conn.execute("""
        SELECT customer_id
        FROM customers
    """).fetchall()

    highest_number = 100

    for row in existing_ids:
        customer_id = row["customer_id"]

        match = re.fullmatch(r"C(\d+)", customer_id)

        if match:
            number = int(match.group(1))

            highest_number = max(highest_number, number)

    return f"C{highest_number + 1}"


def create_feedback(data):

    conn = get_connection()
    operation = "feedback"

    try:
        # Start an atomic database transaction
        conn.execute("BEGIN IMMEDIATE")

        # Validate feedback and customer details
        cleaned_data, errors = validate_feedback(data, conn)

        if errors:
            conn.rollback()
            return False, errors

        customer_mode = cleaned_data["customer_mode"]
        customer_id = cleaned_data["customer_id"]

        # --------------------------------
        # 1. Handle new customer
        # --------------------------------

        if customer_mode == "new":
            operation = "customer"

            customer_id = generate_customer_id(conn)

            conn.execute(
                """
                INSERT INTO customers
                (
                    customer_id,
                    customer_name,
                    email
                )
                VALUES (?, ?, ?)
                """,
                (
                    customer_id,
                    cleaned_data["new_customer_name"],
                    cleaned_data["new_customer_email"],
                ),
            )

        # --------------------------------
        # 2. Check duplicate feedback
        # --------------------------------

        duplicate = conn.execute(
            """
            SELECT feedback_id
            FROM feedback
            WHERE customer_id = ?
            AND rating = ?
            AND feedback_date = ?
            AND channel = ?
            AND LOWER(comment) = LOWER(?)
            """,
            (
                customer_id,
                cleaned_data["rating"],
                cleaned_data["feedback_date"],
                cleaned_data["channel"],
                cleaned_data["comment"],
            ),
        ).fetchone()

        if duplicate:
            conn.rollback()

            return False, {"duplicate": "This feedback has already been submitted."}

        # --------------------------------
        # 3. Insert feedback
        # --------------------------------

        operation = "feedback"

        conn.execute(
            """
            INSERT INTO feedback
            (
                customer_id,
                rating,
                feedback_date,
                channel,
                comment
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                customer_id,
                cleaned_data["rating"],
                cleaned_data["feedback_date"],
                cleaned_data["channel"],
                cleaned_data["comment"],
            ),
        )

        # --------------------------------
        # 4. Commit both operations
        # --------------------------------

        conn.commit()

        return True, (f"Feedback submitted successfully! Customer ID: {customer_id}")

    except sqlite3.IntegrityError:
        conn.rollback()

        if operation == "customer":
            return False, {
                "new_customer_email": (
                    "Customer could not be registered. "
                    "The email may already exist or customer details "
                    "may violate a database constraint."
                )
            }

        return False, {
            "general": ("Feedback could not be saved because of a database constraint.")
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_all_feedback():

    conn = get_connection()

    try:
        records = conn.execute("""
            SELECT
                feedback.feedback_id,
                feedback.customer_id,
                customers.customer_name,
                feedback.rating,
                feedback.feedback_date,
                feedback.channel,
                feedback.comment,
                feedback.review_status

            FROM feedback

            JOIN customers
            ON feedback.customer_id = customers.customer_id

            ORDER BY feedback.feedback_id DESC
        """).fetchall()

        return records

    finally:
        conn.close()


def get_feedback_by_id(feedback_id):

    conn = get_connection()

    try:
        record = conn.execute(
            """
            SELECT *
            FROM feedback
            WHERE feedback_id = ?
        """,
            (feedback_id,),
        ).fetchone()

        return record

    finally:
        conn.close()


def update_feedback(feedback_id, data):

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        # Validate updated data
        cleaned_data, errors = validate_feedback(data, conn)

        if errors:
            return False, errors

        # Check whether record exists
        existing = conn.execute(
            """
            SELECT feedback_id
            FROM feedback
            WHERE feedback_id = ?
        """,
            (feedback_id,),
        ).fetchone()

        if existing is None:
            return False, {"general": "Feedback record not found."}

        # Check duplicate except current record
        duplicate = conn.execute(
            """
            SELECT feedback_id
            FROM feedback
            WHERE customer_id = ?
            AND rating = ?
            AND feedback_date = ?
            AND channel = ?
            AND LOWER(comment) = LOWER(?)
            AND feedback_id != ?
        """,
            (
                cleaned_data["customer_id"],
                cleaned_data["rating"],
                cleaned_data["feedback_date"],
                cleaned_data["channel"],
                cleaned_data["comment"],
                feedback_id,
            ),
        ).fetchone()

        if duplicate:
            return False, {"duplicate": "Another feedback record already exists."}

        # Update database record
        conn.execute(
            """
            UPDATE feedback
            SET customer_id = ?,
                rating = ?,
                feedback_date = ?,
                channel = ?,
                comment = ?
            WHERE feedback_id = ?
        """,
            (
                cleaned_data["customer_id"],
                cleaned_data["rating"],
                cleaned_data["feedback_date"],
                cleaned_data["channel"],
                cleaned_data["comment"],
                feedback_id,
            ),
        )

        conn.commit()

        return True, "Feedback updated successfully!"

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def delete_feedback(feedback_id):

    conn = get_connection()

    try:
        cursor = conn.execute(
            """
            DELETE FROM feedback
            WHERE feedback_id = ?
        """,
            (feedback_id,),
        )

        conn.commit()

        if cursor.rowcount == 0:
            return False, "Feedback record not found."

        return True, "Feedback deleted successfully!"

    finally:
        conn.close()


from datetime import datetime


def validate_filter_date(value):
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d")

        if parsed.strftime("%Y-%m-%d") != value:
            raise ValueError

    except ValueError:
        raise ValueError("Enter a valid date in YYYY-MM-DD format.")


def get_filtered_feedback(search="", rating="", channel="", start_date="", end_date=""):

    conn = get_connection()

    try:
        query = """
            SELECT
                feedback.feedback_id,
                feedback.customer_id,
                customers.customer_name,
                feedback.rating,
                feedback.feedback_date,
                feedback.channel,
                feedback.comment,
                feedback.review_status
            FROM feedback
            JOIN customers
                ON feedback.customer_id = customers.customer_id
            WHERE 1 = 1
        """

        parameters = []

        # 1. Search by customer ID, name or comment
        if search:
            search_text = search.strip()

            # Handle dropdown value: C106 — Test Customer
            if " — " in search_text:
                search_text = search_text.split(" — ", 1)[0].strip()

            query += """
                AND (
                    feedback.customer_id LIKE ?
                    OR customers.customer_name LIKE ?
                    OR feedback.comment LIKE ?
                )
            """

            search_value = f"%{search_text}%"

            parameters.extend([search_value, search_value, search_value])

        # 2. Filter by rating
        if rating:
            if rating not in ["1", "2", "3", "4", "5"]:
                raise ValueError("Invalid rating selected.")

            query += " AND feedback.rating = ?"
            parameters.append(int(rating))

        # 3. Filter by channel
        if channel:
            if channel not in ALLOWED_CHANNELS:
                raise ValueError("Invalid channel selected.")

            query += " AND feedback.channel = ?"
            parameters.append(channel)

        # 4. Filter by start date
        if start_date:
            validate_filter_date(start_date)
            query += " AND feedback.feedback_date >= ?"
            parameters.append(start_date)

        # 5. Filter by end date
        if end_date:
            validate_filter_date(end_date)
            query += " AND feedback.feedback_date <= ?"
            parameters.append(end_date)

        # Start date should not be after end date
        if start_date and end_date and start_date > end_date:
            raise ValueError("Start date cannot be after end date.")

        query += " ORDER BY feedback.feedback_id DESC"

        records = conn.execute(query, parameters).fetchall()

        return records

    finally:
        conn.close()


def update_feedback_status(feedback_id, new_status):

    allowed_statuses = ["Pending", "In Progress", "Resolved"]

    if new_status not in allowed_statuses:
        return False, "Invalid review status."

    conn = get_connection()

    try:
        cursor = conn.execute(
            """
            UPDATE feedback
            SET review_status = ?
            WHERE feedback_id = ?
        """,
            (new_status, feedback_id),
        )

        conn.commit()

        if cursor.rowcount == 0:
            return False, "Feedback record not found."

        return True, "Review status updated successfully."

    finally:
        conn.close()


def get_follow_up_feedback(status=""):

    conn = get_connection()

    try:
        query = """
            SELECT
                feedback.feedback_id,
                feedback.customer_id,
                customers.customer_name,
                feedback.rating,
                feedback.feedback_date,
                feedback.channel,
                feedback.comment,
                feedback.review_status
            FROM feedback
            JOIN customers
                ON feedback.customer_id = customers.customer_id
            WHERE feedback.rating <= 2
        """

        parameters = []

        if status:
            allowed_statuses = ["Pending", "In Progress", "Resolved"]

            if status not in allowed_statuses:
                raise ValueError("Invalid status selected.")

            query += " AND feedback.review_status = ?"
            parameters.append(status)

        query += " ORDER BY feedback.feedback_date DESC"

        return conn.execute(query, parameters).fetchall()

    finally:
        conn.close()
