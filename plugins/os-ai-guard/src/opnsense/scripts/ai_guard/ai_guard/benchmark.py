import argparse
import io
import json
import resource
import tempfile
import time
from contextlib import redirect_stdout
from pathlib import Path

from . import cli


def _write_eve(path, count):
    with open(path, "w", encoding="utf-8") as handle:
        for index in range(count):
            record = {
                "event_id": f"BENCH-{index}",
                "timestamp": f"2026-01-01T00:{index // 60:02d}:{index % 60:02d}Z",
                "src_ip": f"192.0.2.{(index % 10) + 1}",
                "dest_ip": "198.51.100.1",
                "src_port": 40000 + (index % 100),
                "dest_port": 443 + (index % 5),
                "proto": "TCP",
                "alert": {
                    "signature_id": 1000 + (index % 3),
                    "signature": f"Benchmark signature {index % 3}",
                    "severity": 2,
                    "action": "allowed",
                },
            }
            handle.write(json.dumps(record) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ai-guard-benchmark")
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--eve", default="/tmp/ai-guard-benchmark-eve.json")
    parser.add_argument("--db", default="/tmp/ai-guard-benchmark.sqlite")
    args = parser.parse_args(argv)

    for path in [args.eve, args.db]:
        Path(path).unlink(missing_ok=True)
    _write_eve(args.eve, args.count)

    before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    started = time.perf_counter()
    with redirect_stdout(io.StringIO()):
        result = cli.main(["process", "--eve", args.eve, "--db", args.db])
    duration = time.perf_counter() - started
    after = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if result != 0:
        return result

    print(
        json.dumps(
            {
                "alerts": args.count,
                "duration_seconds": duration,
                "max_rss_kb": after,
                "previous_max_rss_kb": before,
                "database": args.db,
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
