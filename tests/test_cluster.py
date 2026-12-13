import unittest
from pathlib import Path
from infra_verify.cluster import normalize, read_cluster, compare_cluster
from infra_verify.__main__ import main

ROOT = Path(__file__).resolve().parents[1] / "examples"

class ClusterTests(unittest.TestCase):
    def test_fixture(self):
        report = compare_cluster(read_cluster(ROOT/"cluster-expected.json"), read_cluster(ROOT/"cluster-observed.json"))
        self.assertEqual([len(report[k]) for k in ("missing","unexpected","changed")], [1,1,2])
    def test_namespace(self):
        a = {"kind":"BareMetalHost","metadata":{"name":"host","namespace":"a"}}
        b = {"kind":"BareMetalHost","metadata":{"name":"host","namespace":"b"}}
        self.assertEqual(len(normalize({"items":[a,b]})), 2)
    def test_duplicate(self):
        a = {"kind":"Node","metadata":{"name":"host"}}
        with self.assertRaises(ValueError):
            normalize({"items":[a,a]})
    def test_invalid(self):
        for x in ({}, {"items":None}, {"kind":"Secret","metadata":{"name":"x"}}, {"kind":"BareMetalHost","metadata":{"name":"x"}}):
            with self.subTest(x=x), self.assertRaises(ValueError):
                normalize(x)
    def test_ignore_metadata(self):
        a = {"kind":"Node","metadata":{"name":"host","resourceVersion":"1"}}
        b = {"kind":"Node","metadata":{"name":"host","resourceVersion":"2"}}
        self.assertFalse(any(compare_cluster(normalize(a),normalize(b)).values()))
    def test_cli(self):
        a,b = str(ROOT/"cluster-expected.json"),str(ROOT/"cluster-observed.json")
        self.assertEqual(main(["cluster",a,a]),0)
        self.assertEqual(main(["cluster",a,b]),1)
