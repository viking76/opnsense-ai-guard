# Source: ai/ai_guard/storage.py (lines 75-124)
# Relevance: 3
# Tokens: 351

         signature_id, signature, severity, action, file_id, file_pos)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            alert["id"],
            alert["timestamp"],
            alert["src_ip"],
            alert["dest_ip"],
            alert["src_port"],
            alert["dest_port"],
            alert["protocol"],
            alert["signature_id"],
            alert["signature"],
            alert["severity"],
            alert["action"],
            alert["file_id"],
            alert["file_pos"],
        ),
    )


def insert_anomaly(connection, anomaly):
    connection.execute(
        """
        INSERT OR IGNORE INTO anomalies
        (id, alert_id, detected_at, type, score, explanation, evidence, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            anomaly["id"],
            anomaly["alert_id"],
            anomaly["detected_at"],
            anomaly["type"],
            anomaly["score"],
            anomaly["explanation"],
            anomaly["evidence"],
            anomaly["status"],
        ),
    )


def insert_incident(connection, incident, alert_ids, anomaly_ids):
    entity = incident["entity"]
    connection.execute(
        """
        INSERT OR IGNORE INTO incidents
        (id, created_at, updated_at, status, title, severity, summary)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (