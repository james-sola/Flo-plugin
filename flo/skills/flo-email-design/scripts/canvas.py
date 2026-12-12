#!/usr/bin/env python3
"""Lay a brand's emails out as artboards for a Claude design canvas.

    python3 canvas.py flo-studio/<brand>

It writes flo-studio/<brand>/canvas/project/: one artboard file per email (600px wide, at the
height the email really renders) and canvas.json, which places each flow in its own row with
the subject line and preview text on a note above every email. Your Artifact tool then
publishes that folder onto a canvas made from the Design type.

A canvas shows only pictures uploaded to it. The first run prints one UPLOAD line per local
picture: upload each to the canvas, write the links it returns into
flo-studio/<brand>/canvas/uploads.json as {"assets/hero-01.jpg": "/_blob/..."} and run this
again. The emails themselves are not changed.

Standard library only (the email heights use the person's Chrome, as check.py does).
"""
import argparse
import datetime
import html
import json
import os
import re
import shutil
import sys
import tempfile

GAP_X, GAP_Y, NOTE_ROOM, WIDTH = 80, 480, 300, 600
REF = re.compile(
    r"""((?:\b(?:src|poster)\s*=\s*["']|url\(\s*["']?))(?!https?:|data:|#|\{\{|\{%|about:|cid:|/_blob/)([^"')\s>]+)""",
    re.I,
)
STYLE_ATTR = re.compile(r"""\sstyle\s*=\s*(["'])(.*?)\1""", re.S | re.I)
SCRIPT = """<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":%d,"height":%d}}'>
class Component extends DCLogic {
renderVals() {
return {};
}
}
</script>"""


def meta_of(source, name):
    m = re.match(r"\s*<!--\s*flo:\s*(\{.*?\})\s*-->", source, re.S)
    try:
        meta = json.loads(m.group(1)) if m else {}
    except ValueError:
        meta = {}
    meta.setdefault("flow", "Emails")
    meta.setdefault("title", os.path.splitext(name)[0])
    return meta


