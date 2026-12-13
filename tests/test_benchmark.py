import unittest
from infra_verify.benchmark import scenario, metrics, run
from infra_verify.core import compare_links

class BenchmarkTests(unittest.TestCase):
    def test_ground_truth(self):
        a,b,m,u = scenario(100)
        self.assertEqual((len(a),len(b),len(m),len(u)),(100,100,1,1))
        self.assertEqual(metrics(compare_links(a,b),m,u)["f1"],1.0)
    def test_false_negative(self):
        a,b,m,u = scenario(100)
        self.assertEqual(metrics({"missing":[],"unexpected":[]},m,u)["fn"],2)
    def test_false_positive(self):
        a,b,m,u = scenario(100)
        report = compare_links(a,b)
        report["missing"].append(report["matched"][0])
        self.assertEqual(metrics(report,m,u)["fp"],1)
    def test_run(self):
        result = run(100,2)
        self.assertEqual(result["matched"],99)
        self.assertEqual(len(result["seconds"]),2)
        self.assertGreater(result["peak_traced_bytes"],0)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            scenario(1)
        with self.assertRaises(ValueError):
            run(100,0)
