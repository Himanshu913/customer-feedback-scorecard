import io
import os
import tempfile
import unittest

# Create a separate temporary database for automated testing
TEST_DATABASE_FOLDER = tempfile.TemporaryDirectory()

TEST_DATABASE_PATH = os.path.join(TEST_DATABASE_FOLDER.name, "test_feedback.db")

# Set database path BEFORE importing the application
os.environ["CUSTOMER_FEEDBACK_DB"] = TEST_DATABASE_PATH

from app import app
from database import get_connection, initialize_database, insert_sample_customers
from reports import (
    get_channel_summary,
    get_dashboard_stats,
    get_low_rating_feedback,
    get_monthly_summary,
)


class TestFeedbackApp(unittest.TestCase):
    def test_invalid_customer_mode_is_rejected(self):
        conn = get_connection()
        try:
            from validators import validate_feedback

            data = {
                "customer_mode": "unexpected",
                "customer_id": "C101",
                "rating": "5",
                "feedback_date": "2026-12-30",
                "channel": "Website",
                "comment": "Customer mode validation test",
            }
            cleaned_data, errors = validate_feedback(data, conn)
            self.assertEqual(cleaned_data["customer_mode"], "unexpected")
            self.assertIn("customer_mode", errors)
        finally:
            conn.close()

    def setUp(self):

        app.config["TESTING"] = True
        self.client = app.test_client()
        app.config["WTF_CSRF_ENABLED"] = False

        initialize_database()

        # Reset test database before every test
        conn = get_connection()

        try:
            conn.execute("DELETE FROM feedback")
            conn.execute("DELETE FROM import_logs")
            conn.execute("DELETE FROM customers")
            conn.commit()

        finally:
            conn.close()

        # Insert fresh sample customers
        insert_sample_customers()

    def get_customer_count(self):

        conn = get_connection()

        try:
            result = conn.execute("SELECT COUNT(*) AS total FROM customers").fetchone()

            return result["total"]

        finally:
            conn.close()

    def get_feedback_count(self):

        conn = get_connection()

        try:
            result = conn.execute("SELECT COUNT(*) AS total FROM feedback").fetchone()

            return result["total"]

        finally:
            conn.close()

    def get_customer(self, customer_id):

        conn = get_connection()

        try:
            return conn.execute(
                """
                SELECT customer_id, customer_name, email
                FROM customers
                WHERE customer_id = ?
                """,
                (customer_id,),
            ).fetchone()

        finally:
            conn.close()

    def get_feedback(self, feedback_id):

        conn = get_connection()

        try:
            return conn.execute(
                """
                SELECT *
                FROM feedback
                WHERE feedback_id = ?
                """,
                (feedback_id,),
            ).fetchone()

        finally:
            conn.close()

    def valid_feedback_data(self):

        return {
            "customer_mode": "existing",
            "customer_id": "C101",
            "rating": "5",
            "feedback_date": "2026-12-29",
            "channel": "Website",
            "comment": "Automated testing feedback.",
        }

    # Test 1: Dashboard
    def test_dashboard(self):

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)

    # Test 2: Submit Feedback Page
    def test_submit_page(self):

        response = self.client.get("/submit")

        self.assertEqual(response.status_code, 200)

    # Test 3: Feedback Register
    def test_feedback_register(self):

        response = self.client.get("/feedback")

        self.assertEqual(response.status_code, 200)

    # Test 4: CSV Import Page
    def test_import_page(self):

        response = self.client.get("/import")

        self.assertEqual(response.status_code, 200)

    # Test 5: Follow-up Page
    def test_follow_up_page(self):

        response = self.client.get("/follow-up")

        self.assertEqual(response.status_code, 200)

    # Test 6: Invalid Existing Customer
    def test_invalid_customer(self):

        data = self.valid_feedback_data()
        data["customer_id"] = "C999"

        response = self.client.post("/submit", data=data)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.get_feedback_count(), 0)

        self.assertIn(b"customer", response.data.lower())

    # Test 7: New Customer Registration
    def test_new_customer_registration(self):

        response = self.client.post(
            "/submit",
            data={
                "customer_mode": "new",
                "new_customer_name": "Test Customer",
                "new_customer_email": "newcustomer@example.com",
                "rating": "4",
                "feedback_date": "2026-12-29",
                "channel": "WhatsApp",
                "comment": "Testing new customer registration.",
            },
        )

        self.assertEqual(response.status_code, 302)

        customer = self.get_customer("C106")

        self.assertIsNotNone(customer)
        self.assertEqual(customer["customer_name"], "Test Customer")
        self.assertEqual(customer["email"], "newcustomer@example.com")

    # Test 8: Automatic Customer ID Generation
    def test_automatic_customer_id_generation(self):

        self.client.post(
            "/submit",
            data={
                "customer_mode": "new",
                "new_customer_name": "Another Customer",
                "new_customer_email": "another@example.com",
                "rating": "5",
                "feedback_date": "2026-12-29",
                "channel": "Email",
                "comment": "Testing automatic customer ID.",
            },
        )

        customer = self.get_customer("C106")

        self.assertIsNotNone(customer)

    # Test 9: Correct Customer-Feedback Mapping
    def test_new_customer_feedback_mapping(self):

        self.client.post(
            "/submit",
            data={
                "customer_mode": "new",
                "new_customer_name": "Mapping Test",
                "new_customer_email": "mapping@example.com",
                "rating": "4",
                "feedback_date": "2026-12-29",
                "channel": "WhatsApp",
                "comment": "Testing customer feedback mapping.",
            },
        )

        conn = get_connection()

        try:
            record = conn.execute(
                """
                SELECT
                    feedback.customer_id,
                    customers.customer_name
                FROM feedback
                JOIN customers
                    ON feedback.customer_id = customers.customer_id
                WHERE feedback.customer_id = ?
                """,
                ("C106",),
            ).fetchone()

            self.assertIsNotNone(record)
            self.assertEqual(record["customer_id"], "C106")
            self.assertEqual(record["customer_name"], "Mapping Test")

        finally:
            conn.close()

    # Test 10: Duplicate Email Rejection
    def test_duplicate_email_rejection(self):

        customer_data = {
            "customer_mode": "new",
            "new_customer_name": "Duplicate Test",
            "new_customer_email": "duplicate@example.com",
            "rating": "4",
            "feedback_date": "2026-12-29",
            "channel": "Website",
            "comment": "First feedback submission.",
        }

        first_response = self.client.post("/submit", data=customer_data)

        self.assertEqual(first_response.status_code, 302)

        second_response = self.client.post(
            "/submit", data={**customer_data, "comment": "Second feedback submission."}
        )

        self.assertEqual(second_response.status_code, 200)

        self.assertEqual(self.get_customer_count(), 6)
        self.assertEqual(self.get_feedback_count(), 1)

        self.assertIn(b"already registered", second_response.data.lower())

    # Test 11: Empty Customer Name Validation
    def test_empty_customer_name(self):

        response = self.client.post(
            "/submit",
            data={
                "customer_mode": "new",
                "new_customer_name": "",
                "new_customer_email": "emptyname@example.com",
                "rating": "4",
                "feedback_date": "2026-12-29",
                "channel": "Website",
                "comment": "Testing empty customer name.",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.get_customer_count(), 5)

        self.assertIn(b"Customer name is required.", response.data)

    # Test 12: Invalid Email Validation
    def test_invalid_customer_email(self):

        response = self.client.post(
            "/submit",
            data={
                "customer_mode": "new",
                "new_customer_name": "Invalid Email Test",
                "new_customer_email": "invalid-email",
                "rating": "4",
                "feedback_date": "2026-12-29",
                "channel": "Website",
                "comment": "Testing invalid email.",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.get_customer_count(), 5)

        self.assertIn(b"valid email address", response.data.lower())

    # Test 13: Existing Customer Feedback Submission
    def test_existing_customer_feedback_submission(self):

        response = self.client.post("/submit", data=self.valid_feedback_data())

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.get_feedback_count(), 1)

        conn = get_connection()

        try:
            record = conn.execute(
                """
                SELECT customer_id
                FROM feedback
                LIMIT 1
                """
            ).fetchone()

            self.assertEqual(record["customer_id"], "C101")

        finally:
            conn.close()

    # Test 14: Edit Feedback Preserves Customer Mapping
    def test_edit_feedback_preserves_customer_mapping(self):

        self.client.post("/submit", data=self.valid_feedback_data())

        conn = get_connection()

        try:
            record = conn.execute(
                """
                SELECT feedback_id
                FROM feedback
                LIMIT 1
                """
            ).fetchone()

            feedback_id = record["feedback_id"]

        finally:
            conn.close()

        response = self.client.post(
            f"/edit/{feedback_id}",
            data={
                "customer_mode": "existing",
                "customer_id": "C101",
                "rating": "3",
                "feedback_date": "2026-12-29",
                "channel": "Email",
                "comment": "Updated automated test feedback.",
            },
        )

        self.assertEqual(response.status_code, 302)

        updated_record = self.get_feedback(feedback_id)

        self.assertEqual(updated_record["customer_id"], "C101")
        self.assertEqual(updated_record["rating"], 3)

    # Test 15: Customer Count Does Not Increase for Existing Customer
    def test_existing_customer_does_not_create_new_customer(self):

        initial_count = self.get_customer_count()

        self.client.post("/submit", data=self.valid_feedback_data())

        self.assertEqual(self.get_customer_count(), initial_count)

    def test_invalid_rating(self):

        data = self.valid_feedback_data()
        data["rating"] = "6"

        response = self.client.post("/submit", data=data)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.get_feedback_count(), 0)
        self.assertIn(b"between 1 and 5", response.data)

    def test_invalid_date(self):

        data = self.valid_feedback_data()
        data["feedback_date"] = "2026-02-30"

        response = self.client.post("/submit", data=data)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.get_feedback_count(), 0)
        self.assertIn(b"valid feedback date", response.data.lower())

    def test_empty_comment(self):

        data = self.valid_feedback_data()
        data["comment"] = ""

        response = self.client.post("/submit", data=data)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.get_feedback_count(), 0)
        self.assertIn(b"comment is required", response.data.lower())

    def test_duplicate_feedback(self):

        data = self.valid_feedback_data()

        first = self.client.post("/submit", data=data)
        second = self.client.post("/submit", data=data)

        self.assertEqual(first.status_code, 302)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(self.get_feedback_count(), 1)
        self.assertIn(b"already been submitted", second.data)

    def test_delete_feedback(self):

        self.client.post("/submit", data=self.valid_feedback_data())

        conn = get_connection()

        try:
            record = conn.execute("SELECT feedback_id FROM feedback LIMIT 1").fetchone()

            feedback_id = record["feedback_id"]

        finally:
            conn.close()

        response = self.client.post(f"/delete/{feedback_id}")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.get_feedback_count(), 0)

    def test_valid_csv_import(self):

        csv_data = (
            "customer_id,rating,feedback_date,channel,comment\n"
            "C101,5,2026-12-29,Website,CSV test feedback\n"
        )

        response = self.client.post(
            "/import",
            data={
                "csv_file": (
                    io.BytesIO(csv_data.encode("utf-8")),
                    "test.csv",
                )
            },
            content_type="multipart/form-data",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.get_feedback_count(), 1)

    def test_invalid_csv_import(self):

        csv_data = (
            "customer_id,rating,feedback_date,channel,comment\n"
            "C101,9,2026-12-29,Website,Invalid rating test\n"
        )

        response = self.client.post(
            "/import",
            data={
                "csv_file": (
                    io.BytesIO(csv_data.encode("utf-8")),
                    "invalid.csv",
                )
            },
            content_type="multipart/form-data",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.get_feedback_count(), 0)
        self.assertIn(b"Invalid Rows", response.data)

    def insert_scorecard_data(self):

        conn = get_connection()

        try:
            conn.executemany(
                """
                INSERT INTO feedback
                (customer_id, rating, feedback_date, channel, comment)
                VALUES (?, ?, ?, ?, ?)
                """,
                [
                    ("C101", 5, "2026-01-10", "Website", "Excellent"),
                    ("C102", 3, "2026-01-15", "Website", "Average"),
                    ("C103", 2, "2026-02-10", "Email", "Not satisfied"),
                    ("C104", 1, "2026-02-15", "Email", "Poor service"),
                ],
            )

            conn.commit()

        finally:
            conn.close()

    def test_dashboard_exact_average(self):

        self.insert_scorecard_data()

        result = get_dashboard_stats()

        self.assertEqual(result["total_feedback"], 4)
        self.assertEqual(result["average_rating"], 2.75)

    def test_channel_scorecard_calculation(self):

        self.insert_scorecard_data()

        result = {row["channel"]: row for row in get_channel_summary()}

        self.assertEqual(result["Website"]["total_feedback"], 2)
        self.assertEqual(result["Website"]["average_rating"], 4.0)

        self.assertEqual(result["Email"]["total_feedback"], 2)
        self.assertEqual(result["Email"]["average_rating"], 1.5)

    def test_monthly_scorecard_calculation(self):

        self.insert_scorecard_data()

        result = {row["month"]: row for row in get_monthly_summary()}

        self.assertEqual(result["2026-01"]["total_feedback"], 2)
        self.assertEqual(result["2026-01"]["average_rating"], 4.0)

        self.assertEqual(result["2026-02"]["total_feedback"], 2)
        self.assertEqual(result["2026-02"]["average_rating"], 1.5)

    def test_low_rating_identification(self):

        self.insert_scorecard_data()

        result = get_low_rating_feedback()

        self.assertEqual(len(result), 2)
        self.assertEqual(
            {row["rating"] for row in result},
            {1, 2},
        )

    def test_feedback_csv_export(self):

        self.client.post(
            "/submit",
            data=self.valid_feedback_data(),
        )

        response = self.client.get("/export-feedback")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"C101", response.data)
        self.assertIn(b"Automated testing feedback", response.data)

    def test_csrf_rejects_request_without_token(self):
        app.config["WTF_CSRF_ENABLED"] = True

        try:
            response = self.client.post(
                "/submit",
                data=self.valid_feedback_data(),
            )

            self.assertEqual(response.status_code, 400)

        finally:
            app.config["WTF_CSRF_ENABLED"] = False

    def test_csv_formula_is_sanitized(self):
        from csv_service import safe_csv_value

        self.assertEqual(
            safe_csv_value("=1+1"),
            "'=1+1",
        )

        self.assertEqual(
            safe_csv_value("Normal feedback"),
            "Normal feedback",
        )

    def test_database_prevents_duplicate_feedback(self):
        import sqlite3

        self.client.post(
            "/submit",
            data=self.valid_feedback_data(),
        )

        conn = get_connection()

        try:
            with self.assertRaises(sqlite3.IntegrityError):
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
                        "C101",
                        5,
                        "2026-12-29",
                        "Website",
                        "Automated testing feedback.",
                    ),
                )

        finally:
            conn.rollback()
            conn.close()

    def test_invalid_filter_date(self):
        response = self.client.get(
            "/feedback?start_date=2026-99-99",
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            b"valid date",
            response.data.lower(),
        )

    def test_empty_csv_is_rejected(self):
        response = self.client.post(
            "/import",
            data={
                "csv_file": (
                    io.BytesIO(b""),
                    "empty.csv",
                )
            },
            content_type="multipart/form-data",
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"empty", response.data.lower())

    def test_duplicate_csv_columns_are_rejected(self):
        csv_data = (
            "customer_id,rating,rating,feedback_date,channel,comment\n"
            "C101,5,4,2026-12-29,Website,Test\n"
        )

        response = self.client.post(
            "/import",
            data={
                "csv_file": (
                    io.BytesIO(csv_data.encode("utf-8")),
                    "duplicate_columns.csv",
                )
            },
            content_type="multipart/form-data",
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b"duplicate csv column",
            response.data.lower(),
        )


if __name__ == "__main__":
    unittest.main()
