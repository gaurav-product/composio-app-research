"""Inject site/data.json into site/template.html -> index.html (one self-contained page)."""
import json
import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPO = os.getenv("REPO_URL", "https://github.com/gaurav-product/composio-app-research")

data = json.loads((ROOT / "site" / "data.json").read_text())
html = (ROOT / "site" / "template.html").read_text()
html = html.replace("__DATA__", json.dumps(data, separators=(",", ":")).replace("</", "<\\/")).replace("__REPO__", REPO)
(ROOT / "index.html").write_text(html)
print("wrote index.html", len(html) // 1024, "KB")
