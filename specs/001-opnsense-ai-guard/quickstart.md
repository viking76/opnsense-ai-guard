# Quickstart — OPNsense AI Guard V1

**Status**: Phase 1 design draft. Commands will be validated during implementation.

## Prerequisites

- Build host: FreeBSD 15.1 RELEASE amd64, at least 50 GB disk and 16 GB RAM.
- Rust 1.98.1 for `oag-build`.
- OPNsense 26.7.11 repositories pinned to the commits in `research.md`.
- Appliance target: x86_64 UEFI, 2 network interfaces, 8 GB RAM and 64 GB SSD.

## Build

1. Clone this repository and the pinned OPNsense tools repositories.
2. Create the build manifest according to `contracts/build-manifest.md`.
3. Run `oag-build verify` to validate all pins.
4. Run `oag-build build` to produce the custom DVD UEFI ISO.
5. Run `oag-build test` to execute build and artifact tests.

## Install and configure

1. Boot the ISO in UEFI mode and install it on the appliance SSD.
2. Configure WAN and LAN through the OPNsense UI.
3. Enable native Suricata IDS/IPS and validate all blocking rules as administrator.
4. Enable the `os-ai-guard` plugin and start the local AI service.
5. Review anomalies and incidents from the OPNsense administration UI.

## Validate

- Run `oag-build verify` and `oag-build test`.
- Execute the ISO tests in `tests/iso/`.
- Execute Suricata detection and IPS tests in `tests/ids/`.
- Execute local-only and no-automatic-blocking tests in `tests/ai/`.
- Confirm that disabling the AI service does not affect the firewall or Suricata.

## Backup and updates

- Back up the OPNsense configuration and `/var/db/opnsense-ai-guard.sqlite`.
- Apply standard OPNsense updates for the base system.
- Rebuild the custom ISO when OPNsense AI Guard components change.
