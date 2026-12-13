"""Generate reproducible, entirely fictional two-site infrastructure snapshots."""
import argparse
import csv
import json
from pathlib import Path

FIELDS = ("device", "port", "peer_device", "peer_port")

def generate():
    links, inventory = [], []
    def link(*values):
        links.append(dict(zip(FIELDS, values)))
    for site in range(1, 3):
        prefix = f"lab{site}"
        for rack in range(1, 5):
            for host in range(1, 7):
                node = f"{prefix}-r{rack}-node{host}"
                inventory.append({"Id": node, "Manufacturer": "Synthetic Vendor",
                                  "Model": "Lab Compute", "SerialNumber": f"FAKE-{site}-{rack}-{host}",
                                  "MemorySummary": {"TotalSystemMemoryGiB": 128},
                                  "ProcessorSummary": {"Count": 2}})
                for nic in range(1, 5):
                    tor = (nic - 1) // 2 + 1
                    port = (host - 1) * 2 + (nic - 1) % 2 + 1
                    link(node, f"eth{nic}", f"{prefix}-r{rack}-tor{tor}", f"down{port}")
            for tor in range(1, 3):
                for spine in range(1, 3):
                    for lane in range(1, 2):
                        link(f"{prefix}-r{rack}-tor{tor}", f"up{spine}-{lane}",
                             f"{prefix}-spine{spine}", f"r{rack}-tor{tor}-{lane}")
    # 192 host links + 32 uplinks. Add 16 redundant inter-spine links.
    for site in range(1, 3):
        for lane in range(1, 9):
            link(f"lab{site}-spine1", f"peer{lane}", f"lab{site}-spine2", f"peer{lane}")
    observed = [dict(row) for row in links]
    observed.pop(0)
    observed[0]["peer_port"] = "spare99"
    observed.append(dict(zip(FIELDS, ("lab-extra", "eth1", "lab1-r1-tor1", "spare100"))))
    observed[1] = dict(zip(FIELDS, [observed[1][k] for k in ("peer_device", "peer_port", "device", "port")]))
    actual_inventory = json.loads(json.dumps(inventory))
    actual_inventory.pop(0)
    actual_inventory[0]["MemorySummary"]["TotalSystemMemoryGiB"] = 64
    actual_inventory.append({"Id": "lab-extra", "Manufacturer": "Synthetic Vendor", "Model": "Lab Compute"})
    return links, observed, inventory, actual_inventory

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    links, observed, inventory, actual = generate()
    with (args.output / "expected.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(links)
    for name, data in (("observed.json", observed), ("inventory-expected.json", inventory),
                       ("inventory-observed.json", actual)):
        (args.output / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
