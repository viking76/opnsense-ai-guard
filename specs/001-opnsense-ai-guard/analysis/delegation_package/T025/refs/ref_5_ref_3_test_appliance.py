# Source: specs/001-opnsense-ai-guard/analysis/delegation_package/T017/refs/ref_3_test_appliance.py (lines 1-30)
# Relevance: 1
# Tokens: 199

# Source: tests/iso/test_appliance.py (lines 1-26)
# Relevance: 1
# Tokens: 178

import os
import shutil
import sys
import unittest
from pathlib import Path


@unittest.skipUnless(sys.platform.startswith("freebsd"), "requires FreeBSD")
class ApplianceTests(unittest.TestCase):
    def test_iso_exists(self):
        iso = os.environ.get("OAG_ISO")
        if not iso:
            self.skipTest("OAG_ISO is not set")
        path = Path(iso)
        self.assertTrue(path.is_file())
        self.assertGreater(path.stat().st_size, 0)

    def test_firewall_tools_available(self):
        if os.environ.get("OAG_FIREWALL_TEST") != "1":
            self.skipTest("OAG_FIREWALL_TEST is not enabled")
        self.assertIsNotNone(shutil.which("pfctl"))


if __name__ == "__main__":
    unittest.main()
