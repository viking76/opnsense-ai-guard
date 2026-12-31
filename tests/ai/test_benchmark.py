import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ai"))

from ai_guard import benchmark


class BenchmarkTests(unittest.TestCase):
    def test_benchmark_produces_json_summary(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = io.StringIO()
            with redirect_stdout(output):
                result = benchmark.main(
                    [
                        "--count",
                        "5",
                        "--eve",
                        str(root / "eve.json"),
                        "--db",
                        str(root / "benchmark.sqlite"),
                    ]
                )
            self.assertEqual(result, 0)
            payload = json.loads(output.getvalue())
            self.assertEqual(payload["alerts"], 5)
            self.assertGreaterEqual(payload["duration_seconds"], 0)
            self.assertGreater(payload["max_rss_kb"], 0)
            self.assertTrue((root / "benchmark.sqlite").exists())


if __name__ == "__main__":
    unittest.main()
