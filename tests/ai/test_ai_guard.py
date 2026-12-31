import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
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


def make_analysis_alert(
    event_id, timestamp, src_ip, dest_ip, dest_port=443, signature_id=1000, signature=None
):
    return {
        "id": event_id,
        "timestamp": timestamp,
        "src_ip": src_ip,
        "dest_ip": dest_ip,
        "dest_port": dest_port,
        "signature_id": signature_id,
        "signature": signature or f"Signature {signature_id}",
        "severity": 2,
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
        self.firewall_log = self.root / "firewall.json"
        self.firewall_log.write_text(
            json.dumps(
                {
                    "id": "F1",
                    "timestamp": "2026-01-01T00:02:00Z",
                    "src_ip": "192.0.2.4",
                    "dest_ip": "198.51.100.4",
                    "dest_port": 53,
                    "protocol": "UDP",
                    "action": "blocked",
                }
            )
            + "\n"
        )

    def tearDown(self):
        self.tempdir.cleanup()

    def run_cli(self, arguments):
        output = io.StringIO()
        with redirect_stdout(output):
            result = cli.main(arguments)
        return result, output.getvalue()

    def test_process_creates_alerts_and_incident(self):
        result, output = self.run_cli(["process", "--eve", str(self.eve), "--db", str(self.db)])
        self.assertEqual(result, 0)
        summary = json.loads(output)
        self.assertEqual(summary["ingested"], 7)
        connection = storage.connect(self.db)
        self.assertEqual(storage.counts(connection)["alerts"], 7)
        self.assertGreaterEqual(storage.counts(connection)["incidents"], 1)

    def test_process_ingests_firewall_log(self):
        result, output = self.run_cli(
            [
                "process",
                "--eve",
                str(self.eve),
                "--firewall-log",
                str(self.firewall_log),
                "--db",
                str(self.db),
            ]
        )
        self.assertEqual(result, 0)
        self.assertEqual(json.loads(output)["ingested"], 8)
        connection = storage.connect(self.db)
        self.assertEqual(storage.counts(connection)["alerts"], 8)
        firewall_alerts = connection.execute(
            "SELECT COUNT(*) FROM alerts WHERE signature = 'firewall'"
        ).fetchone()[0]
        self.assertEqual(firewall_alerts, 1)

    def test_zscore_anomaly_is_detected(self):
        alerts = []
        for index in range(10):
            alerts.append(
                {
                    "id": f"H{index}",
                    "timestamp": f"2026-01-01T00:00:{index:02d}Z",
                    "src_ip": "192.0.2.10",
                    "dest_ip": "198.51.100.10",
                    "dest_port": 443,
                    "signature_id": 1000,
                    "signature": "Signature 1000",
                    "severity": 2,
                }
            )
        for index, src_ip in enumerate(["192.0.2.11", "192.0.2.12", "192.0.2.13", "192.0.2.14", "192.0.2.15"]):
            alerts.append(
                {
                    "id": f"L{index}",
                    "timestamp": f"2026-01-01T00:01:{index:02d}Z",
                    "src_ip": src_ip,
                    "dest_ip": "198.51.100.11",
                    "dest_port": 80 + index,
                    "signature_id": 2000 + index,
                    "signature": f"Signature {2000 + index}",
                    "severity": 1,
                }
            )
        anomalies = analysis._anomalies(alerts)
        self.assertTrue(any(anomaly["type"] == "zscore" for anomaly in anomalies))

    def test_validate_updates_entity_and_stores_validation(self):
        self.run_cli(["process", "--eve", str(self.eve), "--db", str(self.db)])
        connection = storage.connect(self.db)
        anomaly = connection.execute("SELECT id FROM anomalies LIMIT 1").fetchone()
        self.assertIsNotNone(anomaly)
        result, _ = self.run_cli(
            [
                "validate",
                "--db",
                str(self.db),
                "--entity-type",
                "anomaly",
                "--entity-id",
                anomaly["id"],
                "--action",
                "confirm",
                "--decided-by",
                "test-admin",
            ]
        )
        self.assertEqual(result, 0)
        self.assertEqual(
            connection.execute("SELECT COUNT(*) FROM validations").fetchone()[0],
            1,
        )
        status = connection.execute(
            "SELECT status FROM anomalies WHERE id = ?", (anomaly["id"],)
        ).fetchone()[0]
        self.assertEqual(status, "confirmed")

    def test_status_is_unavailable_without_database(self):
        missing = self.root / "missing.sqlite"
        result, output = self.run_cli(["status", "--db", str(missing)])
        self.assertEqual(result, 0)
        self.assertEqual(json.loads(output)["status"], "unavailable")

    def test_list_incidents_returns_json(self):
        self.run_cli(["process", "--eve", str(self.eve), "--db", str(self.db)])
        result, output = self.run_cli(["list-incidents", "--db", str(self.db)])
        self.assertEqual(result, 0)
        self.assertGreaterEqual(len(json.loads(output)), 1)


    def test_cli_error_returns_structured_diagnostic(self):
        result, output = self.run_cli(
            ["process", "--eve", str(self.root / "missing.json"), "--db", str(self.db)]
        )
        self.assertEqual(result, 1)
        payload = json.loads(output)
        self.assertEqual(payload["status"], "error")
        self.assertEqual(payload["command"], "process")
        self.assertIn("error_type", payload)
        self.assertIn("traceback", payload)


    def test_rare_port_anomaly_is_detected(self):
        self.run_cli(["process", "--eve", str(self.eve), "--db", str(self.db)])
        connection = storage.connect(self.db)
        rows = connection.execute(
            "SELECT type, score FROM anomalies WHERE type = 'rare_port'"
        ).fetchall()
        self.assertGreaterEqual(len(rows), 1)
        self.assertTrue(all(row["score"] == 20 for row in rows))

    def test_analysis_is_idempotent(self):
        self.run_cli(["process", "--eve", str(self.eve), "--db", str(self.db)])
        connection = storage.connect(self.db)
        before = storage.counts(connection)
        self.run_cli(["process", "--eve", str(self.eve), "--db", str(self.db)])
        self.assertEqual(before, storage.counts(connection))

    def test_incident_window_splits_after_five_minutes(self):
        alerts = []
        timestamps = [
            "2026-01-01T00:00:00Z",
            "2026-01-01T00:01:00Z",
            "2026-01-01T00:02:00Z",
            "2026-01-01T00:10:00Z",
            "2026-01-01T00:11:00Z",
            "2026-01-01T00:12:00Z",
        ]
        for index, timestamp in enumerate(timestamps):
            alerts.append(
                {
                    "id": f"W{index}",
                    "timestamp": timestamp,
                    "src_ip": "192.0.2.20",
                    "dest_ip": "198.51.100.20",
                    "dest_port": 443,
                    "signature_id": 1000,
                    "signature": "Signature 1000",
                    "severity": 2,
                }
            )
        self.assertEqual(len(analysis._incidents(alerts, [])), 2)

    def test_incident_requires_three_alerts(self):
        alerts = [
            {
                "id": f"S{index}",
                "timestamp": f"2026-01-01T00:00:0{index}Z",
                "src_ip": "192.0.2.21",
                "dest_ip": "198.51.100.21",
                "dest_port": 443,
                "signature_id": 1000,
                "signature": "Signature 1000",
                "severity": 2,
            }
            for index in range(2)
        ]
        self.assertEqual(analysis._incidents(alerts, []), [])

    def test_validate_incident_dismiss_closes_incident(self):
        self.run_cli(["process", "--eve", str(self.eve), "--db", str(self.db)])
        connection = storage.connect(self.db)
        incident = connection.execute("SELECT id FROM incidents LIMIT 1").fetchone()
        self.assertIsNotNone(incident)
        result, _ = self.run_cli(
            [
                "validate",
                "--db",
                str(self.db),
                "--entity-type",
                "incident",
                "--entity-id",
                incident["id"],
                "--action",
                "dismiss",
                "--decided-by",
                "test-admin",
            ]
        )
        self.assertEqual(result, 0)
        status = connection.execute(
            "SELECT status FROM incidents WHERE id = ?", (incident["id"],)
        ).fetchone()[0]
        self.assertEqual(status, "closed")
        entity_type = connection.execute(
            "SELECT entity_type FROM validations ORDER BY rowid DESC LIMIT 1"
        ).fetchone()[0]
        self.assertEqual(entity_type, "incident")

    def test_list_anomalies_filters_status_and_limit(self):
        self.run_cli(["process", "--eve", str(self.eve), "--db", str(self.db)])
        connection = storage.connect(self.db)
        anomaly = connection.execute("SELECT id FROM anomalies LIMIT 1").fetchone()
        self.run_cli(
            [
                "validate",
                "--db",
                str(self.db),
                "--entity-type",
                "anomaly",
                "--entity-id",
                anomaly["id"],
                "--action",
                "confirm",
            ]
        )
        result, output = self.run_cli(
            [
                "list-anomalies",
                "--db",
                str(self.db),
                "--status",
                "confirmed",
                "--limit",
                "1",
            ]
        )
        self.assertEqual(result, 0)
        rows = json.loads(output)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "confirmed")
        _, output = self.run_cli(
            ["list-anomalies", "--db", str(self.db), "--status", "dismissed"]
        )
        self.assertEqual(json.loads(output), [])

    def test_ingest_ignores_malformed_and_non_alert_lines(self):
        path = self.root / "mixed.json"
        valid = make_alert(
            "ONLY", "2026-01-01T00:00:00Z", "192.0.2.30", "198.51.100.30", 443, 1000
        )
        path.write_text(
            "not json\n"
            + json.dumps({"timestamp": "2026-01-01T00:00:00Z"})
            + "\n"
            + json.dumps(valid)
            + "\n"
        )
        result, output = self.run_cli(["ingest", "--eve", str(path), "--db", str(self.db)])
        self.assertEqual(result, 0)
        self.assertEqual(json.loads(output)["ingested"], 1)
        connection = storage.connect(self.db)
        self.assertEqual(storage.counts(connection)["alerts"], 1)

    def test_status_ok_after_process(self):
        self.run_cli(["process", "--eve", str(self.eve), "--db", str(self.db)])
        result, output = self.run_cli(["status", "--db", str(self.db)])
        self.assertEqual(result, 0)
        payload = json.loads(output)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["alerts"], 7)


    def test_ewma_anomaly_detects_spike(self):
        alerts = [
            make_analysis_alert(
                f"BASE{index}",
                f"2026-01-01T00:0{index}:00Z",
                "192.0.2.50",
                "198.51.100.50",
            )
            for index in range(3)
        ]
        alerts.extend(
            make_analysis_alert(
                f"SPIKE{index}",
                f"2026-01-01T00:03:0{index}Z",
                "192.0.2.50",
                "198.51.100.50",
            )
            for index in range(5)
        )
        anomalies = analysis._anomalies(alerts)
        self.assertTrue(any(anomaly["type"] == "ewma" for anomaly in anomalies))

    def test_ewma_ignores_steady_rate(self):
        alerts = [
            make_analysis_alert(
                f"STEADY{index}",
                f"2026-01-01T00:0{index}:00Z",
                "192.0.2.51",
                "198.51.100.51",
            )
            for index in range(5)
        ]
        anomalies = analysis._anomalies(alerts)
        self.assertFalse(any(anomaly["type"] == "ewma" for anomaly in anomalies))

    def test_rare_destination_anomaly_is_detected(self):
        self.run_cli(["process", "--eve", str(self.eve), "--db", str(self.db)])
        connection = storage.connect(self.db)
        rows = connection.execute(
            "SELECT type FROM anomalies WHERE type = 'rare_destination'"
        ).fetchall()
        self.assertGreaterEqual(len(rows), 1)

    def test_incident_summary_contains_top_signature(self):
        alerts = [
            make_analysis_alert(
                "SUM0",
                "2026-01-01T00:00:00Z",
                "192.0.2.60",
                "198.51.100.60",
                signature="Sig A",
            ),
            make_analysis_alert(
                "SUM1",
                "2026-01-01T00:01:00Z",
                "192.0.2.60",
                "198.51.100.60",
                signature="Sig A",
            ),
            make_analysis_alert(
                "SUM2",
                "2026-01-01T00:02:00Z",
                "192.0.2.60",
                "198.51.100.60",
                signature="Sig B",
            ),
        ]
        incidents = analysis._incidents(alerts, [])
        self.assertEqual(len(incidents), 1)
        summary = incidents[0]["entity"]["summary"]
        self.assertIn("Sig A", summary)
        self.assertIn("2", summary)


    def test_validate_unknown_entity_returns_structured_error(self):
        result, output = self.run_cli(
            [
                "validate",
                "--db",
                str(self.db),
                "--entity-type",
                "anomaly",
                "--entity-id",
                "ANOM-UNKNOWN",
                "--action",
                "confirm",
            ]
        )
        self.assertEqual(result, 1)
        payload = json.loads(output)
        self.assertEqual(payload["status"], "error")
        self.assertIn("not found", payload["error"])
        connection = storage.connect(self.db)
        self.assertEqual(
            connection.execute("SELECT COUNT(*) FROM validations").fetchone()[0],
            0,
        )

    def test_list_commands_reject_invalid_limit(self):
        for command in ["list-anomalies", "list-incidents"]:
            with self.subTest(command=command):
                result, output = self.run_cli(
                    [command, "--db", str(self.db), "--limit", "0"]
                )
                self.assertEqual(result, 1)
                payload = json.loads(output)
                self.assertEqual(payload["status"], "error")
                self.assertIn("limit", payload["error"])


if __name__ == "__main__":
    unittest.main()
