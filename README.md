# InfraVerify

Current development version: **0.7.0**. The prematurely published v0.6.0 tag contains v0.5.0 code; use v0.6.1 for the policy engine. See [changelog](CHANGELOG.md) for changes.

Offline, vendor-neutral infrastructure verification toolkit. Early-stage independent open-source project inspired by practical infrastructure validation and automation experience. This is a new public implementation, not an established production product.

## Research Motivation & Long-Term Vision

InfraVerify originated from practical engineering experience in cloud infrastructure, bare-metal deployments, physical network topology validation, and infrastructure automation.

Beyond its immediate engineering applications, the project is intended to serve as an open-source foundation for prospective master's-level research in Computer Engineering.

The proposed research direction focuses on:

- Deterministic infrastructure verification
- Automated validation of data center deployment workflows
- Physical and logical network topology consistency
- Infrastructure drift detection
- Reproducible validation methodologies
- Vendor-neutral infrastructure automation

The long-term vision is to develop a research-driven, community-oriented toolkit that bridges academic research and real-world infrastructure engineering challenges.

The project aims to remain openly accessible, with reproducible experiments, transparent validation methods, comprehensive testing, and opportunities for community contributions.

## Quick start

Requires Python 3.10+. No runtime dependencies.

```sh
python -m infra_verify links examples/expected.csv examples/observed.json
python -m infra_verify inventory examples/inventory-expected.json examples/inventory-observed.json
python -m infra_verify links examples/expected.csv examples/observed.json --format html --output report.html
python -m unittest discover -s tests -v
```

The synthetic examples deliberately contain drift. Exit codes: 0 = no drift, 1 = drift, 2 = invalid input or I/O error.

## Inputs and scope

Links accept CSV or a JSON array with `device`, `port`, `peer_device`, `peer_port` fields. Links are undirected; reverse observations deduplicate. Labels are case-sensitive. Conflicting endpoint assignments are rejected. Convert supported offline lldpcli JSON exports using the LLDP adapter below; other vendor formats are planned.

Inventory accepts an exported Redfish ComputerSystem object or array, keyed by unique `Id`. It compares selected manufacturer, model, serial, processor and memory fields; IDs must be aligned across snapshots. It does not contact BMCs, discover systems or resolve collections. Missing fields are not independently validated.

Reports may contain sensitive data: keep real exports and reports local. Examples are synthetic. No proprietary source or customer data was used in this implementation. Code was AI-assisted and is subject to maintainer review. No production validation or adoption is claimed.

See [roadmap](ROADMAP.md), [contributing](CONTRIBUTING.md) and [security](SECURITY.md). Apache-2.0 licensed.

## Reproducible synthetic lab

Generate a fictional two-site topology with 8 racks, 48 servers, 16 ToR switches, 4 spine switches and 240 expected links. No real infrastructure identifiers are used.

```sh
python examples/generate_lab.py lab-output
python -m infra_verify links lab-output/expected.csv lab-output/observed.json
python -m infra_verify inventory lab-output/inventory-expected.json lab-output/inventory-observed.json
```

Expected link result: 238 matched, 2 missing, 2 unexpected. Inventory: 1 missing, 1 unexpected, 1 changed. Both commands intentionally exit 1. A reversed observation is included to verify direction-independent matching. This is a fictional test fixture, not a production benchmark.

## Offline LLDP adapter

```sh
python -m infra_verify lldp examples/lldp-neighbors.json --local-device node-a --output links.json
```

The adapter supports the named-interface layout of `lldpcli -f json show neighbors`. It uses the supplied local device name, remote chassis name and advertised port ID; align these labels with the expected topology before comparison. It does not execute lldpcli, collect live neighbors or resolve alternate chassis/port IDs. Unsupported layouts fail explicitly. The bundled example is synthetic and not a captured device output. See [adapter validation](docs/lldp.md).

## Offline Redfish component comparison

```sh
python -m infra_verify components examples/redfish-components-expected.json examples/redfish-components-observed.json
```

Compare scoped BIOS, processor, memory, drive, NIC and firmware fields from exported resource objects. Reports distinguish missing resources, unexpected resources and changed fields. See [input contract and validation](docs/redfish.md). No live BMC access or collection traversal.

## Offline interactive topology report

```sh
python -m infra_verify links examples/expected.csv examples/observed.json --format topology --output topology.html
```

Open locally in a browser. Filter status and search endpoints. See [topology documentation](docs/topology.md).

## Combined infrastructure dashboard

```sh
python -m infra_verify dashboard examples/expected.csv examples/observed.json --inventory examples/inventory-expected.json examples/inventory-observed.json --components examples/redfish-components-expected.json examples/redfish-components-observed.json --output dashboard.html
```

Open dashboard.html locally. The dashboard combines connection counts, interactive topology and expandable inventory differences. Input files are selected through the CLI; browser-based import and live collection are not supported. The synthetic example intentionally returns exit code 1.

## Offline Kubernetes and OpenShift snapshots

```sh
python -m infra_verify cluster examples/cluster-expected.json examples/cluster-observed.json
```

Compare exported Kubernetes Node and Metal3 BareMetalHost objects without cluster access. See [cluster adapter scope and examples](docs/cluster.md). This is offline snapshot comparison, not a live integration.

### Cluster dashboard

```sh
python -m infra_verify dashboard examples/expected.csv examples/observed.json --cluster examples/cluster-expected.json examples/cluster-observed.json --output dashboard.html
```

See [architecture](docs/architecture.md) and [synthetic datasets](docs/datasets.md). Cluster comparison is offline and does not establish readiness.

## Local snapshot history

```sh
python -m infra_verify history --db lab.sqlite save links examples/expected.csv --scope lab --label baseline
python -m infra_verify history --db lab.sqlite save links examples/observed.json --scope lab --label observed
python -m infra_verify history --db lab.sqlite list
python -m infra_verify history --db lab.sqlite compare 1 2
```

Use a fresh database for these IDs. Local SQLite history supports all four comparison kinds, canonical payload checksums and scope-aware historical comparisons. See [history documentation](docs/history.md). Real databases may contain sensitive information; keep them private.

## Reproducible benchmarks

```sh
python -m infra_verify.benchmark --sizes 100 1000 10000 100000 --repeats 3
```

Reports comparison timing, peak traced Python allocations and labeled fault precision, recall and F1. See [benchmark methodology](docs/benchmarks.md). Synthetic results do not establish real-world accuracy.

## Declarative compliance policies

```sh
python -m infra_verify policy examples/compliance-policy.json --components examples/redfish-components-observed.json --cluster examples/cluster-observed.json --format html --output policy.html
```

The synthetic example produces 3 pass, 5 fail and 1 unknown findings. Missing evidence never silently passes. See [policy schema](docs/policy.md), [testing strategy](docs/testing.md) and [proposed research methodology](docs/research.md).

## Local browser workbench

```sh
python -m infra_verify workbench
```

Open http://127.0.0.1:8765/ to select local snapshot pairs and an optional policy, generate an integrated report, preview it and download standalone HTML. No external services are used. See [workbench usage and security boundaries](docs/workbench.md).
