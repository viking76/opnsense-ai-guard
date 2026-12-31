# Test suites

- `build/`: build, manifest and artifact tests.
- `ids/`: Suricata IDS and IPS tests.
- `ai/`: local AI, offline, no-automatic-blocking, benchmark and plugin static tests.
- `iso/`: ISO installation, boot and firewall tests.

Rust integration tests for `oag-build` are in `build/tests/`.

## Run locally

```sh
cargo test --manifest-path build/Cargo.toml
python3 -m unittest discover -s tests/ai -v
python3 -m unittest discover -s tests/ids -v
python3 -m unittest discover -s tests/iso -v
python3 tests/acceptance.py
```

Current local coverage includes manifest edge cases and CLI diagnostics, AI idempotency,
incident windows, validation filters, ingestion of malformed input, IDS client behavior,
benchmark output and OPNsense plugin XML/controller structure.

Appliance tests in `ids/` and `iso/` skip outside FreeBSD.
