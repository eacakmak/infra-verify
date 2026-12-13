# Synthetic dataset catalog

All bundled examples are fictional; no customer or production data is used.

| Fixture | Expected comparison |
| --- | --- |
| expected.csv / observed.json | 1 matched, 1 missing, 1 unexpected link |
| generate_lab.py | 238 matched, 2 missing, 2 unexpected links; 1 missing, 1 unexpected, 1 changed system |
| lldp-neighbors.json | 2 normalized link records |
| redfish-components-expected.json / redfish-components-observed.json | 1 missing, 1 unexpected, 4 changed components |
| cluster-expected.json / cluster-observed.json | 1 missing, 1 unexpected, 2 changed resources |

Run the commands in README and the unittest suite from repository root. Identical snapshots should produce no drift. Deliberately altered snapshots should produce exit code 1. Invalid inputs should return 2 where checked by the CLI. Fixture counts are expected results, not performance benchmarks. The suite does not establish live device compatibility.
