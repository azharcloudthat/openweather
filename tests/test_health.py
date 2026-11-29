import unittest

from app import create_app


class HealthTests(unittest.TestCase):
    def test_health_returns_ok(self):
        client = create_app().test_client()

        response = client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_version_returns_version(self):
        client = create_app().test_client()

        response = client.get("/version")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"version": "1.0.0"})


if __name__ == "__main__":
    unittest.main()