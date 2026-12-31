# Source: ai/ai_guard/storage.py (lines 14-63)
# Relevance: 2
# Tokens: 313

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