"""Offline Kubernetes Node and OpenShift BareMetalHost snapshot comparison."""
import json
from pathlib import Path

def mapping(value, label):
    if not isinstance(value, dict):
        raise ValueError(label + " must be an object")
    return value

def normalize(document):
    root = mapping(document, "snapshot")
    items = root.get("items") if "items" in root else [root]
    if not isinstance(items, list):
        raise ValueError("items must be an array")
    result = {}
    for raw in items:
        obj = mapping(raw, "resource")
        kind = obj.get("kind")
        if kind not in ("Node", "BareMetalHost"):
            raise ValueError("Unsupported resource kind")
        meta = mapping(obj.get("metadata"), "metadata")
        name = meta.get("name")
        namespace = meta.get("namespace", "")
        if not isinstance(name, str) or not name.strip() or not isinstance(namespace, str):
            raise ValueError("Invalid resource identity")
        if kind == "Node":
            namespace = ""
        elif not namespace.strip():
            raise ValueError("BareMetalHost requires namespace")
        key = (kind, namespace, name)
        if key in result:
            raise ValueError("Duplicate resource identity")
        spec = mapping(obj.get("spec", {}), "spec")
        status = mapping(obj.get("status", {}), "status")
        fields = {}
        if kind == "Node":
            for field in ("unschedulable", "providerID"):
                if field in spec:
                    fields[field] = spec[field]
            for field in ("capacity", "allocatable"):
                if field in status:
                    fields[field] = mapping(status[field], field)
            info = mapping(status.get("nodeInfo", {}), "nodeInfo")
            for field in ("architecture", "operatingSystem", "kubeletVersion"):
                if field in info:
                    fields[field] = info[field]
        else:
            for field in ("online", "bootMACAddress", "bootMode"):
                if field in spec:
                    fields[field] = spec[field]
            provisioning = mapping(status.get("provisioning", {}), "provisioning")
            if "state" in provisioning:
                fields["provisioningState"] = provisioning["state"]
            if "operationalStatus" in status:
                fields["operationalStatus"] = status["operationalStatus"]
        result[key] = fields
    return result

def read_cluster(path):
    with Path(path).open(encoding="utf-8-sig") as stream:
        return normalize(json.load(stream))

def compare_cluster(expected, observed):
    def identity(key):
        return dict(zip(("kind", "namespace", "name"), key))
    return {"missing": [identity(k) for k in sorted(expected.keys()-observed.keys())],
            "unexpected": [identity(k) for k in sorted(observed.keys()-expected.keys())],
            "changed": [{**identity(k), "expected": expected[k], "observed": observed[k]}
                        for k in sorted(expected.keys() & observed.keys()) if expected[k] != observed[k]]}
