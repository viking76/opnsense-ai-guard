# Build Manifest Contract

**Phase**: 1 — Design

## Purpose

The Rust master build `oag-build` reads one manifest and refuses to build with missing or mismatched pins.

## Required values

| Field | Value |
|---|---|
| `opnsense_version` | `26.7.11` |
| `core_commit` | `92892df20aa292957c5609b75c0d7c2bfd29ada6` |
| `src_commit` | `650e2eeef1259d7f464e71df1cf5bbf10e31f71a` |
| `ports_commit` | `81b93c1a319a322ac1db3d314ad15bd5f0633f52` |
| `tools_commit` | `2fee0462869fbee0bf9159f4e4119e21cb2ddf2d` |
| `plugins_commit` | `79dbe8caaa0445850861a360923566638a10ec7f` |
| `freebsd_target` | `15.1 RELEASE-p8` |
| `build_host` | `FreeBSD 15.1 RELEASE amd64` |
| `python` | `3.13` |
| `suricata` | `8.0.8` |
| `rust` | `1.98.1` |
| `image_target` | `dvd` |
| `uefi` | `true` |
| `timestamp` | `1783942495` |

## Manifest format

`build/manifest.env` uses one `key = value` pair per line. Blank lines and lines starting with `#` are ignored. Values may be quoted. Unknown, missing or duplicate keys are errors.

## Commands

- `oag-build verify`: validates the manifest and pinned commit formats.
- `oag-build build`: runs the pinned OPNsense `update` and `dvd` targets. Custom plugin packaging and artifact checksums are implemented with the ISO assembly tasks.
- `oag-build test`: runs the Rust and artifact tests.
- `oag-build clean`: removes generated build artifacts.

## Reproducibility

- Missing or mismatched pins stop the build with a clear error.
- The fixed timestamp is taken from the OPNsense 26.7 build configuration.
- Build logs are generated for every build.
