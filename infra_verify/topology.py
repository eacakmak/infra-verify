"""Generate a self-contained offline topology report from validated link results."""
from html import escape
from math import cos, sin, pi

def render_topology(report):
    groups = ("matched", "missing", "unexpected")
    colors = {"matched": "#15803d", "missing": "#b91c1c", "unexpected": "#b45309"}
    rows = [(status, row) for status in groups for row in report[status]]
    devices = sorted({row[k] for _, row in rows for k in ("device", "peer_device")})
    size = max(700, len(devices) * 22)
    radius = size / 2 - 85
    positions = {name: (size/2 + radius*cos(2*pi*i/max(1,len(devices))),
                        size/2 + radius*sin(2*pi*i/max(1,len(devices))))
                 for i, name in enumerate(devices)}
    # Correct angular layout is deterministic and device-level; port labels are in the table.
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>InfraVerify topology</title>',
             '<style>body{font:16px system-ui;margin:2rem;color:#182334}svg{width:100%;max-width:1100px;background:#f8fafc}table{border-collapse:collapse;width:100%}td,th{padding:.5rem;border-bottom:1px solid #ddd;text-align:left}button{margin:.4rem;padding:.5rem}circle{fill:#fff;stroke:#334155}text{font-size:11px}</style>',
             '<h1>InfraVerify topology report</h1><p>Offline device-level view; ports are listed below.</p>']
    for status in groups:
        parts.append(f'<button type="button" data-filter="{status}" aria-pressed="true">{status}: {len(report[status])}</button>')
    parts.append(f'<svg viewBox="0 0 {size} {size}" role="img" aria-label="Device topology">')
    for status,row in rows:
        a,b = positions[row["device"]],positions[row["peer_device"]]
        label = escape(f'{row["device"]}:{row["port"]} — {row["peer_device"]}:{row["peer_port"]}')
        parts.append(f'<line data-status="{status}" x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" stroke="{colors[status]}" stroke-width="2"><title>{label}</title></line>')
    for name,(x,y) in positions.items():
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5"/><text x="{x+8:.2f}" y="{y-8:.2f}">{escape(name)}</text>')
    parts.append('</svg><label>Search links <input id="search" type="search"></label><table><thead><tr><th>Status</th><th>Device</th><th>Port</th><th>Peer</th><th>Peer port</th></tr></thead><tbody>')
    for status,row in rows:
        cells = [status,row["device"],row["port"],row["peer_device"],row["peer_port"]]
        parts.append(f'<tr data-status="{status}">' + ''.join(f'<td>{escape(v)}</td>' for v in cells) + '</tr>')
    parts.append("""</tbody></table><script>
const buttons = [...document.querySelectorAll('[data-filter]')];
function refresh(){
 const active = new Set(buttons.filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.filter));
 const query=document.getElementById('search').value.toLowerCase();
 document.querySelectorAll('[data-status]').forEach(el=>{
  const show=active.has(el.dataset.status) && (el.tagName.toLowerCase()!=='tr' || el.textContent.toLowerCase().includes(query));
  el.style.display=show?'':'none';
 });
}
buttons.forEach(b=>b.addEventListener('click',()=>{b.setAttribute('aria-pressed',String(b.getAttribute('aria-pressed')!=='true'));refresh();}));
document.getElementById('search').addEventListener('input',refresh);
</script></html>""")
    return "\n".join(parts)
