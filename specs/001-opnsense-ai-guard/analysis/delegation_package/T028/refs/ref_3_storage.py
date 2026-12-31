# Source: ai/ai_guard/storage.py (lines 1-50)
# Relevance: 1
# Tokens: 313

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