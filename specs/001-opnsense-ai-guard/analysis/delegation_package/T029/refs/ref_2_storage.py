# Source: ai/ai_guard/storage.py (lines 179-206)
# Relevance: 3
# Tokens: 230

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
