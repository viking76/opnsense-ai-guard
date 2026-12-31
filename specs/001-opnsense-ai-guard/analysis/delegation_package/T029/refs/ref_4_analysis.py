# Source: ai/ai_guard/analysis.py (lines 92-141)
# Relevance: 3
# Tokens: 496

                windows.append(current)
                current = [alert]
                start = timestamp
        if current:
            windows.append(current)

        for window in windows:
            if len(window) < 3:
                continue
            first = window[0]
            last = window[-1]
            signature = first["signature"] or str(signature_id)
            alert_ids = {alert["id"] for alert in window}
            incidents.append(
                {
                    "entity": {
                        "id": _identifier(
                            "INC", f"{src_ip}|{dest_ip}|{signature_id}|{first['timestamp']}"
                        ),
                        "created_at": first["timestamp"],
                        "updated_at": last["timestamp"],
                        "status": "open",
                        "title": f"Repeated {signature} from {src_ip} to {dest_ip}",
                        "severity": max(alert["severity"] or 0 for alert in window),
                        "summary": (
                            f"{len(window)} alerts for {signature} between "
                            f"{src_ip} and {dest_ip}"
                        ),
                    },
                    "alert_ids": [alert["id"] for alert in window],
                    "anomaly_ids": [
                        anomaly["id"]
                        for anomaly in anomalies
                        if anomaly["alert_id"] in alert_ids
                    ],
                }
            )
    return incidents


def analyze(connection):
    alerts = [dict(row) for row in connection.execute("SELECT * FROM alerts ORDER BY timestamp")]
    anomalies = _anomalies(alerts)
    for anomaly in anomalies:
        storage.insert_anomaly(connection, anomaly)

    incidents = _incidents(alerts, anomalies)
    for incident in incidents:
        storage.insert_incident(
            connection, incident, incident["alert_ids"], incident["anomaly_ids"]