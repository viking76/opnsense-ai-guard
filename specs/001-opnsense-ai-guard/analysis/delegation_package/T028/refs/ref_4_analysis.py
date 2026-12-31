# Source: ai/ai_guard/analysis.py (lines 40-89)
# Relevance: 2
# Tokens: 491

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