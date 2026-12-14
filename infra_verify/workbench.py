"""Local browser workbench; no external services or arbitrary path access."""
import argparse
import json
import csv
import secrets
import tempfile
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from .core import read_links, compare_links, read_redfish, compare_inventory
from .redfish import read_components, compare_components
from .cluster import read_cluster, compare_cluster
from .policy import evaluate
from .dashboard import render_dashboard

MAX_BYTES = 8 * 1024 * 1024
PAIRS = {"links": (read_links, compare_links), "inventory": (read_redfish, compare_inventory),
         "components": (read_components, compare_components), "cluster": (read_cluster, compare_cluster)}

def build_report(payload):
    if not isinstance(payload, dict) or set(payload) - (set(PAIRS) | {"policy"}):
        raise ValueError("Invalid dataset keys")
    reports, observed = {}, {}
    with tempfile.TemporaryDirectory() as directory:
        for kind, (reader, compare) in PAIRS.items():
            if kind not in payload:
                continue
            pair = payload[kind]
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError("Each dataset needs expected and observed files")
            values = []
            for i, file in enumerate(pair):
                if not isinstance(file, dict) or set(file) != {"format","text"} or not isinstance(file["text"],str):
                    raise ValueError("Invalid dataset file")
                fmt = file["format"]
                if fmt != "json" and not (kind == "links" and fmt == "csv"):
                    raise ValueError("Unsupported file format")
                path = Path(directory) / f"{kind}-{i}.{fmt}"
                path.write_text(file["text"], encoding="utf-8")
                values.append(reader(path))
            reports[kind] = compare(*values)
            observed[kind] = values[1]
    if not reports:
        raise ValueError("Supply at least one complete dataset pair")
    policy = evaluate(payload["policy"], observed) if "policy" in payload else None
    return render_dashboard(reports.get("links", {"matched":[],"missing":[],"unexpected":[]}),
                            reports.get("inventory"), reports.get("components"), reports.get("cluster"),
                            policy=policy, links_supplied="links" in reports)

def page(token):
    fields = "".join(f'<fieldset><legend>{label}</legend><label>Expected <input type="file" id="{kind}-0" accept="{accept}"></label> <label>Observed <input type="file" id="{kind}-1" accept="{accept}"></label></fieldset>'
                     for kind,label,accept in (("links","Network links",".csv,.json"),("inventory","System inventory",".json"),
                     ("components","Hardware components",".json"),("cluster","Cluster resources",".json")))
    return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>InfraVerify workbench</title>
<style>body{font:16px system-ui;max-width:850px;margin:2rem auto;padding:0 1rem;color:#182334}fieldset{margin:1rem 0;padding:1rem;border:1px solid #bbb}label{display:inline-block;margin:.4rem}button{padding:.7rem 1rem;margin:.4rem}#message{white-space:pre-wrap}</style>
<h1>InfraVerify local workbench</h1><p>Select expected and observed files. Data is processed only by the local Python server. No files are uploaded to external services.</p>""" + fields + """
<label>Optional policy JSON <input type="file" id="policy" accept=".json"></label><p><button id="run">Generate report</button><button id="save" disabled>Download HTML report</button></p><p id="message" role="status"></p>
<iframe title="Generated report" id="preview" sandbox="allow-scripts" style="width:100%;height:650px;border:1px solid #ccc" hidden></iframe>
<script>
let report = null;
const msg = document.getElementById('message');
const save = document.getElementById('save');
document.getElementById('run').addEventListener('click', async () => {
 const run = document.getElementById('run'); run.disabled=true; save.disabled=true; report=null;
 const preview=document.getElementById('preview'); preview.hidden=true; preview.removeAttribute('srcdoc');
 try {
  const payload={};
  for(const kind of ['links','inventory','components','cluster']){
   const files=[0,1].map(i=>document.getElementById(kind+'-'+i).files[0]);
   if(!files[0]&&!files[1])continue;
   if(!files[0]||!files[1])throw new Error('Select both files for '+kind);
   payload[kind]=await Promise.all(files.map(async f=>({format:f.name.toLowerCase().endsWith('.csv')?'csv':'json',text:await f.text()})));
  }
  const p=document.getElementById('policy').files[0]; if(p)payload.policy=JSON.parse(await p.text());
  const response=await fetch('/report',{method:'POST',headers:{'Content-Type':'application/json','X-InfraVerify-Token':'TOKEN'},body:JSON.stringify(payload)});
  const body=await response.text(); if(!response.ok)throw new Error(body);
  report=body; preview.srcdoc=body; preview.hidden=false; save.disabled=false; msg.textContent='Report generated.';
 }catch(e){msg.textContent=e.message;}finally{run.disabled=false;}
});
save.addEventListener('click',()=>{if(!report)return;const url=URL.createObjectURL(new Blob([report],{type:'text/html'}));const a=document.createElement('a');a.href=url;a.download='infra-verify-report.html';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
</script></html>""".replace("TOKEN",token)

def handler_factory(token):
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(15)
            super().setup()
        def log_message(self, *args):
            pass
        def reply(self, status, body, content_type="text/plain; charset=utf-8"):
            data=body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type",content_type)
            self.send_header("Content-Length",str(len(data)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("X-Frame-Options","DENY")
            self.end_headers()
            self.wfile.write(data)
        def trusted_host(self):
            return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"
        def do_GET(self):
            if not self.trusted_host():
                return self.reply(403,"Invalid host")
            if self.path != "/":
                return self.reply(404,"Not found")
            self.reply(200,page(token),"text/html; charset=utf-8")
        def do_POST(self):
            if not self.trusted_host() or not secrets.compare_digest(self.headers.get("X-InfraVerify-Token","").encode("utf-8"),token.encode("utf-8")):
                return self.reply(403,"Forbidden")
            if self.path != "/report":
                return self.reply(404,"Not found")
            if self.headers.get("Content-Type") != "application/json":
                return self.reply(415,"Expected JSON")
            try:
                size=int(self.headers.get("Content-Length","0"))
                if not 0 < size <= MAX_BYTES:
                    return self.reply(413,"Request too large or empty")
                payload=json.loads(self.rfile.read(size))
                report=build_report(payload)
                self.reply(200,report,"text/html; charset=utf-8")
            except (ValueError,OSError,csv.Error) as exc:
                self.reply(400,str(exc))
    return Handler

def workbench_main(argv):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--no-browser",action="store_true")
    args=parser.parse_args(argv)
    try:
        with HTTPServer(("127.0.0.1",args.port),handler_factory(secrets.token_hex(32))) as server:
            url=f"http://127.0.0.1:{server.server_port}/"
            print("Local workbench: "+url,flush=True)
            if not args.no_browser:
                webbrowser.open(url)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
        return 0
    except (OSError,ValueError) as exc:
        print(str(exc))
        return 2
