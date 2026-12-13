"""Command-line interface; no network access."""
import argparse
import json
import sys
from html import escape
from pathlib import Path
from .core import read_links, compare_links, read_redfish, compare_inventory

def main(argv=None):
    parser = argparse.ArgumentParser(description="Compare offline infrastructure snapshots")
    parser.add_argument("kind", choices=["links", "inventory"])
    parser.add_argument("expected")
    parser.add_argument("observed")
    parser.add_argument("--format", choices=["json", "html"], default="json")
    parser.add_argument("--output", help="Write report to a file")
    args = parser.parse_args(argv)
    try:
        if args.kind == "links":
            report = compare_links(read_links(args.expected), read_links(args.observed))
            drift = bool(report["missing"] or report["unexpected"])
        else:
            report = compare_inventory(read_redfish(args.expected), read_redfish(args.observed))
            drift = any(report.values())
        result = json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True)
        if args.format == "html":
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
