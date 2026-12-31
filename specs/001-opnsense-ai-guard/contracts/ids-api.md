# OPNsense IDS API Contracts

**Phase**: 1 — Design

## Purpose

The AI Guard module uses read-only OPNsense IDS APIs to consume alerts. It must not modify Suricata rules or traffic blocking.

## Read-only endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/ids/service/query_alerts` | Query alert rows with filters |
| `GET` | `/api/ids/service/get_alert_logs` | List available alert logs |
| `GET` | `/api/ids/service/get_alert_info` | Get details for one alert |
| `GET` | `/api/ids/service/status` | Get native IDS service status |

## Alert fields

The alert adapter consumes at least:

- `alert`, `alert_action`, `alert_sid`;
- `src_ip`, `dest_ip`, `src_port`, `dest_port`, `protocol`;
- `timestamp`, `severity`;
- `filepos`, `fileid`.

## Restrictions

- The AI module must not call `update_rules`, `reconfigure`, `reload_rules`, `start` or `stop`.
- The AI module must not call OPNsense IDS settings write endpoints.
- Requests use a 5 second timeout and a maximum of 100 rows per page.
- On API failure, the AI module reports itself as unavailable and continues without blocking the firewall.

## Human validation

IPS rules are created, edited and validated only through the native OPNsense IDS administration UI.
