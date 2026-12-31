# Source: ai/ai_guard/storage.py (lines 42-91)
# Relevance: 1
# Tokens: 350

    PRIMARY KEY (incident_id, alert_id)
);
CREATE TABLE IF NOT EXISTS incident_anomalies (
    incident_id TEXT NOT NULL,
    anomaly_id TEXT NOT NULL,
    PRIMARY KEY (incident_id, anomaly_id)
);
CREATE TABLE IF NOT EXISTS validations (
    id TEXT PRIMARY KEY,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    action TEXT NOT NULL,
    decided_by TEXT NOT NULL,
    decided_at TEXT NOT NULL,
    comment TEXT
);
"""


def connect(db_path):
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.executescript(SCHEMA)
    return connection


def insert_alert(connection, alert):
    connection.execute(
        """
        INSERT OR IGNORE INTO alerts
        (id, timestamp, src_ip, dest_ip, src_port, dest_port, protocol,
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