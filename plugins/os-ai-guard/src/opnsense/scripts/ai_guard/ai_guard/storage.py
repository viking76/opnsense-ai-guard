import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS alerts (
    id TEXT PRIMARY KEY,
    timestamp TEXT NOT NULL,
    src_ip TEXT,
    dest_ip TEXT,
    src_port INTEGER,
    dest_port INTEGER,
    protocol TEXT,
    signature_id INTEGER,
    signature TEXT,
    severity INTEGER,
    action TEXT,
    file_id TEXT,
    file_pos INTEGER
);
CREATE TABLE IF NOT EXISTS anomalies (
    id TEXT PRIMARY KEY,
    alert_id TEXT,
    detected_at TEXT NOT NULL,
    type TEXT NOT NULL,
    score INTEGER NOT NULL,
    explanation TEXT NOT NULL,
    evidence TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'new'
);
CREATE TABLE IF NOT EXISTS incidents (
    id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    title TEXT NOT NULL,
    severity INTEGER NOT NULL,
    summary TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS incident_alerts (
    incident_id TEXT NOT NULL,
    alert_id TEXT NOT NULL,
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
            entity["id"],
            entity["created_at"],
            entity["updated_at"],
            entity["status"],
            entity["title"],
            entity["severity"],
            entity["summary"],
        ),
    )
    for alert_id in alert_ids:
        connection.execute(
            "INSERT OR IGNORE INTO incident_alerts (incident_id, alert_id) VALUES (?, ?)",
            (entity["id"], alert_id),
        )
    for anomaly_id in anomaly_ids:
        connection.execute(
            "INSERT OR IGNORE INTO incident_anomalies (incident_id, anomaly_id) VALUES (?, ?)",
            (entity["id"], anomaly_id),
        )


def insert_validation(connection, validation):
    connection.execute(
        """
        INSERT INTO validations
        (id, entity_type, entity_id, action, decided_by, decided_at, comment)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            validation["id"],
            validation["entity_type"],
            validation["entity_id"],
            validation["action"],
            validation["decided_by"],
            validation["decided_at"],
            validation["comment"],
        ),
    )
    if validation["entity_type"] == "anomaly":
        status = "confirmed" if validation["action"] == "confirm" else "dismissed"
        connection.execute(
            "UPDATE anomalies SET status = ? WHERE id = ?",
            (status, validation["entity_id"]),
        )
    else:
        status = "investigating" if validation["action"] == "confirm" else "closed"
        connection.execute(
            "UPDATE incidents SET status = ?, updated_at = ? WHERE id = ?",
            (status, validation["decided_at"], validation["entity_id"]),
        )
    connection.commit()


def list_anomalies(connection, status=None, limit=50):
    query = "SELECT * FROM anomalies"
    params = []
    if status:
        query += " WHERE status = ?"
        params.append(status)
    query += " ORDER BY detected_at DESC LIMIT ?"
    params.append(limit)
    return [dict(row) for row in connection.execute(query, params)]


def list_incidents(connection, status=None, limit=50):
    query = "SELECT * FROM incidents"
    params = []
    if status:
        query += " WHERE status = ?"
        params.append(status)
    query += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)
    return [dict(row) for row in connection.execute(query, params)]


def counts(connection):
    return {
        "alerts": connection.execute("SELECT COUNT(*) FROM alerts").fetchone()[0],
        "anomalies": connection.execute("SELECT COUNT(*) FROM anomalies").fetchone()[0],
        "incidents": connection.execute("SELECT COUNT(*) FROM incidents").fetchone()[0],
    }
