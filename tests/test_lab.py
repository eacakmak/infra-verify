import unittest
import tempfile
import json
import csv
from pathlib import Path
from examples.generate_lab import generate, FIELDS
from infra_verify.core import read_links, compare_links, read_redfish, compare_inventory

class LabTests(unittest.TestCase):
    def test_deterministic_generator(self):
        self.assertEqual(generate(), generate())

    def test_lab_drift(self):
        links, observed, inventory, actual = generate()
        self.assertEqual(len(links), 240)
        self.assertEqual(len(inventory), 48)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with (root / "expected.csv").open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerows(links)
            for name, data in (("observed.json", observed), ("expected.json", inventory), ("actual.json", actual)):
                (root / name).write_text(json.dumps(data), encoding="utf-8")
            report = compare_links(read_links(root / "expected.csv"), read_links(root / "observed.json"))
            self.assertEqual([len(report[k]) for k in ("matched", "missing", "unexpected")], [238, 2, 2])
            report = compare_inventory(read_redfish(root / "expected.json"), read_redfish(root / "actual.json"))
            self.assertEqual([len(report[k]) for k in ("missing", "unexpected", "changed")], [1, 1, 1])
