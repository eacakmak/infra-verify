import http.client
import json
import threading
import unittest
from http.server import HTTPServer
from pathlib import Path
from infra_verify.workbench import build_report, handler_factory, page, MAX_BYTES

ROOT=Path(__file__).resolve().parents[1]/"examples"

def file(name):
    return {"format":name.rsplit(".",1)[1],"text":(ROOT/name).read_text(encoding="utf-8")}

def links():
    return {"links":[file("expected.csv"),file("observed.json")]}

class WorkbenchTests(unittest.TestCase):
    def test_links(self):
        html=build_report(links())
        self.assertIn("InfraVerify dashboard",html)
        self.assertIn("missing:",html)
    def test_policy(self):
        data={"components":[file("redfish-components-expected.json"),file("redfish-components-observed.json")],
              "cluster":[file("cluster-expected.json"),file("cluster-observed.json")],
              "policy":json.loads((ROOT/"compliance-policy.json").read_text())}
        html=build_report(data)
        self.assertIn("Pass: 3 | Fail: 5 | Unknown: 1",html)
        self.assertIn("Network links not supplied",html)
    def test_invalid(self):
        for data in ({},{"bad":[]},{"links":[]},{"links":[{"format":"../json","text":"[]"},file("observed.json")]}):
            with self.subTest(data=data),self.assertRaises(ValueError):
                build_report(data)
    def test_page(self):
        html=page("test-token")
        self.assertIn("test-token",html)
        self.assertIn('sandbox="allow-scripts"',html)
        self.assertIn('id="policy"',html)
    def test_http(self):
        server=HTTPServer(("127.0.0.1",0),handler_factory("test-token"))
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            conn=http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=5)
            def request(method,path,body=None,headers=None):
                conn.request(method,path,body,headers or {})
                response=conn.getresponse()
                return response.status,response.read().decode()
            self.assertEqual(request("GET","/")[0],200)
            self.assertEqual(request("GET","/missing")[0],404)
            self.assertEqual(request("GET","/",headers={"Host":"example.org"})[0],403)
            self.assertEqual(request("POST","/report","{}")[0],403)
            headers={"Content-Type":"application/json","X-InfraVerify-Token":"test-token"}
            self.assertEqual(request("POST","/report","{}",headers)[0],400)
            self.assertEqual(request("POST","/report",json.dumps(links()),headers)[0],200)
            conn.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)
