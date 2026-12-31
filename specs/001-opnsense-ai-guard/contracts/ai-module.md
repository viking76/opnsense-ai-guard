# AI Guard Module Contracts

**Phase**: 1 — Design

## Purpose

These contracts define the `os-ai-guard` plugin API and the internal AI processing boundary.

## Plugin API

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/ai_guard/analysis/status` | AI service and plugin status |
| `GET` | `/api/ai_guard/analysis/anomalies` | List anomalies with status and limit filters |
| `GET` | `/api/ai_guard/analysis/incidents` | List incidents with status and limit filters |
| `POST` | `/api/ai_guard/analysis/validate` | Confirm or dismiss an anomaly or incident |
| `GET` | `/api/ai_guard/general/get` | Read AI Guard settings |
| `POST` | `/api/ai_guard/general/set` | Update AI Guard settings as administrator |

## Validation payload

```json
{
  "entity_type": "anomaly",
  "entity_id": "ANOM-000123",
  "action": "confirm",
  "comment": "Investigate source host"
}
```

Allowed actions are `confirm` and `dismiss`. Every validation is stored in the `validations` table.

## Processing contract

- Input: local Alert JSON from Suricata EVE and firewall logs.
- Output: Anomaly and Incident JSON matching `data-model.md`.
- The AI service makes no external network calls.
- The AI service exposes no traffic blocking action.
- If processing fails, the plugin reports degraded mode and OPNsense continues normally.

## Security

- All plugin endpoints use OPNsense authentication and ACL.
- Settings writes require an administrator.
- Validation actions are journaled with administrator identity and timestamp.
