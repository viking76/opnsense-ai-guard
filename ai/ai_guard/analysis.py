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


def _ewma_anomalies(alerts):
    buckets = defaultdict(Counter)
    first_alerts = {}
    for alert in alerts:
        src_ip = alert["src_ip"]
        if not src_ip:
            continue
        try:
            timestamp = datetime.fromisoformat(alert["timestamp"].replace("Z", "+00:00"))
        except (AttributeError, ValueError):
            continue
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        minute = int(timestamp.timestamp() // 60)
        buckets[src_ip][minute] += 1
        first_alerts.setdefault((src_ip, minute), alert)

    anomalies = []
    alpha = 0.3
    for src_ip, counter in buckets.items():
        first_minute = min(counter)
        last_minute = max(counter)
        if last_minute - first_minute > 10080:
            continue
        ewma = None
        for minute in range(first_minute, last_minute + 1):
            count = counter.get(minute, 0)
            if ewma is not None and count >= 3 and ewma > 0 and count >= ewma * 2:
                alert = first_alerts[(src_ip, minute)]
                anomalies.append(
                    {
                        "id": _identifier("ANOM", f"ewma|{src_ip}|{minute}"),
                        "alert_id": alert["id"],
                        "detected_at": alert["timestamp"],
                        "type": "ewma",
                        "score": min(100, max(1, round((count / ewma) * 20))),
                        "explanation": f"Alert rate for {src_ip} spikes above its EWMA baseline",
                        "evidence": json.dumps(
                            {"src_ip": src_ip, "minute": minute, "count": count, "ewma": ewma}
                        ),
                        "status": "new",
                    }
                )
            ewma = float(count) if ewma is None else alpha * count + (1 - alpha) * ewma
    return anomalies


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

    anomalies.extend(_ewma_anomalies(alerts))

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
        destination_counts = Counter(
            alert["dest_ip"] for alert in alerts if alert["dest_ip"]
        )
        for dest_ip, count in destination_counts.items():
            if count != 1:
                continue
            alert = next(item for item in alerts if item["dest_ip"] == dest_ip)
            anomalies.append(
                {
                    "id": _identifier("ANOM", f"rare_destination|{dest_ip}"),
                    "alert_id": alert["id"],
                    "detected_at": alert["timestamp"],
                    "type": "rare_destination",
                    "score": 20,
                    "explanation": f"Destination {dest_ip} appears only once",
                    "evidence": json.dumps({"dest_ip": dest_ip, "count": count}),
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
            signature_counts = Counter(
                alert["signature"] or str(alert["signature_id"]) for alert in window
            )
            top_signature, top_count = signature_counts.most_common(1)[0]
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
                            f"{len(window)} alerts; top signature '{top_signature}' "
                            f"({top_count}) between {src_ip} and {dest_ip}"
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
