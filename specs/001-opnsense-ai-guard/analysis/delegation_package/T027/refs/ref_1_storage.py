# Source: ai/ai_guard/storage.py (lines 159-206)
# Relevance: 2
# Tokens: 411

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
