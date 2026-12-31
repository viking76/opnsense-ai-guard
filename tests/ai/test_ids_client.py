import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ai"))

from ai_guard.ids_client import IdsClient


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


if __name__ == "__main__":
    unittest.main()
