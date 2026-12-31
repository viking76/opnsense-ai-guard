# Validation

## Local checks

- Rust: 25 tests passed with `cargo test --manifest-path build/Cargo.toml`.
- Python AI, IDS client, benchmark and plugin static tests: 39 tests passed with `python3 -m unittest discover -s tests/ai -v`.
- Appliance tests in `tests/ids` and `tests/iso`: 4 tests skipped outside FreeBSD.
- `python3 tests/acceptance.py`: all local checks passed.

## Extended test campaign

- Manifest edge cases: duplicate keys, invalid/zero timestamps, unsupported image target, empty values and malformed lines.
- CLI diagnostics for unknown commands, missing options and unreadable manifests.
- AI idempotency, z-score and EWMA anomalies, rare ports/destinations, incident windows, validation filters and malformed ingestion.
- IDS client URL normalization, timeout forwarding, alert-log retrieval, HTTP status/body diagnostics, URL errors and invalid JSON handling.
- Validation of unknown entities, invalid limits and PHP payload/exec guards.
- Benchmark JSON output and OPNsense plugin XML/controller structure.

## Resource benchmark

Run the benchmark with:

```sh
PYTHONPATH=ai python3 -m ai_guard.benchmark --count 1000 --eve /tmp/ai-guard-benchmark-eve.json --db /tmp/ai-guard-benchmark.sqlite
```

A local smoke run with 100 alerts completed successfully with approximately 20 MB maximum RSS. This is not a reference-appliance measurement.

## Remaining hardware validation

- **T034**: measure resources on the reference appliance.
- **T036**: execute all acceptance criteria and validate `quickstart.md` on the appliance.

Both require a FreeBSD 15.1 / OPNsense 26.7.11 host.
