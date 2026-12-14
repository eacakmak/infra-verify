# Proposed research methodology

InfraVerify is an independent open-source experimental toolkit. This document describes proposed research directions, not completed academic research or validated thesis results.

## Research questions

1. Can normalized infrastructure snapshots and deterministic rules expose predefined deployment inconsistencies reproducibly?
2. How do comparison runtime and traced Python memory allocations vary with synthetic topology size?
3. How does incomplete evidence affect policy outcomes and the risk of false assurance?

## Experimental design

Use fictional datasets with explicit ground truth, controlled injected faults, clean baselines and missing-evidence cases. Record software version, commit SHA, Python version, platform, dataset size, rule set, repeat count and measurement boundaries. Compare predicted findings with independent expected outcomes; report false positives, false negatives and unknown results separately. Report raw results alongside summary statistics. Do not discard failed runs without recording the reason.

Existing benchmarks measure link comparison and report materialization only. Policy fixtures exercise individual scalar rules and cannot establish production compliance. Future experiments should include varied fault types, real lab captures obtained with permission, independent review of ground truth, and controlled end-to-end timing.

No proprietary or customer data is used. This project is prospective master's-level research infrastructure; no degree enrollment, institutional endorsement, publication or production adoption is implied.
