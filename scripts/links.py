"""Markdown links for flats, taken from data/bank_valuations.json, so a link in a message is never typed by hand.
Usage: .venv/bin/python scripts/links.py apt_078 new_074 ..."""
import json, sys
from pathlib import Path
M = {a["blind_key"]: a for a in json.loads((Path(__file__).resolve().parents[1] / "data/bank_valuations.json").read_text())["apartments"]}
for k in sys.argv[1:]:
    a = M.get(k)
    print(f"[{k}]({a['url']})" if a and a.get("url") else f"{k} (no link)")
