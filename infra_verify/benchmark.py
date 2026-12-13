"""Reproducible synthetic link experiments with independently specified fault labels."""
import argparse
import json
import platform
import statistics
import time
import tracemalloc
import sys
from .core import compare_links

def scenario(size):
    if type(size) is not int or size < 2:
        raise ValueError("size must be an integer >= 2")
    expected = {((f"node-{i:08d}", "eth0"), (f"switch-{i//48:08d}", str(i%48))) for i in range(size)}
    count = max(1, size//100)
    missing = {((f"node-{i:08d}", "eth0"), (f"switch-{i//48:08d}", str(i%48))) for i in range(count)}
    unexpected = {((f"node-{i:08d}", "eth0"), ("switch-spare", str(i))) for i in range(count)}
    observed = (expected - missing) | unexpected
    return expected, observed, missing, unexpected

def metrics(report, missing, unexpected):
    def records(rows):
        return {tuple(sorted(((r["device"],r["port"]),(r["peer_device"],r["peer_port"])))) for r in rows}
    predicted = {("missing", x) for x in records(report["missing"])} | {("unexpected", x) for x in records(report["unexpected"])}
    truth = {("missing", x) for x in missing} | {("unexpected", x) for x in unexpected}
    tp, fp, fn = len(predicted & truth), len(predicted-truth), len(truth-predicted)
    precision = tp/(tp+fp) if tp+fp else 0.0
    recall = tp/(tp+fn) if tp+fn else 0.0
    return {"tp":tp,"fp":fp,"fn":fn,"precision":precision,"recall":recall,
            "f1":2*precision*recall/(precision+recall) if precision+recall else 0.0}

def run(size, repeats=3):
    if repeats < 1:
        raise ValueError("repeats must be positive")
    expected, observed, missing, unexpected = scenario(size)
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        report = compare_links(expected, observed)
        times.append(time.perf_counter()-start)
        del report
    tracemalloc.start()
    try:
        report = compare_links(expected, observed)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return {"links":size,"repeats":repeats,"seconds":times,
            "median_seconds":statistics.median(times),"peak_traced_bytes":peak,
            "matched":len(report["matched"]), "missing":len(report["missing"]),
            "unexpected":len(report["unexpected"]), **metrics(report,missing,unexpected)}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", nargs="+", type=int, default=[100,1000,10000,100000])
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args(argv)
    try:
        print(json.dumps({"python":platform.python_version(),"platform":platform.platform(),
                          "results":[run(s,args.repeats) for s in args.sizes]},indent=2))
        return 0
    except ValueError as exc:
        print(str(exc),file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
