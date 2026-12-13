# Local snapshot history

The SQLite history store saves normalized snapshots for links, inventory, components and cluster resources. Each record has an ID, user-specified scope and label, UTC ingestion timestamp, schema version and SHA-256 digest of the canonical payload. Labels are unique within kind and scope. The timestamp records ingestion, not the actual collection time.

    python -m infra_verify history --db lab.sqlite save links examples/expected.csv --scope lab --label baseline
    python -m infra_verify history --db lab.sqlite save links examples/observed.json --scope lab --label observed
    python -m infra_verify history --db lab.sqlite list
    python -m infra_verify history --db lab.sqlite compare 1 2

Use a fresh database for the example IDs. Historical comparisons require identical kind and scope. Exit codes: save/list 0 on success; compare 0 for no drift, 1 for drift; 2 for errors. Snapshots are not overwritten through the CLI. Checksums detect accidental payload corruption, not malicious database modification. The database is unencrypted, local and may contain sensitive information. Do not commit or upload real databases. No automatic collection or scheduling is performed.
