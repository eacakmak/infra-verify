"""Offline comparison of explicitly scoped Redfish resource exports."""
import json
from pathlib import Path

FIELDS = {
    "ComputerSystem": ("Manufacturer", "Model", "SerialNumber", "BiosVersion"),
    "Processor": ("Model", "TotalCores", "TotalThreads"),
    "Memory": ("CapacityMiB", "MemoryDeviceType", "OperatingSpeedMhz"),
    "Drive": ("Model", "CapacityBytes", "Protocol", "Revision"),
    "EthernetInterface": ("MACAddress", "SpeedMbps", "MTUSize"),
    "SoftwareInventory": ("Name", "Version"),
}

def normalize_components(document):
    if not isinstance(document, list):
        raise ValueError("Expected a list of component envelopes")
    result = {}
    for entry in document:
        if not isinstance(entry, dict):
            raise ValueError("Invalid component envelope")
        system, kind, resource = (entry.get(k) for k in ("system", "type", "resource"))
        if not isinstance(system, str) or not system.strip():
            raise ValueError("Missing system label")
        if not isinstance(kind, str) or kind not in FIELDS:
            raise ValueError("Unsupported component type")
        if not isinstance(resource, dict) or not isinstance(resource.get("Id"), str) or not resource["Id"].strip():
            raise ValueError("Missing resource Id")
        key = (system.strip(), kind, resource["Id"].strip())
        if key in result:
            raise ValueError("Duplicate component")
        fields = {k: resource[k] for k in FIELDS[kind] if k in resource}
        if any(type(v) not in (str, int, float, bool, type(None)) for v in fields.values()):
            raise ValueError("Expected scalar configuration fields")
        result[key] = fields
    return result

def read_components(path):
    with Path(path).open(encoding="utf-8-sig") as stream:
        return normalize_components(json.load(stream))

def compare_components(expected, observed):
    def identity(key):
        return dict(zip(("system", "type", "id"), key))
    changed = []
    for key in sorted(expected.keys() & observed.keys()):
        a, b = expected[key], observed[key]
        fields = [{"field": f, "expected_present": f in a, "observed_present": f in b,
                   "expected": a.get(f), "observed": b.get(f)}
                  for f in sorted(a.keys() | b.keys())
                  if f not in a or f not in b or a[f] != b[f] or type(a[f]) is not type(b[f])]
        if fields:
            changed.append({**identity(key), "fields": fields})
    return {"missing": [identity(k) for k in sorted(expected.keys() - observed.keys())],
            "unexpected": [identity(k) for k in sorted(observed.keys() - expected.keys())],
            "changed": changed}
