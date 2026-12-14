# Declarative infrastructure policy verification

The policy command evaluates explicit, versioned JSON rules against normalized offline Redfish component and Kubernetes Node / Metal3 BareMetalHost snapshots. Rules are data, not executable expressions.

## Rule schema

A policy object has version 1 and a nonempty rules array. Each rule has a unique id, source (components or cluster), kind, normalized field, operator, severity (critical, warning or info), and a value except for exists. Optional scope and resource_id selectors restrict evaluation to a system or namespace and resource ID. Node scope is the empty string.

Operators: eq, ne, gte, lte, in, exists. Numeric thresholds accept finite numbers, not boolean values or numeric strings. Equality is type-aware, with integer/float numeric equivalence. No unit conversion, semantic version ordering, aggregation, regex, expression evaluation or cross-resource joins are performed. Fields are restricted to the adapters' supported scalar fields. A memory rule applies to each DIMM rather than total host RAM.

## Evidence and outcomes

Each matching resource yields pass, fail or unknown, with identity, rule, severity, reason and expected/observed values. Missing inputs, no matching resource, missing fields, null without an explicit null comparison and invalid observed numeric types do not silently pass. A rule with no matching resource produces an unknown finding. A policy passes only when all findings pass. Exit codes: 0 all pass; 1 one or more fail/unknown; 2 invalid input or I/O error. Severity labels classify failures but do not override exit codes.

## Reproduce

    python -m infra_verify policy examples/compliance-policy.json --components examples/redfish-components-observed.json --cluster examples/cluster-observed.json --format html --output policy.html

The fictional scenario has 3 pass, 5 fail and 1 unknown findings. Failures: 1 critical, 3 warning, 1 info. Example thresholds are illustrative, not vendor or production recommendations. Reports can include sensitive identifiers; retain real inputs and outputs locally.

Offline evaluation is not evidence of live service health, security certification, or deployment approval. Full snapshot schemas and quantity normalization remain out of scope.
