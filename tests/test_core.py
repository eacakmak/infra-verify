import json
import tempfile
import unittest
from pathlib import Path
from infra_verify.core import read_links, compare_links, read_redfish, compare_inventory
from infra_verify.__main__ import main

ROOT = Path(__file__).resolve().parents[1] / "examples"

class VerifyTests(unittest.TestCase):
    def test_reversed_link_and_drift(self):
        result = compare_links(read_links(ROOT / "expected.csv"), read_links(ROOT / "observed.json"))
        self.assertEqual([len(result[k]) for k in ("matched", "missing", "unexpected")], [1, 1, 1])

    def test_clean(self):
        links = read_links(ROOT / "expected.csv")
        self.assertEqual(compare_links(links, links)["missing"], [])

    def test_conflict(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "links.csv"
            path.write_text("device,port,peer_device,peer_port\na,p,b,q\na,p,c,r\n")
            with self.assertRaises(ValueError):
                read_links(path)

    def test_inventory_drift(self):
        result = compare_inventory(read_redfish(ROOT / "inventory-expected.json"), read_redfish(ROOT / "inventory-observed.json"))
        self.assertEqual(result["changed"][0]["id"], "lab-node-01")

    def test_cli_html(self):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "report.html"
            self.assertEqual(main(["links", str(ROOT / "expected.csv"), str(ROOT / "observed.json"), "--format", "html", "--output", str(output)]), 1)
            self.assertIn("<!doctype html>", output.read_text())

    def test_invalid_input(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "bad.json"
            path.write_text(json.dumps([{"device": "a"}]))
            self.assertEqual(main(["links", str(path), str(path)]), 2)

if __name__ == "__main__":
    unittest.main()
