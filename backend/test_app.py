import unittest
import tempfile

from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app
from security import hash_password, verify_password


class CyberShieldTests(unittest.TestCase):
    """Automated security and functionality tests."""

    @classmethod
    def setUpClass(cls):

        # Create a temporary database for testing.
        cls.temp_directory = tempfile.TemporaryDirectory()

        test_database = (
            Path(cls.temp_directory.name) / "test.db"
        )

        # Protect the real application database from test changes.
        cls.database_patch = patch(
            "database.DATABASE",
            test_database
        )

        cls.database_patch.start()

        # Start the application in a testing environment.
        cls.client = TestClient(app)
        cls.client.__enter__()

        # Create two separate test accounts.
        cls.user1 = cls.create_account("test-user-one")
        cls.user2 = cls.create_account("test-user-two")


    @classmethod
    def tearDownClass(cls):

        # Clean up the testing environment.
        cls.client.__exit__(None, None, None)
        cls.database_patch.stop()
        cls.temp_directory.cleanup()


    @classmethod
    def create_account(cls, username):

        credentials = {
            "username": username,
            "password": "TestPassword123!"
        }

        response = cls.client.post(
            "/api/register",
            json=credentials
        )

        assert response.status_code == 201

        response = cls.client.post(
            "/api/login",
            json=credentials
        )

        assert response.status_code == 200

        token = response.json()["token"]

        return {
            "Authorization": f"Bearer {token}"
        }


    # TC01: Verify that the backend is working.
    def test_backend_health(self):

        response = self.client.get("/api/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "online")


    # TC02: Verify correct password hashing.
    def test_password_hashing(self):

        password = "ExamplePassword123!"

        stored_hash = hash_password(password)

        self.assertNotEqual(password, stored_hash)

        self.assertTrue(
            verify_password(password, stored_hash)
        )


    # TC03: Verify incorrect password rejection.
    def test_wrong_password(self):

        response = self.client.post(
            "/api/login",
            json={
                "username": "test-user-one",
                "password": "incorrect"
            }
        )

        self.assertEqual(response.status_code, 401)


    # TC04: Verify unauthenticated access is blocked.
    def test_unauthorised_access(self):

        response = self.client.get("/api/dashboard")

        self.assertEqual(response.status_code, 401)


    # TC05: Verify duplicate username prevention.
    def test_duplicate_username(self):

        response = self.client.post(
            "/api/register",
            json={
                "username": "test-user-one",
                "password": "AnotherPassword123!"
            }
        )

        self.assertEqual(response.status_code, 409)


    # TC06: Verify minimum password requirements.
    def test_short_password(self):

        response = self.client.post(
            "/api/register",
            json={
                "username": "weak-test-user",
                "password": "123"
            }
        )

        self.assertEqual(response.status_code, 422)


    # TC07: Verify authenticated dashboard access.
    def test_dashboard_access(self):

        response = self.client.get(
            "/api/dashboard",
            headers=self.user1
        )

        self.assertEqual(response.status_code, 200)

        self.assertGreater(
            response.json()["stats"]["total_events"],
            0
        )


    # TC08: Verify synthetic threat detection.
    def test_threat_detection(self):

        response = self.client.post(
            "/api/simulate",
            headers=self.user1,
            json={"scenario": "brute_force"}
        )

        self.assertEqual(response.status_code, 200)

        dashboard = self.client.get(
            "/api/dashboard",
            headers=self.user1
        ).json()

        critical_incident = any(
            incident["severity"] == "Critical"
            for incident in dashboard["incidents"]
        )

        self.assertTrue(critical_incident)


    # TC09: Verify account isolation.
    def test_account_isolation(self):

        dashboard = self.client.get(
            "/api/dashboard",
            headers=self.user1
        ).json()

        incident_id = dashboard["incidents"][0]["id"]

        # User two must not modify user one's incident.
        response = self.client.patch(
            f"/api/incidents/{incident_id}",
            headers=self.user2,
            json={"status": "Resolved"}
        )

        self.assertEqual(response.status_code, 404)


    # TC10: Verify incident status management.
    def test_incident_update(self):

        dashboard = self.client.get(
            "/api/dashboard",
            headers=self.user1
        ).json()

        incident_id = dashboard["incidents"][0]["id"]

        response = self.client.patch(
            f"/api/incidents/{incident_id}",
            headers=self.user1,
            json={"status": "Investigating"}
        )

        self.assertEqual(response.status_code, 200)


    # TC11: Verify CSV report generation.
    def test_report_export(self):

        response = self.client.get(
            "/api/report",
            headers=self.user1
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn("text/csv",
                      response.headers["content-type"])

        self.assertIn("severity", response.text)


    # TC12: Verify machine learning metrics.
    def test_model_metrics(self):

        response = self.client.get(
            "/api/model",
            headers=self.user1
        )

        self.assertEqual(response.status_code, 200)

        metrics = response.json()

        self.assertEqual(metrics["training_samples"], 1200)

        self.assertEqual(metrics["test_samples"], 400)

        self.assertGreaterEqual(metrics["accuracy"], 0)

        self.assertLessEqual(metrics["accuracy"], 1)


    # TC13: Verify logout invalidates authentication.
    def test_session_invalidation(self):

        headers = self.create_account("logout-test-user")

        response = self.client.post(
            "/api/logout",
            headers=headers
        )

        self.assertEqual(response.status_code, 204)

        response = self.client.get(
            "/api/dashboard",
            headers=headers
        )

        self.assertEqual(response.status_code, 401)


# Run the automated test suite.
if __name__ == "__main__":

    unittest.main(verbosity=2)
