# Local browser workbench

Run from the repository root:

    python -m infra_verify workbench

Open http://127.0.0.1:8765/ if your browser does not open automatically. Select complete expected/observed pairs for one or more dataset kinds. Network links support CSV or JSON; system inventory, components and cluster snapshots use JSON. An optional version-1 policy JSON is evaluated against the supplied observed component and cluster snapshots. Generate a report, review it in the embedded preview and download standalone HTML. Stop the server with Ctrl+C.

The workbench uses the same Python parsers and comparison functions as the CLI. It binds only to IPv4 loopback, checks the Host header and uses a per-session request token. Requests are capped at 8 MiB including JSON encoding. Uploaded contents are processed using temporary local files that are removed after comparison. No remote services, persistent upload store or live infrastructure access are provided. The server is intended for one local user, not exposed to a network, reverse proxy or shared production host. Reports may contain sensitive information; keep them private. Browser preview uses a sandboxed iframe.

The CLI also accepts a policy in a combined report:

    python -m infra_verify dashboard examples/expected.csv examples/observed.json --components examples/redfish-components-expected.json examples/redfish-components-observed.json --cluster examples/cluster-expected.json examples/cluster-observed.json --policy examples/compliance-policy.json --output dashboard.html

Exit code 1 includes policy failures or unknown findings. HTTP status 200 means the report was generated, not that infrastructure is compliant. Automated tests exercise local HTTP requests and generated HTML, not real browser interactions. Browser usability and production security have not been validated.
