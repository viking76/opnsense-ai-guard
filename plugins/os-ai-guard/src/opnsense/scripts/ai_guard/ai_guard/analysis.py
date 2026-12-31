import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone

from . import storage


def _identifier(prefix, value):
    digest = hashlib.sha1(value.encode("utf-8")).hexdigest()[:12].upper()
    return f"{prefix}-{digest}"


def _timestamp(value):
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return datetime.min.replace(tzinfo=timezone.utc)


def _anomalies(alerts):
    anomalies = []
    counts = Counter(alert["src_ip"] for alert in alerts if alert["src_ip"])
    if counts:
        mean = sum(counts.values()) / len(counts)
        std = (sum((count - mean) ** 2 for count in counts.values()) / len(counts)) ** 0.5
        if std > 0:
            for src_ip, count in counts.items():
                if count < 3:
                    continue
                zscore = (count - mean) / std
                if zscore <= 2:
                    continue
                alert = next(item for item in alerts if item["src_ip"] == src_ip)
                anomalies.append(
                    {
                        "id": _identifier("ANOM", f"zscore|{src_ip}"),
                        "alert_id": alert["id"],
                        "detected_at": alert["timestamp"],
                        "type": "zscore",
                        "score": min(100, max(1, round(zscore * 20))),
                        "explanation": f"Alert rate for {src_ip} exceeds the baseline",
                        "evidence": json.dumps(
                            {"src_ip": src_ip, "count": count, "mean": mean, "std": std}
                        ),
                        "status": "new",
                    }
                )

    if len(alerts) >= 5:
        port_counts = Counter(
            alert["dest_port"] for alert in alerts if alert["dest_port"] is not None
        )
        for port, count in port_counts.items():
            if count != 1:
                continue
            alert = next(item for item in alerts if item["dest_port"] == port)
            anomalies.append(
                {
                    "id": _identifier("ANOM", f"rare_port|{port}"),
                    "alert_id": alert["id"],
                    "detected_at": alert["timestamp"],
                    "type": "rare_port",
                    "score": 20,
                    "explanation": f"Destination port {port} appears only once",
                    "evidence": json.dumps({"dest_port": port, "count": count}),
                    "status": "new",
                }
            )
    return anomalies


def _incidents(alerts, anomalies):
    groups = defaultdict(list)
    for alert in alerts:
        key = (alert["src_ip"], alert["dest_ip"], alert["signature_id"])
        groups[key].append(alert)

    incidents = []
    for (src_ip, dest_ip, signature_id), group in groups.items():
        group.sort(key=lambda item: _timestamp(item["timestamp"]))
        windows = []
        current = []
        start = None
        for alert in group:
            timestamp = _timestamp(alert["timestamp"])
            if start is None or (timestamp - start).total_seconds() <= 300:
                if start is None:
                    start = timestamp
                current.append(alert)
            else:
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
        )
    connection.commit()
    return {
        "alerts": len(alerts),
        "anomalies": len(anomalies),
        "incidents": len(incidents),
    }
