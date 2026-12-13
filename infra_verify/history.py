"""Local immutable snapshot storage and reproducible historical comparison."""
import argparse
import hashlib
import json
import sqlite3
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from csv import Error as CSVError
from .core import read_links, compare_links, read_redfish, compare_inventory
from .redfish import read_components, compare_components
from .cluster import read_cluster, compare_cluster

READERS = {"links": read_links, "inventory": read_redfish,
           "components": read_components, "cluster": read_cluster}
COMPARATORS = {"links": compare_links, "inventory": compare_inventory,
               "components": compare_components, "cluster": compare_cluster}

def encode(kind, value):
    if kind == "links":
        value = sorted(value)
    else:
        value = [[key, item] for key, item in sorted(value.items())]
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)

def decode(kind, payload):
    data = json.loads(payload)
    if kind == "links":
        return {tuple(tuple(endpoint) for endpoint in link) for link in data}
    return {(tuple(key) if isinstance(key, list) else key): value for key, value in data}

def connect(path):
    db = sqlite3.connect(path)
    try:
        db.execute("""CREATE TABLE IF NOT EXISTS snapshots (
            id INTEGER PRIMARY KEY, kind TEXT NOT NULL, scope TEXT NOT NULL,
            label TEXT NOT NULL, created_at TEXT NOT NULL, digest TEXT NOT NULL,
            payload TEXT NOT NULL, schema_version INTEGER NOT NULL,
            UNIQUE(kind, scope, label))""")
        return db
    except Exception:
        db.close()
        raise

def save(db, kind, scope, label, source):
    if kind not in READERS or not scope.strip() or not label.strip():
        raise ValueError("Valid kind, scope and label required")
    payload = encode(kind, READERS[kind](source))
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    with db:
        cursor = db.execute("INSERT INTO snapshots(kind,scope,label,created_at,digest,payload,schema_version) VALUES(?,?,?,?,?,?,1)",
                            (kind, scope, label, datetime.now(timezone.utc).isoformat(), digest, payload))
    return cursor.lastrowid

def listing(db):
    rows = db.execute("SELECT id,kind,scope,label,created_at,digest FROM snapshots ORDER BY id")
    return [dict(zip(("id","kind","scope","label","created_at","sha256"), row)) for row in rows]

def load(db, snapshot_id):
    row = db.execute("SELECT kind,scope,digest,payload,schema_version FROM snapshots WHERE id=?", (snapshot_id,)).fetchone()
    if row is None:
        raise ValueError("Unknown snapshot ID")
    kind, scope, digest, payload, version = row
    if version != 1 or kind not in READERS:
        raise ValueError("Unsupported snapshot format")
    if hashlib.sha256(payload.encode("utf-8")).hexdigest() != digest:
        raise ValueError("Snapshot checksum mismatch")
    return kind, scope, decode(kind, payload)

def compare(db, first, second):
    kind, scope, a = load(db, first)
    other_kind, other_scope, b = load(db, second)
    if (kind, scope) != (other_kind, other_scope):
        raise ValueError("Snapshots must share kind and scope")
    return COMPARATORS[kind](a, b)

def history_main(argv):
    parser = argparse.ArgumentParser(description="Store and compare local snapshots")
    parser.add_argument("--db", required=True)
    sub = parser.add_subparsers(dest="action", required=True)
    add = sub.add_parser("save")
    add.add_argument("kind", choices=READERS)
    add.add_argument("source")
    add.add_argument("--scope", required=True)
    add.add_argument("--label", required=True)
    sub.add_parser("list")
    diff = sub.add_parser("compare")
    diff.add_argument("first", type=int)
    diff.add_argument("second", type=int)
    args = parser.parse_args(argv)
    try:
        with closing(connect(args.db)) as db:
            if args.action == "save":
                result = {"id": save(db, args.kind, args.scope, args.label, args.source)}
            elif args.action == "list":
                result = listing(db)
            else:
                result = compare(db, args.first, args.second)
            print(json.dumps(result, indent=2, sort_keys=True))
            return int(args.action == "compare" and any(result.get(k) for k in ("missing","unexpected","changed")))
    except (OSError, ValueError, sqlite3.Error, CSVError) as exc:
        print(f"infra-verify: {exc}", file=sys.stderr)
        return 2
