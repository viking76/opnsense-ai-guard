import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ai"))

from ai_guard.ids_client import IdsClient


@unittest.skipUnless(sys.platform.startswith("freebsd"), "requires FreeBSD")
class SuricataTests(unittest.TestCase):
    def test_suricata_version(self):
        if os.environ.get("OAG_SURICATA_TEST") != "1":
            self.skipTest("OAG_SURICATA_TEST is not enabled")
        binary = shutil.which("suricata")
        self.assertIsNotNone(binary)
        result = subprocess.run([binary, "-V"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Suricata", result.stdout)

    def test_ids_api_status(self):
        base_url = os.environ.get("OAG_OPNSENSE_URL")
        if not base_url:
            self.skipTest("OAG_OPNSENSE_URL is not set")
        status = IdsClient(base_url).status()
        self.assertIsInstance(status, dict)


if __name__ == "__main__":
    unittest.main()
