# Source: ai/ai_guard/analysis.py (lines 1-45)
# Relevance: 2
# Tokens: 417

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