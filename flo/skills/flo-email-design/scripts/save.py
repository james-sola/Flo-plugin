#!/usr/bin/env python3
"""Save a brand's emails from the local board into Flo, ready for Klaviyo and Figma.

    python3 save.py flo-studio/<brand> --to "<upload_url from the save_emails tool>"
    python3 save.py flo-studio/<brand> --to "<upload_url>" --only 02-mechanism.html

For each emails/*.html it uploads the pictures the email names by a local path, swaps in
their links, and posts the email. Flo saves it on the brand's board and answers with its
email_id, which is printed and remembered in .flo-saved.json: saving the same file again
makes the next version of the same email. Nothing is sent or scheduled.

Standard library only.
"""
import argparse
import hashlib
import json
import mimetypes
import os
import re
import sys
import urllib.error
import urllib.request

MAX_ASSET = 4_400_000
REF = re.compile(
    r"""((?:\b(?:src|poster)\s*=\s*["']|url\(\s*["']?))(?!https?:|data:|#|\{\{|\{%|about:|cid:)([^"')\s>]+)""",
    re.I,
)


def post(url, body, content_type):
    headers = {"content-type": content_type, "user-agent": "flo-plugin-save/1"}
    bypass = os.environ.get("FLO_SAVE_BYPASS")  # Flo's own test sites only
    if bypass:
        headers["x-vercel-protection-bypass"] = bypass
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=280) as response:
            return response.status, json.loads(response.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as error:
        text = error.read().decode("utf-8", "replace")
        try:
            return error.code, json.loads(text)
        except ValueError:
            return error.code, {"error": text[:300] or error.reason}
    except (urllib.error.URLError, TimeoutError) as error:
        return 0, {"error": "Could not reach Flo: %s" % error}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("folder", help="the brand's folder, flo-studio/<brand>")
    parser.add_argument("--to", required=True, help="upload_url from the save_emails tool")
    parser.add_argument("--only", action="append", default=[], help="save just this email file")
    args = parser.parse_args()

    emails_dir = os.path.join(args.folder, "emails")
    if not os.path.isdir(emails_dir):
        sys.exit("No emails folder at %s" % emails_dir)
    memory_path = os.path.join(args.folder, ".flo-saved.json")
    memory = {"assets": {}, "emails": {}}
    if os.path.exists(memory_path):
        try:
            with open(memory_path, encoding="utf-8") as handle:
                memory.update(json.load(handle))
        except ValueError:
            pass

    def remember():
        with open(memory_path, "w", encoding="utf-8") as handle:
            json.dump(memory, handle, indent=2)

    names = sorted(name for name in os.listdir(emails_dir) if name.endswith(".html"))
    if args.only:
        wanted = {os.path.basename(name) for name in args.only}
        names = [name for name in names if name in wanted]
    if not names:
        sys.exit("No emails to save in %s" % emails_dir)

    failed = 0
    for name in names:
        path = os.path.join(emails_dir, name)
        with open(path, encoding="utf-8") as handle:
            html = handle.read()
        problems = []

        def hosted(match):
            ref = match.group(2)
            local = os.path.normpath(os.path.join(emails_dir, ref.split("?")[0].split("#")[0]))
            if not os.path.isfile(local):
                problems.append("%s is not a file" % ref)
                return match.group(0)
            with open(local, "rb") as picture:
                data = picture.read()
            if len(data) > MAX_ASSET:
                problems.append("%s is over 4 MB: save it smaller (a JPEG at 2000px wide is plenty)" % ref)
                return match.group(0)
            digest = hashlib.sha256(data).hexdigest()
            link = memory["assets"].get(digest)
            if not link:
                kind = mimetypes.guess_type(local)[0] or "application/octet-stream"
                if not kind.startswith("image/"):
                    kind = "application/octet-stream"
                status, answer = post(args.to, data, kind)
                link = answer.get("url")
                if status != 200 or not link:
                    problems.append("%s: %s" % (ref, answer.get("error", "upload failed (%s)" % status)))
                    return match.group(0)
                memory["assets"][digest] = link
                remember()
            return match.group(1) + link

        html = REF.sub(hosted, html)
        if problems:
            failed += 1
            print("NOT SAVED %s" % name)
            for problem in problems:
                print("  - %s" % problem)
            continue

        body = {"html": html}
        if memory["emails"].get(name):
            body["email_id"] = memory["emails"][name]
        status, answer = post(args.to, json.dumps(body).encode("utf-8"), "application/json")
        if status == 409 and "email_id" in body:
            # Flo has changed that email since: this one is saved as a new email beside it.
            body.pop("email_id")
            status, answer = post(args.to, json.dumps(body).encode("utf-8"), "application/json")
        if status != 200 or not answer.get("email_id"):
            failed += 1
            print("NOT SAVED %s" % name)
            print("  - %s" % answer.get("error", "Flo answered %s" % status))
            if status == 401:
                break
            continue
        memory["emails"][name] = answer["email_id"]
        remember()
        print(
            "SAVED %s  email_id=%s  version=%s  %s"
            % (name, answer["email_id"], answer.get("revision", "?"), answer.get("link", ""))
        )

    if failed:
        sys.exit("%d email(s) not saved. Fix the lines above and run this again." % failed)


if __name__ == "__main__":
    main()
