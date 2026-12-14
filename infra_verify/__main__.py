"""Command-line interface; no network access."""
import argparse
import json
import sys
from html import escape
from pathlib import Path
from .core import read_links, compare_links, read_redfish, compare_inventory

def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if argv and argv[0] == "workbench":
        from .workbench import workbench_main
        return workbench_main(argv[1:])
    if argv and argv[0] == "policy":
        from .policy import policy_main
        return policy_main(argv[1:])
    if argv and argv[0] == "history":
        from .history import history_main
        return history_main(argv[1:])
    if argv and argv[0] == "dashboard":
        from .dashboard import dashboard_main
        return dashboard_main(argv[1:])
    if argv and argv[0] == "lldp":
        from .lldp import read_lldp
        converter = argparse.ArgumentParser(description="Normalize an offline lldpcli JSON export")
        converter.add_argument("lldp", metavar="input")
        converter.add_argument("--local-device", required=True)
        converter.add_argument("--output")
        args = converter.parse_args(argv[1:])
        try:
            result = json.dumps(read_lldp(args.lldp, args.local_device), indent=2, sort_keys=True)
            if args.output:
                Path(args.output).write_text(result + "\n", encoding="utf-8")
            else:
                print(result)
            return 0
        except (OSError, ValueError) as exc:
            print(f"infra-verify: {exc}", file=sys.stderr)
            return 2
    parser = argparse.ArgumentParser(description="Compare offline infrastructure snapshots (use lldp --help for conversion)")
    parser.add_argument("kind", choices=["links", "inventory", "components", "cluster"])
    parser.add_argument("expected")
    parser.add_argument("observed")
    parser.add_argument("--format", choices=["json", "html", "topology"], default="json")
    parser.add_argument("--output", help="Write report to a file")
    args = parser.parse_args(argv)
    try:
        if args.kind == "links":
            report = compare_links(read_links(args.expected), read_links(args.observed))
            drift = bool(report["missing"] or report["unexpected"])
        elif args.kind == "cluster":
            from .cluster import read_cluster, compare_cluster
            report = compare_cluster(read_cluster(args.expected), read_cluster(args.observed))
            drift = any(report.values())
        elif args.kind == "components":
            from .redfish import read_components, compare_components
            report = compare_components(read_components(args.expected), read_components(args.observed))
            drift = any(report.values())
        else:
            report = compare_inventory(read_redfish(args.expected), read_redfish(args.observed))
            drift = any(report.values())
        result = json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True)
        if args.format == "topology":
            if args.kind != "links":
                raise ValueError("Topology format requires links comparison")
            from .topology import render_topology
            result = render_topology(report)
        elif args.format == "html":
            result = '<!doctype html><html lang="en"><meta charset="utf-8"><title>InfraVerify report</title><h1>InfraVerify report</h1><pre>' + escape(result) + '</pre></html>'
        if args.output:
            Path(args.output).write_text(result + "\n", encoding="utf-8")
        else:
            print(result)
        return 1 if drift else 0
    except (OSError, ValueError, csv_error) as exc:
        print(f"infra-verify: {exc}", file=sys.stderr)
        return 2

from csv import Error as csv_error

if __name__ == "__main__":
    sys.exit(main())
