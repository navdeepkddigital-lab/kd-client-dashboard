"""
Builds one dashboard page per client into dist/<client-id>/index.html,
with that client's data placed inside the page. The workflow then locks
each page with a password before publishing.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    template = (ROOT / "site" / "template.html").read_text()
    clients = json.loads((ROOT / "config" / "clients.json").read_text())
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    built = 0
    for client in clients:
        src = ROOT / "build" / "data" / client["id"] / "gsc.json"
        if not src.exists() and "--sample" in sys.argv:
            src = ROOT / "site" / "sample" / f"{client['id']}.json"
        if not src.exists():
            print(f"Skipping {client['name']}: no data file")
            continue
        data = src.read_text()
        # Keep the JSON safe inside a <script> tag.
        safe = data.replace("</", "<\\/")
        page = template.replace("__DATA__", safe).replace("__TITLE__", client["name"] + " · Growth dashboard")
        out = dist / client["id"]
        out.mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(page)
        built += 1
        print(f"Built dist/{client['id']}/index.html")
    if not built:
        sys.exit("No dashboards were built.")
    (dist / "index.html").write_text(
        '<!DOCTYPE html><meta charset="utf-8"><meta name="robots" content="noindex, nofollow">'
        "<title>KD Digital</title><p style=\"font-family:sans-serif\">KD Digital</p>"
    )
    (dist / "robots.txt").write_text("User-agent: *\nDisallow: /\n")


if __name__ == "__main__":
    main()
