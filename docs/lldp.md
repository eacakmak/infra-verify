# LLDP adapter validation

## Scope
Offline named-interface JSON exports only. The local device label is provided explicitly. Remote chassis names and advertised port IDs must match the expected topology naming convention. No automatic alias resolution, live capture or vendor compatibility claim is made.

## Reproduction
Run from repository root:

    python -m unittest discover -s tests -v
    python -m infra_verify lldp examples/lldp-neighbors.json --local-device node-a --output links.json

The synthetic fixture should produce two link records (eth0 to switch-a/port1 and eth1 to switch-b/port2). Unit tests cover this mapping, empty snapshots, malformed layouts, conflicting neighbors rejected by the topology validator, and CLI output.

## Evidence and limitations
CI runs the suite on Python 3.10, 3.12 and 3.13. Review the actual workflow results for the tested commit before claiming success. The fixture is constructed for the supported layout; real lab captures and alternative JSON layouts remain future validation work. Do not submit production data.
