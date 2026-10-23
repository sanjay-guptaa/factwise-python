from django.test import SimpleTestCase


class PlannerApiTests(SimpleTestCase):
    def test_users_list_endpoint(self):
        response = self.client.get("/api/users/list/")
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)

    def test_wrong_method_returns_405(self):
        response = self.client.get("/api/users/")
        self.assertEqual(response.status_code, 405)

    def test_invalid_json_returns_400(self):
        response = self.client.post(
            "/api/users/",
            data="{invalid-json",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

