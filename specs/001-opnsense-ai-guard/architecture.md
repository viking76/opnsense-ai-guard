# Architecture — OPNsense AI Guard V1

**Phase**: 1 — Design

**Spec**: [SPEC.md](../../docs/SPEC.md)

**Research**: [research.md](./research.md)

## Summary

The V1 is a custom OPNsense 26.7.11 ISO with native firewall and Suricata IDS/IPS, plus a custom `os-ai-guard` plugin and a local Python 3.13 AI service. A Rust master build orchestrates the ISO and plugin packaging.

## Components

- **OPNsense core**: firewall, routing, NAT, VLAN and administration.
- **Suricata 8.0.8**: native OPNsense IDS/IPS with `pcap`, `netmap` and `divert` modes.
- **AI Guard plugin**: OPNsense MVC UI and API for anomalies, incidents, validations and settings.
- **AI service**: local Python 3.13 daemon for streaming analysis, statistical anomaly detection, correlation and extractive summaries.
- **Build master**: Rust 1.98.1 CLI `oag-build` with `build`, `test`, `verify` and `clean` commands.
- **Storage**: SQLite at `/var/db/opnsense-ai-guard.sqlite`; raw logs remain in OPNsense and Suricata.

## Proposed repository structure

```text
build/
├── src/                 # Rust master build
├── tests/               # Rust integration tests
└── scripts/             # Encapsulated build scripts
ai/                     # Python AI service
plugins/os-ai-guard/    # OPNsense plugin UI and API
tests/                  # Domain test suites
├── build/
├── ids/
├── ai/
└── iso/
```

## Data flow

1. Suricata writes local EVE JSON and OPNsense exposes alert APIs.
2. The AI service reads local EVE JSON and firewall syslog, optionally using the read-only OPNsense IDS API.
3. The AI service computes anomalies and incidents and stores derived data in SQLite.
4. The `os-ai-guard` plugin exposes status, anomalies, incidents and validation APIs to the OPNsense UI.
5. An administrator validates or dismisses recommendations. The AI never blocks traffic.
6. IPS blocking remains native Suricata and uses only administrator-validated rules.

## Design decisions

- Python 3.13 for the AI service, matching the OPNsense 26.7 build configuration and existing Python tooling.
- Rust 1.98.1 for the master build and new build utilities.
- Custom `os-ai-guard` plugin for UI integration; no OPNsense core fork is required.
- SQLite for derived alerts, anomalies, incidents and validations.
- AI service memory target: 256 MB maximum, with bounded state and TTL.
- DVD UEFI ISO target through the OPNsense tools build; full `distribution` build remains optional for release validation.
- Updates use standard OPNsense updates plus custom ISO rebuilds; no custom update server in V1.

## Degraded mode

If the AI service or plugin fails, the firewall and Suricata continue to operate. The OPNsense UI reports the AI module as unavailable.
