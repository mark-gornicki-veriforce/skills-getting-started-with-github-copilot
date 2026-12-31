import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities = {
            "Chess Club": {"participants": ["alice+chess@example.com", "bob@example.com"]},
            "Other Club": {"participants": ["alice+chess@example.com"]},
        }
        self.activities_patch = patch.dict(activities, self.activities, clear=True)
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = TestClient(app)

    def test_unregister_removes_only_the_requested_participant_and_activity(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup",
            params={"email": "alice+chess@example.com"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.activities["Chess Club"]["participants"], ["bob@example.com"])
        self.assertEqual(self.activities["Other Club"]["participants"], ["alice+chess@example.com"])
        self.assertEqual(self.client.get("/activities").json()["Chess Club"]["participants"], ["bob@example.com"])

    def test_unregister_removes_legacy_duplicate_signups(self):
        self.activities["Chess Club"]["participants"].append("alice+chess@example.com")

        response = self.client.delete(
            "/activities/Chess%20Club/signup",
            params={"email": "alice+chess@example.com"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.activities["Chess Club"]["participants"], ["bob@example.com"])

    def test_unregister_missing_activity_or_participant(self):
        missing_activity = self.client.delete(
            "/activities/Unknown/signup", params={"email": "alice+chess@example.com"}
        )
        missing_participant = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "nobody@example.com"}
        )

        self.assertEqual(missing_activity.status_code, 404)
        self.assertEqual(missing_activity.json()["detail"], "Activity not found")
        self.assertEqual(missing_participant.status_code, 404)
        self.assertEqual(missing_participant.json()["detail"], "Student not signed up for this activity")
        self.assertEqual(self.activities["Chess Club"]["participants"], ["alice+chess@example.com", "bob@example.com"])


if __name__ == "__main__":
    unittest.main()
