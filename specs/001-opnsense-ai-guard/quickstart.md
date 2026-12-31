# Quickstart — OPNsense AI Guard V1

**Status**: Phase 1 design; initial build master commands are implemented and tested.

## Prerequisites

- Build host: FreeBSD 15.1 RELEASE amd64, at least 50 GB disk and 16 GB RAM.
- Rust 1.98.1 for `oag-build`.
- OPNsense 26.7.11 repositories pinned to the commits in `research.md`.
- Appliance target: x86_64 UEFI, 2 network interfaces, 8 GB RAM and 64 GB SSD.

## Build

1. Clone this repository and the pinned OPNsense tools repositories.
2. Create the build manifest according to `contracts/build-manifest.md`.
3. Run `cargo run --manifest-path build/Cargo.toml -- verify --manifest build/manifest.env`.
4. Run `cargo run --manifest-path build/Cargo.toml -- build --dry-run --manifest build/manifest.env` to preview the OPNsense commands.
5. On the FreeBSD build host, run `cargo run --manifest-path build/Cargo.toml -- build --manifest build/manifest.env`.
6. Run `cargo test --manifest-path build/Cargo.toml`.

## Install and configure

1. Boot the ISO in UEFI mode and install it on the appliance SSD.
2. Configure WAN and LAN through the OPNsense UI.
3. Enable native Suricata IDS/IPS: select `pcap` for IDS or `netmap`/`divert` for IPS, then validate all blocking rules as administrator.
4. Enable the `os-ai-guard` plugin and start the local AI service.
5. Review anomalies and incidents from the OPNsense administration UI.

## Validate

- Run `cargo run --manifest-path build/Cargo.toml -- verify --manifest build/manifest.env` and `cargo test --manifest-path build/Cargo.toml`.
- Execute the ISO tests in `tests/iso/`.
- Execute Suricata detection and IPS tests in `tests/ids/`.
- Execute local-only and no-automatic-blocking tests in `tests/ai/`.
- Confirm that disabling the AI service does not affect the firewall or Suricata.
- Run `PYTHONPATH=ai python3 -m ai_guard.benchmark --count 1000 --eve /tmp/ai-guard-benchmark-eve.json --db /tmp/ai-guard-benchmark.sqlite` for the resource benchmark.
- Run `python3 tests/acceptance.py` for the local acceptance checks.

## AI service

```sh
PYTHONPATH=ai python3 -m ai_guard process --eve /path/to/eve.json --db /tmp/ai-guard.sqlite
PYTHONPATH=ai python3 -m ai_guard status --db /tmp/ai-guard.sqlite
python3 -m unittest discover -s tests/ai -v
```

## Backup and updates

- Back up the OPNsense configuration through the OPNsense UI and copy the AI database with `cp /var/db/opnsense-ai-guard.sqlite /backup/opnsense-ai-guard.sqlite`.
- Apply standard OPNsense updates for the base system.
- Rebuild the custom ISO when OPNsense AI Guard components change.
