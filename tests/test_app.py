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


class TestFeedbackApp(unittest.TestCase):
    def setUp(self):

        app.config["TESTING"] = True
        self.client = app.test_client()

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


if __name__ == "__main__":
    unittest.main()
