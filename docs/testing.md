# Testing strategy

Run all unit and regression tests with python -m unittest discover -s tests -v. CI runs Python 3.10, 3.12 and 3.13. The benchmark job on 3.12 executes synthetic link comparisons and retains JSON artifacts.

Verification covers normalization, identity collisions, missing/unexpected/changed resources, topology and dashboard output, HTML escaping, local snapshot persistence, checksums, historical scope separation, synthetic fault metrics and declarative policy evaluation.

Policy tests cover numeric boundaries, type-aware equality, missing evidence, nulls, selector behavior, all supported operators, malformed policies, HTML escaping and CLI exit codes. The documented fixture provides expected pass/fail/unknown counts. These tests do not establish full schema conformance, browser interaction correctness or live device compatibility.

For each release, record the exact commit, CI run IDs, test results and known limitations. Do not infer real-world accuracy from synthetic fixtures. Real hardware and cluster validation require separately authorized, sanitized experiments.
