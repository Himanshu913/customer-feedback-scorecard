
import unittest

from app import app


class TestFeedbackApp(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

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

    # Test 6: Invalid Customer ID
    def test_invalid_customer(self):
        response = self.client.post(
            "/submit",
            data={
                "customer_id": "C999",
                "rating": "5",
                "feedback_date": "2026-11-28",
                "channel": "Website",
                "comment": "Test feedback"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b"Customer ID does not exist.",
            response.data
        )


if __name__ == "__main__":
    unittest.main()
