"""Deterministic comparison of normalized cabling and inventory snapshots."""
import csv
import json
from pathlib import Path

FIELDS = ("device", "port", "peer_device", "peer_port")

def read_links(path):
    path = Path(path)
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f)) if path.suffix.lower() == ".csv" else json.load(f)
    if not isinstance(rows, list):
        raise ValueError("Expected a list of link objects")
    links = set()
    endpoints = {}
    for row in rows:
        if not isinstance(row, dict) or any(not isinstance(row.get(k), str) or not row[k].strip() for k in FIELDS):
            raise ValueError("Each link needs four nonempty string fields: " + ", ".join(FIELDS))
        a = (row["device"].strip(), row["port"].strip())
        b = (row["peer_device"].strip(), row["peer_port"].strip())
        if a == b:
            raise ValueError("Self-link: " + repr(a))
        for x, y in ((a, b), (b, a)):
            if x in endpoints and endpoints[x] != y:
                raise ValueError("Conflicting peers for " + repr(x))
            endpoints[x] = y
        links.add(tuple(sorted((a, b))))
    return links

def compare_links(expected, observed):
    def records(links):
        return [dict(zip(FIELDS, a + b)) for a, b in sorted(links)]
    return {"matched": records(expected & observed),
            "missing": records(expected - observed),
            "unexpected": records(observed - expected)}

def read_redfish(path):
    """Read exported ComputerSystem objects, not live endpoints or collections."""
    with Path(path).open(encoding="utf-8-sig") as f:
        rows = json.load(f)
    if isinstance(rows, dict):
        rows = [rows]
    if not isinstance(rows, list):
        raise ValueError("Expected ComputerSystem object(s)")
    inventory = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("Id"), str) or not row["Id"].strip():
            raise ValueError("ComputerSystem requires a nonempty Id")
        key = row["Id"]
        if key in inventory:
            raise ValueError("Duplicate system Id: " + key)
        inventory[key] = {field: row[field] for field in ("Manufacturer", "Model", "SerialNumber", "MemorySummary", "ProcessorSummary") if field in row}
    return inventory

def compare_inventory(expected, observed):
    return {"missing": sorted(expected.keys() - observed.keys()),
            "unexpected": sorted(observed.keys() - expected.keys()),
            "changed": [{"id": k, "expected": expected[k], "observed": observed[k]}
                        for k in sorted(expected.keys() & observed.keys()) if expected[k] != observed[k]]}
