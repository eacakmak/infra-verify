import copy
import json
import tempfile
import unittest
from pathlib import Path
from infra_verify.lldp import parse_lldp, read_lldp
from infra_verify.__main__ import main
from infra_verify.core import read_links

FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "lldp-neighbors.json"

class LldpTests(unittest.TestCase):
    def test_fixture(self):
        rows = read_lldp(FIXTURE, "node-a")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0], {"device": "node-a", "port": "eth0", "peer_device": "switch-a", "peer_port": "port1"})

    def test_empty(self):
        self.assertEqual(parse_lldp({"lldp": {"interface": {}}}, "node-a"), [])

    def test_invalid(self):
        for data in ({}, {"lldp": {"interface": []}}, {"lldp": {"interface": {"eth0": {"chassis": {}}}}}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                parse_lldp(data, "node-a")

    def test_multiple_neighbors_conflict(self):
        data = json.loads(FIXTURE.read_text())
        neighbor = data["lldp"]["interface"]["eth0"]
        other = copy.deepcopy(neighbor)
        other["port"]["id"]["value"] = "port99"
        data["lldp"]["interface"]["eth0"] = [neighbor, other]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "links.json"
            path.write_text(json.dumps(parse_lldp(data, "node-a")))
            with self.assertRaises(ValueError):
                read_links(path)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "links.json"
            self.assertEqual(main(["lldp", str(FIXTURE), "--local-device", "node-a", "--output", str(path)]), 0)
            self.assertEqual(len(read_links(path)), 2)
