import tempfile
import unittest
from pathlib import Path
from infra_verify.topology import render_topology
from infra_verify.__main__ import main

ROOT = Path(__file__).resolve().parents[1] / "examples"

class TopologyTests(unittest.TestCase):
    def test_empty(self):
        self.assertIn("<svg", render_topology({"matched": [], "missing": [], "unexpected": []}))

    def test_escape_and_determinism(self):
        row = {"device":"<script>alert(1)</script>", "port":"p", "peer_device":"b", "peer_port":"q"}
        report = {"matched":[row], "missing":[], "unexpected":[]}
        result = render_topology(report)
        self.assertNotIn(row["device"], result)
        self.assertIn("&lt;script&gt;", result)
        self.assertEqual(result, render_topology(report))

    def test_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "topology.html"
            self.assertEqual(main(["links", str(ROOT/"expected.csv"), str(ROOT/"observed.json"),
                                   "--format", "topology", "--output", str(target)]), 1)
            html = target.read_text()
            for status in ("matched", "missing", "unexpected"):
                self.assertIn('data-filter="'+status+'"', html)
