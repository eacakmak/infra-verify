# Offline cluster snapshot verification

Supports exported Kubernetes Node and Metal3 BareMetalHost objects or JSON lists containing those resource kinds. BareMetalHost identity includes namespace. Node identity is cluster-scoped; compare snapshots of the same cluster only. Selected Node scheduling, capacity, allocatable and nodeInfo fields and selected BareMetalHost desired/provisioning fields are compared exactly. Quantity strings are not normalized (e.g. 1Gi and 1024Mi differ). This is not a readiness checker, full schema validator or live integration.

Run:

    python -m infra_verify cluster examples/cluster-expected.json examples/cluster-observed.json

Synthetic result: one missing node, one unexpected node, two changed resources. Exit code 1. No credentials, cluster access, BMC calls or resource modifications are required. Keep actual exported snapshots private. Live Kubernetes/OpenShift compatibility remains unverified.
