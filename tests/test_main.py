import unittest
from unittest.mock import patch

import requests

from src import main


class SummarizeTextTests(unittest.TestCase):
    @patch("src.main.requests.post")
    def test_sends_api_key_in_header_and_returns_summary(self, post):
        response = unittest.mock.Mock()
        response.status_code = 200
        response.json.return_value = {
            "candidates": [
                {"content": {"parts": [{"text": "A concise summary."}]}}
            ]
        }
        response.raise_for_status.return_value = None
        post.return_value = response

        result = main.summarize_text("Some input text.", "test-api-key")

        self.assertEqual(result, "A concise summary.")
        self.assertEqual(post.call_args.kwargs["headers"]["x-goog-api-key"], "test-api-key")
        self.assertNotIn("params", post.call_args.kwargs)

    @patch("src.main.requests.post")
    def test_reports_missing_model_endpoint_without_leaking_key(self, post):
        response = unittest.mock.Mock()
        response.status_code = 404
        post.return_value = response

        with self.assertRaisesRegex(RuntimeError, "HTTP 404") as error:
            main.summarize_text("Some input text.", "test-api-key")

        self.assertNotIn("test-api-key", str(error.exception))
        post.assert_called_once()

    @patch("src.main.requests.post")
    def test_sanitizes_request_errors(self, post):
        post.side_effect = requests.exceptions.ConnectionError(
            "request failed for URL containing test-api-key"
        )

        with self.assertRaisesRegex(RuntimeError, "Request failed while contacting Gemini") as error:
            main.summarize_text("Some input text.", "test-api-key")

        self.assertNotIn("test-api-key", str(error.exception))


if __name__ == "__main__":
    unittest.main()
