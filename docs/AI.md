# AI Guard service

## Local processing

Run the AI service from the repository root:

```sh
PYTHONPATH=ai python3 -m ai_guard process --eve /path/to/eve.json --firewall-log /path/to/firewall.json --db /tmp/ai-guard.sqlite
PYTHONPATH=ai python3 -m ai_guard status --db /tmp/ai-guard.sqlite
PYTHONPATH=ai python3 -m ai_guard list-anomalies --db /tmp/ai-guard.sqlite
PYTHONPATH=ai python3 -m ai_guard list-incidents --db /tmp/ai-guard.sqlite
```

The service uses only local Suricata EVE JSON and firewall logs. It makes no external network calls and exposes no traffic blocking action.

Analysis includes z-score and EWMA spike detection, rare-port and rare-destination anomalies, and incident summaries with the top signature.

## OPNsense plugin

The `os-ai-guard` plugin exposes status, anomalies, incidents and administrator validation through OPNsense MVC controllers. Settings are available under **Services → AI Guard → General**.

## Tests

```sh
python3 -m unittest discover -s tests/ai -v
```

## Diagnostics and degraded mode

CLI failures return structured JSON with `status`, `command`, `error`, `error_type` and `traceback`. Plugin errors also include the return code and command.

If the database or AI service is unavailable, the plugin reports `unavailable`. The OPNsense firewall and native Suricata IDS/IPS continue to operate.
