import io
import json
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ai"))

from ai_guard.ids_client import IdsClient, IdsClientError


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class IdsClientTests(unittest.TestCase):
    def test_query_alerts_uses_read_only_post(self):
        with patch(
            "urllib.request.urlopen",
            return_value=FakeResponse({"rows": [{"alert": "test"}]}),
        ) as mocked:
            client = IdsClient("https://firewall.example")
            result = client.query_alerts({"filter": "test"})
        self.assertEqual(result["rows"][0]["alert"], "test")
        request = mocked.call_args[0][0]
        self.assertEqual(request.full_url, "https://firewall.example/api/ids/service/query_alerts")
        self.assertEqual(request.method, "POST")
        self.assertIn(b"filter=test", request.data)

    def test_status_uses_get(self):
        with patch(
            "urllib.request.urlopen",
            return_value=FakeResponse({"status": "running"}),
        ) as mocked:
            client = IdsClient("https://firewall.example")
            result = client.status()
        self.assertEqual(result["status"], "running")
        request = mocked.call_args[0][0]
        self.assertEqual(request.method, "GET")
        self.assertTrue(request.full_url.endswith("/api/ids/service/status"))

    def test_get_alert_info_quotes_parameters(self):
        with patch(
            "urllib.request.urlopen",
            return_value=FakeResponse({"alert": "test"}),
        ) as mocked:
            client = IdsClient("https://firewall.example")
            client.get_alert_info("A 1", "file 1")
        request = mocked.call_args[0][0]
        self.assertIn("alertId=A+1", request.full_url)
        self.assertIn("fileid=file+1", request.full_url)


    def test_base_url_trailing_slash_is_normalized(self):
        with patch(
            "urllib.request.urlopen",
            return_value=FakeResponse({"status": "ok"}),
        ) as mocked:
            client = IdsClient("https://firewall.example/")
            client.status()
        request = mocked.call_args[0][0]
        self.assertEqual(request.full_url, "https://firewall.example/api/ids/service/status")

    def test_timeout_is_forwarded(self):
        with patch(
            "urllib.request.urlopen",
            return_value=FakeResponse({"status": "ok"}),
        ) as mocked:
            client = IdsClient("https://firewall.example", timeout=12)
            client.status()
        self.assertEqual(mocked.call_args.kwargs["timeout"], 12)

    def test_get_alert_logs_uses_get(self):
        with patch(
            "urllib.request.urlopen",
            return_value=FakeResponse({"rows": []}),
        ) as mocked:
            client = IdsClient("https://firewall.example")
            client.get_alert_logs()
        request = mocked.call_args[0][0]
        self.assertEqual(request.method, "GET")
        self.assertTrue(request.full_url.endswith("/api/ids/service/get_alert_logs"))

    def test_invalid_json_raises_client_error(self):
        class RawResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return b"not-json"

        with patch("urllib.request.urlopen", return_value=RawResponse()):
            with self.assertRaises(IdsClientError) as context:
                IdsClient("https://firewall.example").status()
        message = str(context.exception)
        self.assertIn("invalid JSON response", message)
        self.assertIn("/api/ids/service/status", message)

    def test_http_error_includes_status_url_and_body(self):
        url = "https://firewall.example/api/ids/service/status"
        error = urllib.error.HTTPError(url, 500, "Server Error", None, io.BytesIO(b"boom"))
        with patch("urllib.request.urlopen", side_effect=error):
            with self.assertRaises(IdsClientError) as context:
                IdsClient("https://firewall.example").status()
        message = str(context.exception)
        self.assertIn("HTTP 500", message)
        self.assertIn(url, message)
        self.assertIn("boom", message)

    def test_url_error_has_comprehensive_diagnostic(self):
        url = "https://firewall.example/api/ids/service/status"
        with patch(
            "urllib.request.urlopen",
            side_effect=urllib.error.URLError("connection refused"),
        ):
            with self.assertRaises(IdsClientError) as context:
                IdsClient("https://firewall.example").status()
        message = str(context.exception)
        self.assertIn("GET", message)
        self.assertIn(url, message)
        self.assertIn("connection refused", message)

    def test_timeout_is_wrapped(self):
        with patch("urllib.request.urlopen", side_effect=TimeoutError("timed out")):
            with self.assertRaises(IdsClientError) as context:
                IdsClient("https://firewall.example").status()
        self.assertIn("timed out", str(context.exception))


if __name__ == "__main__":
    unittest.main()
