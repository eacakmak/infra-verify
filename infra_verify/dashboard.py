"""Combined local HTML dashboard for topology and optional inventory drift."""
import argparse
import json
import sys
from html import escape
from pathlib import Path
from .core import read_links, compare_links, read_redfish, compare_inventory
from .redfish import read_components, compare_components
from .topology import render_topology
from .cluster import read_cluster, compare_cluster
from csv import Error as csv_error

def render_dashboard(links, inventory=None, components=None, cluster=None, policy=None, links_supplied=True):
    html = render_topology(links)
    sections = ['<section><h2>Infrastructure overview</h2>',
                '<p>Expected links: '+str(len(links["matched"])+len(links["missing"]))+
                ' | Observed links: '+str(len(links["matched"])+len(links["unexpected"]))+'</p>']
    for label, report in (("System inventory", inventory), ("Component inventory", components), ("Cluster resources", cluster)):
        if report is None:
            sections.append(f'<h3>{label}</h3><p>Not supplied</p>')
            continue
        sections.append(f'<h3>{label}</h3><p>Missing: {len(report["missing"])} | Unexpected: {len(report["unexpected"])} | Changed: {len(report["changed"])}</p>')
        sections.append('<details><summary>View differences</summary><pre>'+escape(json.dumps(report, indent=2, sort_keys=True))+'</pre></details>')
    if not links_supplied:
        sections.insert(1, '<p>Network links not supplied; empty topology is not a verification result.</p>')
    if policy is not None:
        summary = policy["summary"]
        sections.append('<h3>Policy compliance</h3><p>Pass: '+str(summary["pass"])+' | Fail: '+str(summary["fail"])+' | Unknown: '+str(summary["unknown"])+'</p>')
        sections.append('<details><summary>View policy findings</summary><pre>'+escape(json.dumps(policy, indent=2, sort_keys=True))+'</pre></details>')
    sections.append('</section>')
    return html.replace('<h1>InfraVerify topology report</h1>', '<h1>InfraVerify dashboard</h1>'+''.join(sections), 1)

def dashboard_main(argv):
    parser = argparse.ArgumentParser(description="Build a local HTML dashboard")
    parser.add_argument("expected")
    parser.add_argument("observed")
    parser.add_argument("--inventory", nargs=2, metavar=("EXPECTED", "OBSERVED"))
    parser.add_argument("--components", nargs=2, metavar=("EXPECTED", "OBSERVED"))
    parser.add_argument("--cluster", nargs=2, metavar=("EXPECTED", "OBSERVED"))
    parser.add_argument("--policy", help="Evaluate a JSON policy against observed components and cluster resources")
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    try:
        links = compare_links(read_links(args.expected), read_links(args.observed))
        inv = compare_inventory(*(read_redfish(p) for p in args.inventory)) if args.inventory else None
        comp = compare_components(*(read_components(p) for p in args.components)) if args.components else None
        cluster = compare_cluster(*(read_cluster(p) for p in args.cluster)) if args.cluster else None
        policy = None
        if args.policy:
            from .policy import evaluate
            snapshots = {}
            if args.components:
                snapshots["components"] = read_components(args.components[1])
            if args.cluster:
                snapshots["cluster"] = read_cluster(args.cluster[1])
            with Path(args.policy).open(encoding="utf-8-sig") as stream:
                policy = evaluate(json.load(stream), snapshots)
        Path(args.output).write_text(render_dashboard(links, inv, comp, cluster, policy=policy), encoding="utf-8")
        return int(bool(links["missing"] or links["unexpected"] or any(inv.values() if inv else []) or any(comp.values() if comp else []) or any(cluster.values() if cluster else []) or (policy and (policy["summary"]["fail"] or policy["summary"]["unknown"]))))
    except (OSError, ValueError, csv_error) as exc:
        print(f"infra-verify: {exc}", file=sys.stderr)
        return 2
