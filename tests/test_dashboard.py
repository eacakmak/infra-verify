import tempfile
import unittest
from pathlib import Path
from infra_verify.__main__ import main
from infra_verify.dashboard import render_dashboard

ROOT = Path(__file__).resolve().parents[1] / "examples"

class DashboardTests(unittest.TestCase):
    def test_combined(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "dashboard.html"
            args = ["dashboard", str(ROOT / "expected.csv"), str(ROOT / "observed.json"),
                    "--inventory", str(ROOT / "inventory-expected.json"), str(ROOT / "inventory-observed.json"),
                    "--components", str(ROOT / "redfish-components-expected.json"), str(ROOT / "redfish-components-observed.json"),
                    "--output", str(out)]
            self.assertEqual(main(args), 1)
            html = out.read_text(encoding="utf-8")
            self.assertIn("Infrastructure overview", html)
            self.assertIn("System inventory", html)
            self.assertIn("Component inventory", html)
            self.assertIn("Changed: 4", html)
    def test_clean(self):
        with tempfile.TemporaryDirectory() as d:
            p = str(ROOT / "expected.csv")
            self.assertEqual(main(["dashboard", p, p, "--output", str(Path(d) / "clean.html")]), 0)
    def test_invalid(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(main(["dashboard", str(Path(d) / "missing.csv"), str(ROOT / "observed.json"), "--output", str(Path(d) / "bad.html")]), 2)
    def test_escape(self):
        links = {"matched": [], "missing": [], "unexpected": []}
        inv = {"missing": ["<script>alert(1)</script>"], "unexpected": [], "changed": []}
        html = render_dashboard(links, inv)
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;", html)
