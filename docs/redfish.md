# Redfish component verification

Offline JSON arrays contain envelopes with system (unique host label), type (resource class), and resource (exported object with Id). Supported classes: ComputerSystem, Processor, Memory, Drive, EthernetInterface and SoftwareInventory. IDs are scoped by system and type. Selected scalar fields are compared exactly; missing differs from null. Volatile fields are ignored. No live BMC access, collection traversal or full schema validation.

Run from repository root:

    python -m infra_verify components examples/redfish-components-expected.json examples/redfish-components-observed.json

The fictional fixture expects one missing drive, one unexpected drive and four changed resources (BIOS, RAM, NIC speed, firmware). Expected exit code: 1. Keep real exports local; live hardware compatibility has not been verified.
