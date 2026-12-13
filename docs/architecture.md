# Architecture

InfraVerify uses local files, pure comparison functions and report renderers. No adapter contacts a device or cluster.

| Layer | Modules | Responsibility |
| --- | --- | --- |
| Inputs | core, lldp, redfish, cluster | Parse and normalize selected fields |
| Comparison | core, redfish, cluster | Compare identity sets and values |
| Presentation | topology, dashboard | Render escaped local HTML |
| Entry point | __main__ | CLI dispatch and exit status |

Inputs are assumed to describe the same infrastructure and use consistent identity labels. Missing, unexpected and changed results represent snapshot differences, not proof of service health or deployment compliance. A link is an undirected endpoint pair. Component identity includes system, type and ID; cluster identity includes resource kind, namespace and name. Real exports and reports can contain confidential identifiers and should remain local. Synthetic fixtures provide controlled ground truth, not evidence of production compatibility.

Exit codes: 0 no detected drift, 1 detected drift, 2 rejected input or I/O failure. CLI usage errors also return 2.
