# Reproducible benchmark

Run from the repository root:

    python -m infra_verify.benchmark --sizes 100 1000 10000 100000 --repeats 3

The deterministic scenario replaces max(1, floor(N/100)) switch endpoints with spare switch endpoints. Each replacement yields one missing and one unexpected link. Ground truth is defined by the injected faults. Precision, recall and F1 use labeled missing/unexpected link events, not devices. This is a narrow synthetic experiment, not evidence of production accuracy.

Timing uses perf_counter over comparison and report materialization only, excluding generation, parsing, storage and HTML. Median and individual timings are emitted. A separate tracemalloc pass records peak traced Python allocations during comparison; it is not total process RSS. Python and platform metadata are emitted. Results vary by host; do not compare environments without controlling hardware and software. No performance threshold is asserted by CI.
