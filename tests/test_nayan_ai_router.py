import unittest
from unittest.mock import Mock
from nayan_ai.router import NayanAIRouter, ProviderRoutingError


class NayanAIRouterTests(unittest.TestCase):
    def test_cloud_first_uses_cloud_when_available(self):
        cloud, local = Mock(), Mock()
        cloud.generate.return_value = "cloud answer"
        router = NayanAIRouter(cloud, local, strategy="cloud_first")
        self.assertEqual(router.generate("hello"), "cloud answer")
        cloud.generate.assert_called_once_with("hello")
        local.generate.assert_not_called()

    def test_cloud_first_falls_back_to_local(self):
        cloud, local = Mock(), Mock()
        cloud.generate.side_effect = RuntimeError("cloud unavailable")
        local.generate.return_value = "local answer"
        self.assertEqual(NayanAIRouter(cloud, local).generate("hello"), "local answer")
        local.generate.assert_called_once_with("hello")

    def test_local_first_prefers_local_provider(self):
        cloud, local = Mock(), Mock()
        local.generate.return_value = "private local answer"
        router = NayanAIRouter(cloud, local, strategy="local_first")
        self.assertEqual(router.generate("private prompt"), "private local answer")
        local.generate.assert_called_once_with("private prompt")
        cloud.generate.assert_not_called()

    def test_reports_both_provider_failures(self):
        cloud, local = Mock(), Mock()
        cloud.generate.side_effect = RuntimeError("cloud down")
        local.generate.side_effect = RuntimeError("ollama down")
        with self.assertRaises(ProviderRoutingError) as caught:
            NayanAIRouter(cloud, local).generate("hello")
        self.assertIn("cloud down", str(caught.exception))
        self.assertIn("ollama down", str(caught.exception))

    def test_rejects_empty_prompt(self):
        with self.assertRaises(ValueError):
            NayanAIRouter(Mock(), None).generate("  ")

    def test_rejects_invalid_strategy(self):
        with self.assertRaises(ValueError):
            NayanAIRouter(Mock(), Mock(), strategy="random")

    def test_requires_at_least_one_provider(self):
        with self.assertRaises(ValueError):
            NayanAIRouter(None, None)


if __name__ == "__main__":
    unittest.main()
