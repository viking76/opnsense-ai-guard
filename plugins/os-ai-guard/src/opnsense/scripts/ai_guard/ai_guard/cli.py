import argparse
import json
import traceback
import uuid
from datetime import datetime, timezone
from pathlib import Path

from . import analysis, storage

DEFAULT_DB = "/var/db/opnsense-ai-guard.sqlite"


def _ingest(connection, eve_path):
    inserted = 0
    with open(eve_path, encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if "alert" not in record:
                continue
            alert_data = record["alert"]
            alert = {
                "id": record.get("event_id") or f"{Path(eve_path).name}:{line_number}",
                "timestamp": record.get("timestamp", ""),
                "src_ip": record.get("src_ip", ""),
                "dest_ip": record.get("dest_ip", ""),
                "src_port": record.get("src_port"),
                "dest_port": record.get("dest_port"),
                "protocol": record.get("proto", ""),
                "signature_id": alert_data.get("signature_id"),
                "signature": alert_data.get("signature", ""),
                "severity": alert_data.get("severity", 0),
                "action": alert_data.get("action", ""),
                "file_id": Path(eve_path).name,
                "file_pos": line_number,
            }
            storage.insert_alert(connection, alert)
            inserted += 1
    connection.commit()
    return inserted


def _ingest_firewall(connection, log_path):
    inserted = 0
    with open(log_path, encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if "src_ip" not in record:
                continue
            alert = {
                "id": record.get("id") or f"{Path(log_path).name}:{line_number}",
                "timestamp": record.get("timestamp", ""),
                "src_ip": record["src_ip"],
                "dest_ip": record.get("dest_ip", ""),
                "src_port": record.get("src_port"),
                "dest_port": record.get("dest_port"),
                "protocol": record.get("protocol", ""),
                "signature_id": 0,
                "signature": "firewall",
                "severity": record.get("severity", 1),
                "action": record.get("action", ""),
                "file_id": Path(log_path).name,
                "file_pos": line_number,
            }
            storage.insert_alert(connection, alert)
            inserted += 1
    connection.commit()
    return inserted


def _process(args):
    connection = storage.connect(args.db)
    inserted = _ingest(connection, args.eve)
    if getattr(args, "firewall_log", None):
        inserted += _ingest_firewall(connection, args.firewall_log)
    result = analysis.analyze(connection)
    result["ingested"] = inserted
    print(json.dumps(result))
    return 0


def _ingest_command(args):
    connection = storage.connect(args.db)
    inserted = _ingest(connection, args.eve)
    print(json.dumps({"ingested": inserted}))
    return 0


def _ingest_firewall_command(args):
    connection = storage.connect(args.db)
    inserted = _ingest_firewall(connection, args.log)
    print(json.dumps({"ingested": inserted}))
    return 0


def _analyze(args):
    connection = storage.connect(args.db)
    print(json.dumps(analysis.analyze(connection)))
    return 0


def _status(args):
    if not Path(args.db).exists():
        print(json.dumps({"status": "unavailable"}))
        return 0
    connection = storage.connect(args.db)
    print(json.dumps({"status": "ok", **storage.counts(connection)}))
    return 0


def _list_anomalies(args):
    if args.limit < 1:
        raise ValueError("limit must be greater than zero")
    if not Path(args.db).exists():
        print("[]")
        return 0
    connection = storage.connect(args.db)
    print(json.dumps(storage.list_anomalies(connection, args.status, args.limit)))
    return 0


def _list_incidents(args):
    if args.limit < 1:
        raise ValueError("limit must be greater than zero")
    if not Path(args.db).exists():
        print("[]")
        return 0
    connection = storage.connect(args.db)
    print(json.dumps(storage.list_incidents(connection, args.status, args.limit)))
    return 0


def _validate(args):
    connection = storage.connect(args.db)
    if args.entity_type == "anomaly":
        entity = connection.execute(
            "SELECT 1 FROM anomalies WHERE id = ?", (args.entity_id,)
        ).fetchone()
    else:
        entity = connection.execute(
            "SELECT 1 FROM incidents WHERE id = ?", (args.entity_id,)
        ).fetchone()
    if entity is None:
        raise ValueError(f"{args.entity_type} '{args.entity_id}' not found")
    validation = {
        "id": f"VAL-{uuid.uuid4().hex[:12].upper()}",
        "entity_type": args.entity_type,
        "entity_id": args.entity_id,
        "action": args.action,
        "decided_by": args.decided_by,
        "decided_at": datetime.now(timezone.utc).isoformat(),
        "comment": args.comment,
    }
    storage.insert_validation(connection, validation)
    print(json.dumps(validation))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ai-guard")
    subparsers = parser.add_subparsers(dest="command", required=True)

    process = subparsers.add_parser("process")
    process.add_argument("--eve", required=True)
    process.add_argument("--firewall-log")
    process.add_argument("--db", default=DEFAULT_DB)
    process.set_defaults(func=_process)

    ingest = subparsers.add_parser("ingest")
    ingest.add_argument("--eve", required=True)
    ingest.add_argument("--db", default=DEFAULT_DB)
    ingest.set_defaults(func=_ingest_command)

    ingest_firewall = subparsers.add_parser("ingest-firewall")
    ingest_firewall.add_argument("--log", required=True)
    ingest_firewall.add_argument("--db", default=DEFAULT_DB)
    ingest_firewall.set_defaults(func=_ingest_firewall_command)

    analyze = subparsers.add_parser("analyze")
    analyze.add_argument("--db", default=DEFAULT_DB)
    analyze.set_defaults(func=_analyze)

    status = subparsers.add_parser("status")
    status.add_argument("--db", default=DEFAULT_DB)
    status.set_defaults(func=_status)

    anomalies = subparsers.add_parser("list-anomalies")
    anomalies.add_argument("--db", default=DEFAULT_DB)
    anomalies.add_argument("--status")
    anomalies.add_argument("--limit", type=int, default=50)
    anomalies.set_defaults(func=_list_anomalies)

    incidents = subparsers.add_parser("list-incidents")
    incidents.add_argument("--db", default=DEFAULT_DB)
    incidents.add_argument("--status")
    incidents.add_argument("--limit", type=int, default=50)
    incidents.set_defaults(func=_list_incidents)

    validate = subparsers.add_parser("validate")
    validate.add_argument("--db", default=DEFAULT_DB)
    validate.add_argument("--entity-type", choices=["anomaly", "incident"], required=True)
    validate.add_argument("--entity-id", required=True)
    validate.add_argument("--action", choices=["confirm", "dismiss"], required=True)
    validate.add_argument("--decided-by", default="admin")
    validate.add_argument("--comment", default="")
    validate.set_defaults(func=_validate)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except Exception as error:
        print(
            json.dumps(
                {
                    "status": "error",
                    "command": args.command,
                    "error": str(error),
                    "error_type": type(error).__name__,
                    "traceback": traceback.format_exc(),
                }
            )
        )
        return 1
