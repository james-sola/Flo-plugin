#!/usr/bin/env python3
"""Flo studio: a live preview board for the emails you are building.

  python3 studio.py serve <brand-dir> [--port 4599]   serve the board at http://localhost:4599
  python3 studio.py list <brand-dir>                  print the emails the board will show

<brand-dir>/emails/*.html are the emails. Each starts with one comment line of JSON:

  <!-- flo: {"flow": "Welcome", "order": 1, "title": "Dream outcome", "send": "0h",
             "subject": "...", "preview": "..."} -->

The board groups emails by flow, in order, side by side, with the subject line and preview
text above each one, and picks up new and changed emails by itself. Standard library only.
"""
import html
import http.server
import json
import os
import re
import sys
import urllib.parse

META = re.compile(r"<!--\s*flo:\s*(\{.*?\})\s*-->", re.S)


def read_meta(path):
    try:
        with open(path, encoding="utf-8") as f:
            head = f.read(4000)
    except OSError:
        return {}
    m = META.search(head)
    if not m:
        return {}
    try:
        meta = json.loads(m.group(1))
        return meta if isinstance(meta, dict) else {}
    except ValueError:
        return {}


def emails(brand_dir):
    folder = os.path.join(brand_dir, "emails")
    out = []
    if not os.path.isdir(folder):
        return out
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".html") or name.startswith("."):
            continue
        path = os.path.join(folder, name)
        meta = read_meta(path)
        out.append({
            "file": name,
            "flow": str(meta.get("flow") or "Emails"),
            "order": meta.get("order") if isinstance(meta.get("order"), (int, float)) else 999,
            "title": str(meta.get("title") or name[:-5]),
            "send": str(meta.get("send") or ""),
            "subject": str(meta.get("subject") or ""),
            "preview": str(meta.get("preview") or ""),
            "mtime": os.path.getmtime(path),
        })
    flows = []
    for e in out:
        if e["flow"] not in flows:
            flows.append(e["flow"])
    out.sort(key=lambda e: (flows.index(e["flow"]), e["order"], e["file"]))
    return out