def heights(folder, paths):
    """Each email's rendered height at 600px, or a safe tall guess when Chrome isn't found."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import check
        binary = check.find_chrome()
    except Exception:
        binary = None
    out = {}
    if not binary:
        return out
    profile = tempfile.mkdtemp(prefix="flo-chrome-")
    try:
        for path in paths:
            try:
                got = check.measure(binary, profile, path, WIDTH)
                if got.get("height"):
                    out[path] = int(got["height"])
            except Exception:
                pass
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    return out


def live_tags(text):
    """Klaviyo tags would read as canvas fields, so show what the reader will see instead."""
    def fill(m):
        tag = m.group(1)
        default = re.search(r"default\s*:\s*['\"]([^'\"]*)['\"]", tag)
        if default:
            return default.group(1)
        if "address" in tag:
            return "Your company address"
        return ""
    text = re.sub(r"\{\{\s*(.*?)\s*\}\}", fill, text, flags=re.S)
    text = re.sub(r"""href\s*=\s*(["'])\s*\{%.*?%\}\s*\1""", 'href="#"', text, flags=re.S)
    text = re.sub(r"\{%.*?%\}", "", text, flags=re.S)
    return text.replace("{{", "{ {")


def artboard(source, meta, height, link):
    css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", source, re.S | re.I))
    body = re.search(r"<body[^>]*>(.*)</body>", source, re.S | re.I)
    body = body.group(1) if body else source
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    body = re.sub(r"<(script|style)\b.*?</\1>", "", body, flags=re.S | re.I)
    body = live_tags(body)
    css = css.replace("{{", "{ {")

    # A picture named in an inline style has to move to a stylesheet rule on a canvas.
    rules = []

    def lift(m):
        keep, moved = [], []
        for decl in re.split(r";(?![^(]*\))", m.group(2)):
            (moved if "url(" in decl else keep).append(decl.strip())
        moved = [d for d in moved if d]
        if not moved:
            return m.group(0)
        mark = "flo-bg-%d" % (len(rules) + 1)
        rules.append('[data-flo-bg="%s"]{%s}' % (mark, ";".join(moved)))
        kept = "; ".join(d for d in keep if d)
        return (' style="%s"' % kept if kept else "") + ' data-flo-bg="%s"' % mark

    body = STYLE_ATTR.sub(lift, body)
    css = css + "\n" + "\n".join(rules)

    missing = []

    def swap(m):
        ref = m.group(2)
        key = re.sub(r"^(\.\./|\./)+", "", ref.split("?")[0].split("#")[0])
        if key in link:
            return m.group(1) + link[key]
        missing.append(key)
        return m.group(0)

    body = REF.sub(swap, body)
    css = REF.sub(swap, css)
    title = html.escape(str(meta.get("title", "Email")))
    page = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>%s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<style>
%s
</style>
</helmet>
<div style="width: %dpx; min-height: %dpx">
%s
</div>
</x-dc>
%s
</body>
</html>
""" % (title, css.strip(), WIDTH, height, body.strip(), SCRIPT % (WIDTH, height))
    return page, missing


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("folder", help="the brand's folder, flo-studio/<brand>")
    parser.add_argument("--title", help="the canvas's title (default: '<Brand> emails')")
    args = parser.parse_args()

    emails_dir = os.path.join(args.folder, "emails")
    if not os.path.isdir(emails_dir):
        sys.exit("No emails folder at %s" % emails_dir)
    names = sorted(n for n in os.listdir(emails_dir) if n.endswith(".html"))
    if not names:
        sys.exit("No emails in %s yet" % emails_dir)
    out_dir = os.path.join(args.folder, "canvas")
    project = os.path.join(out_dir, "project")
    os.makedirs(project, exist_ok=True)

    uploads_path = os.path.join(out_dir, "uploads.json")
    link = {}
    if os.path.exists(uploads_path):
        with open(uploads_path, encoding="utf-8") as f:
            link = {k.lstrip("./"): v for k, v in json.load(f).items() if isinstance(v, str) and v}

    paths = [os.path.join(emails_dir, n) for n in names]
    tall = heights(args.folder, paths)
    emails, missing = [], []
    for name, path in zip(names, paths):
        with open(path, encoding="utf-8") as f:
            source = f.read()
        meta = meta_of(source, name)
        height = max(tall.get(path, 2400), 300)
        page, lacking = artboard(source, meta, height, link)
        missing += lacking
        emails.append({"file": os.path.splitext(name)[0] + ".dc.html", "meta": meta, "height": height, "page": page})

    missing = sorted(set(missing))
    if missing:
        for key in missing:
            print("UPLOAD %s" % os.path.abspath(os.path.join(args.folder, key)))
        print("\nUpload each picture to the canvas, write the links into %s as" % uploads_path)
        print('{"%s": "<its link>", ...} and run this again.' % missing[0])
        sys.exit(2)

    # Keep whatever the canvas already holds (moved frames, the person's notes) when re-running:
    # save the canvas's current canvas.json into canvas/project/ first.
    index_path = os.path.join(project, "canvas.json")
    index = {}
    if os.path.exists(index_path):
        try:
            with open(index_path, encoding="utf-8") as f:
                index = json.load(f)
        except ValueError:
            index = {}
    brand = os.path.basename(os.path.abspath(args.folder)).replace("-", " ").title()
    index.setdefault("v", 3)
    index.setdefault("createdOnFiles", {"v": 1, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
    index["title"] = args.title or index.get("title") or "%s emails" % brand
    index.setdefault("launch", {"view": "canvas"})
    index.setdefault("pages", [])
    index.setdefault("designSystems", [])
    boards = index.setdefault("boards", {})
    order = index.setdefault("order", [])
    notes = index.setdefault("notes", {})

    flows = []
    for email in emails:
        flow = str(email["meta"].get("flow"))
        if flow not in flows:
            flows.append(flow)
    y = 0
    if boards:
        y = max(b.get("y", 0) + b.get("h", 0) for b in boards.values()) + GAP_Y
    for flow in flows:
        row = [e for e in emails if str(e["meta"].get("flow")) == flow]
        fresh = [e for e in row if e["file"] not in boards]
        x = 0
        placed = [boards[e["file"]] for e in row if e["file"] in boards]
        if placed:
            row_y = min(b.get("y", 0) for b in placed)
            x = max(b.get("x", 0) + b.get("w", WIDTH) for b in placed) + GAP_X
        else:
            row_y = y
        for email in row:
            meta = email["meta"]
            name = "%s %s: %s" % (flow, meta.get("order", ""), meta.get("title", ""))
            name = re.sub(r"\s+", " ", name).replace(" :", ":").strip()
            if email["file"] in boards:
                boards[email["file"]].update({"h": email["height"], "title": name})
            else:
                boards[email["file"]] = {"x": x, "y": row_y, "w": WIDTH, "h": email["height"], "title": name}
                x += WIDTH + GAP_X
            if email["file"] not in order:
                order.append(email["file"])
            board = boards[email["file"]]
            note_id = "flo-" + re.sub(r"[^A-Za-z0-9_-]", "-", os.path.splitext(email["file"])[0])[:30]
            text = "Subject: %s\nPreview: %s" % (meta.get("subject", ""), meta.get("preview", ""))
            if note_id in notes:
                notes[note_id]["text"] = text
            else:
                notes[note_id] = {"x": board["x"], "y": board["y"] - NOTE_ROOM, "w": WIDTH, "text": text, "size": "l", "fill": "gray"}
        if fresh and not placed:
            y = row_y + max(e["height"] for e in row) + GAP_Y

    for email in emails:
        with open(os.path.join(project, email["file"]), "w", encoding="utf-8") as f:
            f.write(email["page"])
        print("ARTBOARD project/%s  %dx%d" % (email["file"], WIDTH, email["height"]))
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=1)
    print("INDEX project/canvas.json  title: %s" % index["title"])
    print("\nPublish %s onto the canvas with your Artifact tool: canvas.json and every artboard." % project)


if __name__ == "__main__":
    main()
