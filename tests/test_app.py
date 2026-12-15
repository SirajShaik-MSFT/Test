import unittest
from copy import deepcopy

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.original_activities = deepcopy(activities)
        self.client = TestClient(app)

    def tearDown(self):
        activities.clear()
        activities.update(self.original_activities)
        self.client.close()

    def test_unregister_removes_only_selected_participant_and_allows_signup_again(self):
        email = activities["Chess Club"]["participants"][0]
        remaining = activities["Chess Club"]["participants"][1:]
        other_activities = deepcopy(activities)
        del other_activities["Chess Club"]

        response = self.client.delete(
            "/activities/Chess%20Club/unregister", params={"email": email}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"message": f"Unregistered {email} from Chess Club"}
        )
        self.assertEqual(activities["Chess Club"]["participants"], remaining)
        for name, details in other_activities.items():
            self.assertEqual(activities[name], details)
        self.assertEqual(
            self.client.get("/activities").json()["Chess Club"]["participants"],
            remaining,
        )
        self.assertEqual(
            self.client.post(
                "/activities/Chess%20Club/signup", params={"email": email}
            ).status_code,
            200,
        )

    def test_unregister_unknown_activity_returns_not_found_without_changes(self):
        response = self.client.delete(
            "/activities/Unknown/unregister", params={"email": "student@example.edu"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Activity not found"})
        self.assertEqual(activities, self.original_activities)

    def test_unregister_missing_participant_returns_not_found_without_changes(self):
        response = self.client.delete(
            "/activities/Chess%20Club/unregister",
            params={"email": "missing@example.edu"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json(), {"detail": "Student is not registered for this activity"}
        )
        self.assertEqual(activities, self.original_activities)
