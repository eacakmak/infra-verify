import tempfile
import unittest
from pathlib import Path
from infra_verify.__main__ import main

ROOT = Path(__file__).resolve().parents[1] / "examples"

class ClusterDashboardTests(unittest.TestCase):
    def test_cluster_only_drift(self):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "report.html"
            links = str(ROOT / "expected.csv")
            self.assertEqual(main(["dashboard", links, links, "--cluster",
                str(ROOT / "cluster-expected.json"), str(ROOT / "cluster-observed.json"),
                "--output", str(output)]), 1)
            html = output.read_text(encoding="utf-8")
            self.assertIn("Cluster resources", html)
            self.assertIn("Missing: 1 | Unexpected: 1 | Changed: 2", html)
    def test_clean(self):
        with tempfile.TemporaryDirectory() as d:
            links = str(ROOT / "expected.csv")
            cluster = str(ROOT / "cluster-expected.json")
            self.assertEqual(main(["dashboard", links, links, "--cluster", cluster, cluster,
                "--output", str(Path(d) / "report.html")]), 0)
    def test_invalid(self):
        with tempfile.TemporaryDirectory() as d:
            links = str(ROOT / "expected.csv")
            path = Path(d) / "bad.json"
            path.write_text("{}")
            self.assertEqual(main(["dashboard", links, links, "--cluster", str(path), str(path),
                "--output", str(Path(d) / "report.html")]), 2)
