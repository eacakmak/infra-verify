import copy
import json
import tempfile
import unittest
from pathlib import Path
from infra_verify.policy import evaluate, validate_policy, render_html
from infra_verify.redfish import read_components
from infra_verify.cluster import read_cluster
from infra_verify.__main__ import main

ROOT = Path(__file__).resolve().parents[1] / "examples"

def policy(op="gte", value=16):
    rule = {"id":"cpu","source":"components","kind":"Processor","field":"TotalCores",
            "operator":op,"severity":"critical"}
    if op != "exists":
        rule["value"] = value
    return {"version":1,"rules":[rule]}

def snapshot(fields):
    return {"components":{("lab","Processor","CPU1"):fields}}

class PolicyTests(unittest.TestCase):
    def test_fixture(self):
        doc = json.loads((ROOT/"compliance-policy.json").read_text())
        report = evaluate(doc,{"components":read_components(ROOT/"redfish-components-observed.json"),
                               "cluster":read_cluster(ROOT/"cluster-observed.json")})
        self.assertEqual(report["summary"],{"pass":3,"fail":5,"unknown":1})
        self.assertEqual(report["failures_by_severity"],{"critical":1,"warning":3,"info":1})

    def test_boundary(self):
        self.assertEqual(evaluate(policy(),snapshot({"TotalCores":16}))["summary"]["pass"],1)
        self.assertEqual(evaluate(policy(),snapshot({"TotalCores":15}))["summary"]["fail"],1)

    def test_missing_and_null(self):
        for fields in ({},{"TotalCores":None},{"TotalCores":True},{"TotalCores":"16"}):
            self.assertEqual(evaluate(policy(),snapshot(fields))["summary"]["unknown"],1)

    def test_no_evidence(self):
        for source in ({},{"components":{}}):
            self.assertEqual(evaluate(policy(),source)["summary"]["unknown"],1)

    def test_boolean_not_number(self):
        self.assertEqual(evaluate(policy("eq",True),snapshot({"TotalCores":1}))["summary"]["fail"],1)

    def test_operators(self):
        for op,val,expected in [("lte",16,"pass"),("ne",16,"fail"),("in",[8,16],"pass"),("exists",None,"pass")]:
            self.assertEqual(evaluate(policy(op,val),snapshot({"TotalCores":16}))["summary"][expected],1)

    def test_selectors(self):
        doc = policy()
        doc["rules"][0]["scope"] = "different"
        self.assertEqual(evaluate(doc,snapshot({"TotalCores":32}))["summary"]["unknown"],1)

    def test_invalid(self):
        for key,value in [("operator","eval"),("field","Password"),("severity","other"),("value",True)]:
            doc=policy()
            doc["rules"][0][key]=value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_policy(doc)
        doc=policy()
        doc["rules"].append(copy.deepcopy(doc["rules"][0]))
        with self.assertRaises(ValueError):
            validate_policy(doc)

    def test_escape(self):
        doc=policy()
        doc["rules"][0]["id"]="<script>alert(1)</script>"
        self.assertIn("&lt;script&gt;",render_html(evaluate(doc,snapshot({"TotalCores":16}))))

    def test_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            out=Path(directory)/"report.html"
            args=["policy",str(ROOT/"compliance-policy.json"),"--components",str(ROOT/"redfish-components-observed.json"),
                  "--cluster",str(ROOT/"cluster-observed.json"),"--format","html","--output",str(out)]
            self.assertEqual(main(args),1)
            self.assertIn("Infrastructure policy report",out.read_text())
            doc=Path(directory)/"clean.json"
            doc.write_text(json.dumps(policy()))
            self.assertEqual(main(["policy",str(doc),"--components",str(ROOT/"redfish-components-observed.json"),"--output",str(out)]),0)
            doc.write_text("{}")
            self.assertEqual(main(["policy",str(doc),"--output",str(out)]),2)
