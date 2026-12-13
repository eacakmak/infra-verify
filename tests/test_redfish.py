import unittest
from pathlib import Path
from infra_verify.redfish import normalize_components, read_components, compare_components
from infra_verify.__main__ import main

ROOT = Path(__file__).resolve().parents[1] / "examples"

def component(system="a", **fields):
    return {"system": system, "type": "Memory", "resource": {"Id": "DIMM1", **fields}}

class RedfishTests(unittest.TestCase):
    def test_synthetic_drift(self):
        report = compare_components(read_components(ROOT / "redfish-components-expected.json"),
                                    read_components(ROOT / "redfish-components-observed.json"))
        self.assertEqual([len(report[k]) for k in ("missing", "unexpected", "changed")], [1, 1, 4])

    def test_scope(self):
        self.assertEqual(len(normalize_components([component("a"), component("b")])), 2)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            normalize_components([component(), component()])

    def test_missing_vs_null(self):
        result = compare_components(normalize_components([component(CapacityMiB=None)]),
                                    normalize_components([component()]))
        field = result["changed"][0]["fields"][0]
        self.assertTrue(field["expected_present"])
        self.assertFalse(field["observed_present"])

    def test_volatile_ignored(self):
        a = normalize_components([component(CapacityMiB=32, Status={"Health": "OK"})])
        b = normalize_components([component(CapacityMiB=32, Status={"Health": "Warning"})])
        self.assertFalse(any(compare_components(a, b).values()))

    def test_invalid(self):
        for data in ({}, [None], [{"system": "a", "type": "Unknown", "resource": {"Id": "1"}}], [component(CapacityMiB={})]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                normalize_components(data)

    def test_cli(self):
        path = str(ROOT / "redfish-components-expected.json")
        self.assertEqual(main(["components", path, path]), 0)
        self.assertEqual(main(["components", path, str(ROOT / "redfish-components-observed.json")]), 1)
