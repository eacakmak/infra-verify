# Offline topology report

Run:

    python -m infra_verify links examples/expected.csv examples/observed.json --format topology --output topology.html

Open the generated HTML locally. Status buttons filter links and rows; the search box filters the table. The circular layout groups connections by device; parallel port-level links may overlap, so use the table for exact endpoints. No web server, external scripts or live collection is required. Reports can contain sensitive labels; keep real reports private.

Regression tests cover empty reports, escaping untrusted labels, deterministic output and CLI generation. Browser interaction and large topology usability require further validation.

## Combined dashboard

Use the dashboard CLI command documented in README to combine topology, system inventory and component inventory results. Optional inventory sections explicitly show when data was not supplied. Reports are standalone HTML; no upload or network connection occurs. The Python regression suite checks output, escaping and exit codes, not browser interaction.
