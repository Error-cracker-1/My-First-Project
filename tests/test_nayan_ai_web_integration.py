import unittest
from unittest.mock import patch

from web_app import app


class NayanAIWebIntegrationTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()
        self.session = {
            "provider": "gemini",
            "model": "gemini-3.5-flash-lite",
            "chat": object(),
            "history": [],
            "provider_histories": {"gemini": [], "ollama": []},
            "models": {
                "gemini-3.5-flash-lite": {"chat": object(), "history": []}
            },
        }

    @patch("web_app.get_session")
    def test_provider_endpoint_rejects_unknown_provider(self, get_session):
        get_session.return_value = ("test", self.session)
        response = self.client.post("/api/provider", json={"provider": "unknown"})
        self.assertEqual(response.status_code, 400)

    @patch("web_app.get_session")
    def test_provider_endpoint_switches_to_ollama(self, get_session):
        get_session.return_value = ("test", self.session)
        response = self.client.post("/api/provider", json={"provider": "ollama"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["provider"], "ollama")
        self.assertEqual(self.session["provider"], "ollama")

    @patch("web_app._generate_answer")
    @patch("web_app.get_session")
    def test_chat_uses_selected_provider_and_records_history(self, get_session, generate):
        get_session.return_value = ("test", self.session)
        self.session["provider"] = "ollama"
        generate.return_value = ("local answer", None)

        response = self.client.post(
            "/api/chat",
            json={"message": "hello", "mode": "chat"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["provider"], "ollama")
        self.assertEqual(response.get_json()["message"], "local answer")
        self.assertEqual(self.session["provider_histories"]["ollama"], [("hello", "local answer")])

    @patch("web_app._generate_answer")
    @patch("web_app.get_session")
    def test_local_provider_error_is_returned_without_fallback(self, get_session, generate):
        get_session.return_value = ("test", self.session)
        self.session["provider"] = "ollama"
        generate.return_value = (None, "Ollama is unavailable.")

        response = self.client.post(
            "/api/chat",
            json={"message": "keep this local", "mode": "chat"},
        )

        self.assertEqual(response.status_code, 502)
        self.assertIn("Ollama is unavailable", response.get_json()["error"])
        generate.assert_called_once()

    @patch("web_app.get_session")
    def test_gemini_model_switch_is_blocked_when_ollama_selected(self, get_session):
        get_session.return_value = ("test", self.session)
        self.session["provider"] = "ollama"
        response = self.client.post("/api/model", json={"model": "gemini-2.5-flash"})
        self.assertEqual(response.status_code, 400)

    @patch("web_app.get_session")
    def test_status_reports_selected_provider(self, get_session):
        get_session.return_value = ("test", self.session)
        self.session["provider"] = "ollama"
        response = self.client.get("/api/status")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["provider"], "ollama")


    @patch("web_app.get_session")
    def test_memory_is_disabled_by_default_and_can_be_enabled(self, get_session):
        from web_app import memory_store
        get_session.return_value = ("memory-test-owner", self.session)
        memory_store.clear_memories("memory-test-owner")
        memory_store.set_enabled("memory-test-owner", False)

        response = self.client.get("/api/memory")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.get_json()["enabled"])

        response = self.client.post("/api/memory/settings", json={"enabled": True})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["enabled"])

    @patch("web_app.get_session")
    def test_memory_crud_is_scoped_to_browser_owner(self, get_session):
        from web_app import memory_store
        get_session.return_value = ("memory-crud-owner", self.session)
        memory_store.clear_memories("memory-crud-owner")
        memory_store.set_enabled("memory-crud-owner", True)

        created = self.client.post("/api/memory", json={"content": "I prefer Python examples"})
        self.assertEqual(created.status_code, 201)
        memory_id = created.get_json()["memory"]["id"]

        updated = self.client.put(
            f"/api/memory/{memory_id}", json={"content": "I prefer Python 3 examples"}
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["memory"]["content"], "I prefer Python 3 examples")

        deleted = self.client.delete(f"/api/memory/{memory_id}")
        self.assertEqual(deleted.status_code, 200)
        missing = self.client.delete(f"/api/memory/{memory_id}")
        self.assertEqual(missing.status_code, 404)

    @patch("web_app.get_session")
    def test_cannot_add_memory_until_opted_in(self, get_session):
        from web_app import memory_store
        get_session.return_value = ("memory-optout-owner", self.session)
        memory_store.clear_memories("memory-optout-owner")
        memory_store.set_enabled("memory-optout-owner", False)

        response = self.client.post("/api/memory", json={"content": "Remember this"})
        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()
