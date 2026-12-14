# Changelog

## 0.7.0 (2026-12-14)

- Add local browser workbench for CSV/JSON snapshot pairs, optional policy evaluation and downloadable HTML reports.
- Integrate policy findings into combined dashboard and CLI exit status.
- Add local HTTP request validation, loopback-only binding, request size limit and five regression tests.

## 0.6.1 (2026-12-14)

- Correct the premature v0.6.0 release tag by publishing the validated policy engine and matching package metadata under a new version.
- The original v0.6.0 tag points to the v0.5.0 code and is superseded by v0.6.1.

## 0.6.0 development changes (included in v0.6.1)

- Add declarative JSON policy evaluation for normalized hardware and cluster snapshots.
- Add severity classifications, pass/fail/unknown evidence reporting and standalone HTML reports.
- Add synthetic policy fixture, ten regression tests and research/testing documentation.

## 0.5.0 (2026-12-13)

- Add reproducible synthetic link benchmarks and labeled fault metrics.

- Add local SQLite snapshot history, SHA-256 payload checksums and historical comparisons for all four comparison kinds.

## 0.4.0 (2026-12-13)

- Integrate cluster drift into the offline dashboard.
- Document architecture and synthetic dataset catalog.

- Add offline Kubernetes Node and BareMetalHost snapshot verification, synthetic fixtures and regression tests.

## 0.3.0 (2026-12-13)

- Add offline SVG topology report with status filters and searchable endpoints.
- Add combined local HTML dashboard with optional system and component inventory drift summaries and tests.

## 0.2.0 (2026-12-13)

- Add scoped offline Redfish component comparison and field-level drift reports.

- Add offline named-interface lldpcli JSON conversion, synthetic fixture and regression tests.

## 0.1.0 (2026-12-13)

- Offline CSV/JSON normalized cabling comparison.
- Exported Redfish ComputerSystem inventory comparison.
- JSON and HTML reports with drift-aware exit codes.
- Synthetic fixtures and unit tests.
