# Source: tests/ai/test_ai_guard.py (lines 7-56)
# Relevance: 1
# Tokens: 395

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ai"))

from ai_guard import analysis, cli, storage


def make_alert(event_id, timestamp, src_ip, dest_ip, dest_port, signature_id):
    return {
        "event_id": event_id,
        "timestamp": timestamp,
        "src_ip": src_ip,
        "dest_ip": dest_ip,
        "src_port": 40000,
        "dest_port": dest_port,
        "proto": "TCP",
        "alert": {
            "signature_id": signature_id,
            "signature": f"Signature {signature_id}",
            "severity": 2,
            "action": "allowed",
        },
    }


class AIGuardTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.eve = self.root / "eve.json"
        self.db = self.root / "ai-guard.sqlite"
        alerts = [
            make_alert(f"A{index}", f"2026-01-01T00:00:0{index}Z", "192.0.2.1", "198.51.100.1", 443, 1000)
            for index in range(5)
        ]
        alerts.extend(
            [
                make_alert("B1", "2026-01-01T00:01:00Z", "192.0.2.2", "198.51.100.2", 80, 2000),
                make_alert("B2", "2026-01-01T00:01:01Z", "192.0.2.3", "198.51.100.3", 22, 3000),
            ]
        )
        self.eve.write_text("\n".join(json.dumps(alert) for alert in alerts) + "\n")

    def tearDown(self):
        self.tempdir.cleanup()

    def run_cli(self, arguments):
        output = io.StringIO()
        with redirect_stdout(output):
            result = cli.main(arguments)