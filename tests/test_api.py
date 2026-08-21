import unittest

from fastapi.testclient import TestClient

from genai_api_gateway.api import app


class CompleteApiTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)

    def test_complete_then_cache_hit_on_repeat(self):
        first = self.client.post("/complete", json={"prompt": "summarize invoice risk please"})
        second = self.client.post("/complete", json={"prompt": "summarize invoice risk please"})
        self.assertEqual(first.status_code, 200)
        self.assertFalse(first.json()["cache_hit"])
        self.assertTrue(second.json()["cache_hit"])

    def test_outage_prompt_uses_fallback_provider(self):
        response = self.client.post("/complete", json={"prompt": "simulate an outage scenario"})
        self.assertEqual(response.json()["provider"], "fallback")


if __name__ == "__main__":
    unittest.main()
