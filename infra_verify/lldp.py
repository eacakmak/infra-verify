"""Normalize offline lldpcli JSON exports using interface and remote port IDs."""
import json
from pathlib import Path

def _mapping(value, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    return value

def _string(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a nonempty string")
    return value.strip()

def parse_lldp(document, local_device):
    """Support the named-interface lldpcli JSON layout; reject ambiguous neighbors."""
    local_device = _string(local_device, "local device")
    root = _mapping(document, "document")
    interfaces = _mapping(_mapping(root.get("lldp"), "lldp").get("interface"), "interface")
    rows = []
    for local_port, raw in sorted(interfaces.items()):
        local_port = _string(local_port, "local port")
        neighbors = raw if isinstance(raw, list) else [raw]
        for neighbor in neighbors:
            neighbor = _mapping(neighbor, "neighbor")
            chassis = _mapping(neighbor.get("chassis"), "chassis")
            if len(chassis) != 1:
                raise ValueError("Expected one named remote chassis per neighbor")
            remote, details = next(iter(chassis.items()))
            _mapping(details, "chassis details")
            remote = _string(remote, "remote chassis name")
            port = _mapping(neighbor.get("port"), "remote port")
            identifier = _mapping(port.get("id"), "remote port ID")
            remote_port = _string(identifier.get("value"), "remote port ID value")
            rows.append({"device": local_device, "port": local_port,
                         "peer_device": remote, "peer_port": remote_port})
    return rows

def read_lldp(path, local_device):
    with Path(path).open(encoding="utf-8-sig") as stream:
        return parse_lldp(json.load(stream), local_device)
