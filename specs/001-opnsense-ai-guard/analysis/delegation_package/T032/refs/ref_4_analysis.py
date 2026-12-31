# Source: ai/ai_guard/analysis.py (lines 14-63)
# Relevance: 3
# Tokens: 515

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