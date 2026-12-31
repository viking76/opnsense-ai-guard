# Data Model — OPNsense AI Guard V1

**Phase**: 1 — Design

**Spec**: [SPEC.md](../../docs/SPEC.md)

## Storage

Derived data is stored in SQLite at `/var/db/opnsense-ai-guard.sqlite`.

Raw Suricata EVE JSON and firewall logs remain in their native OPNsense locations and are not duplicated.

Plugin settings are stored in the OPNsense configuration through the `os-ai-guard` model.

## Entities

### Alert

Source: Suricata EVE JSON and OPNsense IDS API.

| Field | Type | Description |
|---|---|---|
| `id` | string | Suricata event identifier or local file position identifier |
| `timestamp` | datetime | Alert time |
| `src_ip`, `dest_ip` | string | Source and destination addresses |
| `src_port`, `dest_port` | integer | Source and destination ports |
| `protocol` | string | Network protocol |
| `signature_id` | integer | Suricata signature ID |
| `signature` | string | Signature name |
| `severity` | integer | Suricata severity |
| `action` | string | Suricata action |
| `file_id`, `file_pos` | string/integer | Native log location |

The unique key is `event_id` when available, otherwise `(file_id, file_pos)`.

### Anomaly

| Field | Type | Description |
|---|---|---|
| `id` | string | Local unique identifier |
| `alert_id` | string | Optional related alert |
| `detected_at` | datetime | Detection time |
| `type` | string | `ewma_rate`, `zscore`, `rare_port` or `rare_destination` |
| `score` | integer | Score from 0 to 100 |
| `explanation` | string | Human-readable reason |
| `evidence` | JSON | Supporting metrics and alert references |
| `status` | string | `new`, `confirmed` or `dismissed` |

### Incident

| Field | Type | Description |
|---|---|---|
| `id` | string | Local unique identifier |
| `created_at`, `updated_at` | datetime | Creation and update times |
| `status` | string | `open`, `investigating` or `closed` |
| `title` | string | Short incident title |
| `severity` | integer | Operational severity |
| `summary` | string | Extractive operational summary |

### Validation

| Field | Type | Description |
|---|---|---|
| `id` | string | Local unique identifier |
| `entity_type` | string | `anomaly` or `incident` |
| `entity_id` | string | Validated entity |
| `action` | string | `confirm` or `dismiss` |
| `decided_by` | string | OPNsense administrator |
| `decided_at` | datetime | Validation time |
| `comment` | string | Optional administrator comment |

## Relationships

- An incident has many alerts and anomalies through join tables.
- An anomaly may reference one alert.
- A validation references exactly one anomaly or incident.

## Retention and privacy

- Streaming state uses TTL and a maximum number of tracked entities.
- Derived data retention is 30 days by default.
- All data remains on the appliance; no external AI service is used.
