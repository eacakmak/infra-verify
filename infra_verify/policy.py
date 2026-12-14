"""Declarative, offline policy evaluation without executing policy code."""
import argparse
import json
import math
import sys
from html import escape
from pathlib import Path
from .redfish import read_components, FIELDS
from .cluster import read_cluster

CLUSTER_FIELDS = {
    "Node": {"unschedulable", "providerID", "architecture", "operatingSystem", "kubeletVersion"},
    "BareMetalHost": {"online", "bootMACAddress", "bootMode", "provisioningState", "operationalStatus"},
}
OPERATORS = {"eq", "ne", "gte", "lte", "in", "exists"}
SEVERITIES = {"critical", "warning", "info"}
READERS = {"components": read_components, "cluster": read_cluster}

def scalar(value):
    return type(value) in (str, bool, int, type(None)) or (type(value) is float and math.isfinite(value))

def number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))

def same(a, b):
    return (number(a) and number(b) and a == b) or (type(a) is type(b) and a == b)

def validate_policy(document):
    if not isinstance(document, dict) or type(document.get("version")) is not int or document["version"] != 1:
        raise ValueError("Policy requires version 1")
    rules = document.get("rules")
    if not isinstance(rules, list) or not rules:
        raise ValueError("Policy must contain a nonempty rules list")
    ids = set()
    for rule in rules:
        if not isinstance(rule, dict):
            raise ValueError("Rule must be an object")
        if set(rule) - {"id", "source", "kind", "field", "operator", "value", "severity", "scope", "resource_id"}:
            raise ValueError("Unknown rule property")
        rid = rule.get("id")
        if not isinstance(rid, str) or not rid.strip() or rid in ids:
            raise ValueError("Rule IDs must be unique nonempty strings")
        ids.add(rid)
        source, kind, field = (rule.get(k) for k in ("source","kind","field"))
        if not all(isinstance(x, str) for x in (source, kind, field)):
            raise ValueError("source, kind and field must be strings")
        allowed = FIELDS if source == "components" else CLUSTER_FIELDS if source == "cluster" else {}
        if kind not in allowed or field not in allowed[kind]:
            raise ValueError("Unsupported source, kind or normalized field: " + rid)
        op, severity = rule.get("operator"), rule.get("severity")
        if not isinstance(op, str) or op not in OPERATORS or not isinstance(severity, str) or severity not in SEVERITIES:
            raise ValueError("Unsupported operator or severity: " + rid)
        for key in ("scope", "resource_id"):
            if key in rule and (not isinstance(rule[key], str) or (key == "resource_id" and not rule[key].strip())):
                raise ValueError("Invalid selector: " + rid)
        val = rule.get("value")
        if op == "exists":
            if "value" in rule:
                raise ValueError("exists does not accept a value")
        elif "value" not in rule:
            raise ValueError("Rule requires value: " + rid)
        elif op in ("gte","lte") and not number(val):
            raise ValueError("Numeric operator requires a finite number")
        elif op == "in" and (not isinstance(val,list) or not val or not all(scalar(v) for v in val)):
            raise ValueError("in requires a nonempty scalar array")
        elif op in ("eq","ne") and not scalar(val):
            raise ValueError("Expected finite scalar value")
    return rules

def evaluate_value(rule, fields):
    field, op = rule["field"], rule["operator"]
    if field not in fields:
        return "unknown", "field_missing", None
    actual = fields[field]
    if not scalar(actual):
        return "unknown", "invalid_observed_type", None
    if op == "exists":
        return ("pass", "field_present", actual) if actual is not None else ("unknown", "null_value", actual)
    expected = rule["value"]
    if actual is None and expected is not None:
        return "unknown", "null_value", actual
    if op in ("gte","lte"):
        if not number(actual):
            return "unknown", "not_numeric", actual
        passed = actual >= expected if op == "gte" else actual <= expected
    elif op == "in":
        passed = any(same(actual, x) for x in expected)
    else:
        passed = same(actual, expected)
        if op == "ne":
            passed = not passed
    return ("pass" if passed else "fail"), ("condition_met" if passed else "condition_not_met"), actual

def evaluate(document, snapshots):
    rules = validate_policy(document)
    findings = []
    for rule in rules:
        source, kind = rule["source"], rule["kind"]
        base = {"rule_id":rule["id"], "source":source, "kind":kind, "field":rule["field"],
                "operator":rule["operator"], "severity":rule["severity"]}
        if "value" in rule:
            base["expected"] = rule["value"]
        matched = []
        for key, fields in sorted(snapshots.get(source, {}).items()):
            scope, resource_kind, rid = key if source == "components" else (key[1],key[0],key[2])
            if resource_kind == kind and ("scope" not in rule or scope == rule["scope"]) and ("resource_id" not in rule or rid == rule["resource_id"]):
                matched.append((scope, rid, fields))
        if not matched:
            reason = "snapshot_not_supplied" if source not in snapshots else "no_matching_resource"
            findings.append({**base,"status":"unknown","reason":reason})
        for scope, rid, fields in matched:
            status, reason, actual = evaluate_value(rule, fields)
            findings.append({**base,"scope":scope,"resource_id":rid,"status":status,"reason":reason,"actual":actual})
    counts = {s:sum(f["status"] == s for f in findings) for s in ("pass","fail","unknown")}
    by_severity = {s:sum(f["severity"] == s and f["status"] == "fail" for f in findings)
                   for s in ("critical","warning","info")}
    return {"policy_version":1,"summary":counts,"failures_by_severity":by_severity,"findings":findings}

def render_html(report):
    summary = report["summary"]
    rows = []
    for f in report["findings"]:
        values = [f.get(k,"") for k in ("rule_id","source","kind","scope","resource_id","field","operator","expected","actual","severity","status","reason")]
        rows.append("<tr>"+"".join("<td>"+escape(json.dumps(v,ensure_ascii=False) if not isinstance(v,str) else v)+"</td>" for v in values)+"</tr>")
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><title>InfraVerify policy report</title>'
            '<style>body{font:16px system-ui;margin:2rem}table{border-collapse:collapse}td,th{padding:.5rem;border:1px solid #ccc;text-align:left}</style>'
            '<h1>Infrastructure policy report</h1><p>'+escape(json.dumps(summary))+'</p><table><thead><tr>'+
            ''.join("<th>"+x+"</th>" for x in ("Rule","Source","Kind","Scope","Resource","Field","Operator","Expected","Actual","Severity","Status","Reason"))+
            '</tr></thead><tbody>'+''.join(rows)+'</tbody></table></html>')

def policy_main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("policy")
    parser.add_argument("--components")
    parser.add_argument("--cluster")
    parser.add_argument("--format", choices=("json","html"), default="json")
    parser.add_argument("--output")
    args = parser.parse_args(argv)
    try:
        with Path(args.policy).open(encoding="utf-8-sig") as f:
            document = json.load(f)
        snapshots = {kind:reader(getattr(args,kind)) for kind,reader in READERS.items() if getattr(args,kind)}
        report = evaluate(document,snapshots)
        output = render_html(report) if args.format == "html" else json.dumps(report,indent=2,sort_keys=True,allow_nan=False)
        if args.output:
            Path(args.output).write_text(output+"\n",encoding="utf-8")
        else:
            print(output)
        return int(bool(report["summary"]["fail"] or report["summary"]["unknown"]))
    except (OSError,ValueError) as exc:
        print(f"infra-verify: {exc}",file=sys.stderr)
        return 2