BOARD = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__BRAND__ · Flo studio</title>
<style>
  :root { color-scheme: light; }
  * { box-sizing: border-box; }
  body { margin: 0; background: #f3f1ec; color: #191512; font: 14px/1.45 -apple-system, "Segoe UI", Inter, sans-serif; }
  header { position: sticky; top: 0; z-index: 2; display: flex; gap: 16px; align-items: baseline; padding: 14px 28px; background: rgba(243,241,236,.92); backdrop-filter: blur(8px); border-bottom: 1px solid #e2ded5; }
  header h1 { margin: 0; font-size: 16px; font-weight: 650; }
  header span { color: #7a746a; }
  header label { margin-left: auto; color: #7a746a; display: flex; gap: 8px; align-items: center; }
  main { padding: 8px 28px 80px; }
  section h2 { margin: 28px 0 12px; font-size: 13px; font-weight: 650; letter-spacing: .01em; }
  .row { display: flex; gap: 28px; align-items: flex-start; overflow-x: auto; padding-bottom: 18px; }
  .card { flex: 0 0 auto; width: calc(600px * var(--zoom)); }
  .note { min-height: 92px; padding: 0 2px 10px; }
  .note b { display: block; font-size: 12px; color: #7a746a; font-weight: 600; margin-bottom: 4px; }
  .note .subject { font-weight: 650; }
  .note .preview { color: #5d574e; }
  .note .missing { color: #b3402a; }
  .frame { width: calc(600px * var(--zoom)); overflow: hidden; border-radius: 10px; background: #fff; box-shadow: 0 1px 2px rgba(25,21,18,.08), 0 8px 28px rgba(25,21,18,.08); }
  iframe { width: 600px; border: 0; display: block; transform: scale(var(--zoom)); transform-origin: 0 0; }
  .empty { padding: 80px 0; color: #7a746a; text-align: center; }
</style></head>
<body style="--zoom:.6">
<header><h1>__BRAND__</h1><span id="count"></span>
<label>Zoom <input id="zoom" type="range" min="0.3" max="1" step="0.05" value="0.6"></label></header>
<main id="board"><div class="empty">Emails will appear here as they are built.</div></main>
<script>
const board = document.getElementById('board');
const seen = new Map();
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function fit(frame) {
  try {
    const doc = frame.contentDocument;
    const h = Math.max(doc.documentElement.scrollHeight, doc.body ? doc.body.scrollHeight : 0);
    frame.style.height = h + 'px';
    const zoom = parseFloat(getComputedStyle(document.body).getPropertyValue('--zoom'));
    frame.parentElement.style.height = (h * zoom) + 'px';
  } catch (e) {}
}
function note(e) {
  return '<b>' + esc([e.title, e.send].filter(Boolean).join(' · ')) + '</b>' +
    (e.subject ? '<div class="subject">' + esc(e.subject) + '</div>' : '<div class="missing">No subject line yet</div>') +
    (e.preview ? '<div class="preview">' + esc(e.preview) + '</div>' : '<div class="missing">No preview text yet</div>');
}
async function tick() {
  let list;
  try { list = await (await fetch('/state', {cache: 'no-store'})).json(); } catch (e) { return; }
  document.getElementById('count').textContent = list.length ? list.length + (list.length === 1 ? ' email' : ' emails') : '';
  const order = JSON.stringify(list.map((e) => e.flow + '/' + e.file));
  if (board.dataset.order !== order) {
    board.dataset.order = order;
    seen.clear();
    const flows = [];
    for (const e of list) if (!flows.includes(e.flow)) flows.push(e.flow);
    board.innerHTML = list.length ? flows.map((flow) =>
      '<section><h2>' + esc(flow) + '</h2><div class="row">' +
      list.filter((e) => e.flow === flow).map((e) =>
        '<div class="card" data-file="' + esc(e.file) + '"><div class="note"></div><div class="frame"><iframe title="' + esc(e.title) + '"></iframe></div></div>'
      ).join('') + '</div></section>').join('') : '<div class="empty">Emails will appear here as they are built.</div>';
  }
  for (const e of list) {
    const card = board.querySelector('[data-file="' + CSS.escape(e.file) + '"]');
    if (!card) continue;
    const stamp = e.mtime + '|' + e.subject + '|' + e.preview + '|' + e.title;
    if (seen.get(e.file) === stamp) continue;
    seen.set(e.file, stamp);
    card.querySelector('.note').innerHTML = note(e);
    const frame = card.querySelector('iframe');
    frame.onload = () => { fit(frame); setTimeout(() => fit(frame), 600); setTimeout(() => fit(frame), 2500); };
    frame.src = '/emails/' + encodeURIComponent(e.file) + '?v=' + e.mtime;
  }
}
document.getElementById('zoom').addEventListener('input', (ev) => {
  document.body.style.setProperty('--zoom', ev.target.value);
  document.querySelectorAll('iframe').forEach(fit);
});
tick(); setInterval(tick, 1500);
</script></body></html>
"""


def serve(brand_dir, port):
    brand_dir = os.path.abspath(brand_dir)
    os.makedirs(os.path.join(brand_dir, "emails"), exist_ok=True)
    brand = html.escape(os.path.basename(brand_dir.rstrip(os.sep)).replace("-", " ").title())

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=brand_dir, **kwargs)

        def log_message(self, *args):
            pass

        def send(self, body, kind):
            data = body.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            path = urllib.parse.urlparse(self.path).path
            if path in ("/", "/index.html"):
                return self.send(BOARD.replace("__BRAND__", brand), "text/html")
            if path == "/state":
                return self.send(json.dumps(emails(brand_dir)), "application/json")
            return super().do_GET()

        def end_headers(self):
            if not self.path.startswith("/state"):
                self.send_header("Cache-Control", "no-store")
            super().end_headers()

    for candidate in range(port, port + 20):
        try:
            server = http.server.ThreadingHTTPServer(("127.0.0.1", candidate), Handler)
        except OSError:
            continue
        print(f"Flo studio board: http://localhost:{candidate}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        return 0
    print("No free port for the board.", file=sys.stderr)
    return 1


def main(argv):
    if len(argv) < 3 or argv[1] not in ("serve", "list"):
        print(__doc__)
        return 2
    if argv[1] == "list":
        print(json.dumps(emails(argv[2]), indent=1))
        return 0
    port = 4599
    if "--port" in argv:
        port = int(argv[argv.index("--port") + 1])
    return serve(argv[2], port)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
