"""Every ss.ge street in Tbilisi matched to myhome's street table, once, into data/ss_myhome_streets.json.

ss.ge and myhome write streets differently ("ო.ლორთქიფანიძის ქ." against "ლორთქიფანიძე ო") and sometimes file them under
different neighbourhoods (ss.ge's Samgori "მოსკოვის გამზ." is myhome's Moscow Ave). The streets come from the ss.ge ads
the reader saved (data/old_ads/ads.sqlite, opened read-only); each is matched by streets.match in myhome's neighbourhood
of the same name, else looked for in the other neighbourhoods of its district (streets.match_anywhere). No AI, no prices.

Usage: .venv/bin/python scripts/ss_streets.py
"""
import collections
import json
import sqlite3
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from apartment_estimator import myhome, streets  # noqa: E402


def _ka_names():
    """ss.ge's neighbourhood names in English, read (not run: importing it rebuilds the flat files) from
    scripts/build_bank_dataset.py."""
    import ast
    tree = ast.parse((ROOT / "scripts" / "build_bank_dataset.py").read_text())
    node = next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "KA_NAMES")
    return ast.literal_eval(node.value)


# ss.ge's neighbourhoods that build_bank_dataset.py does not name, under myhome's names
KA_NAMES = _ka_names() | {"ავლაბარი": "Avlabari", "დიღომი 1-9": "Digomi 1-9", "ავჭალა": "Avchala", "აფრიკის დას": "Africa",
                          "ზაჰესი": "Zahesi", "ვეძისი": "Vedzisi", "ლილო": "Lilo", "კუკია": "Kukia",
                          "კონიაკის დას.": "Koniaki dasakhleba", "ორხევი": "Orkhevi", "სვანეთის უბანი": "Svanetis ubani",
                          "აეროპორტის დას.": "Airport dasakhleba", "ლოტკინი": "Lotkini", "აბანოთუბანი": "Abanotubani",
                          "თბილისის ზღვა": "Tbilisi sea", "სოფ. გლდანი": "Gldani village", "თხინვალა": "Tkhinvali",
                          "თხინვალი": "Tkhinvali", "გლდანულა": "Gldanula"}

OUT = ROOT / "data" / "ss_myhome_streets.json"


def ss_streets():
    """{(ss.ge neighbourhood, street): {"ss_street_id", "ads"}} from the saved ss.ge ads in Tbilisi."""
    db = sqlite3.connect(f"file:{ROOT / 'data/old_ads/ads.sqlite'}?mode=ro", uri=True)
    found = collections.defaultdict(lambda: {"ss_street_id": None, "ads": 0})
    for (blob,) in db.execute("select ad from ads"):
        try:
            blob = zlib.decompress(blob)
        except Exception:
            pass
        a = json.loads(blob)["address"]
        if a.get("cityId") != 95 or not a.get("streetTitle"):
            continue
        x = found[(a.get("subdistrictTitle"), a["streetTitle"])]
        x["ss_street_id"], x["ads"] = a.get("streetId"), x["ads"] + 1
    return found


def main():
    names = {v: k for k, v in myhome.URBAN_IDS.items()}
    out = {}
    for (place, street), x in sorted(ss_streets().items(), key=lambda kv: -kv[1]["ads"]):
        urban_id = myhome.URBAN_IDS.get(KA_NAMES.get(place, place or "").lower())
        m = streets.match(urban_id, street) if urban_id else {"street_id": None, "how": "none"}
        row = {"ss_neighbourhood": place, "ss_street": street, **x, "urban_id": urban_id,
               "urban": names.get(urban_id), "how": m["how"] if urban_id else "no myhome neighbourhood"}
        if m.get("street_id"):
            row |= {"street_id": m["street_id"], "myhome_street": m["name"], "myhome_ads": streets._listings(urban_id, m["street_id"]),
                    "others": m["candidates"][1:4] if m["how"] == "several" else []}
        else:
            row["elsewhere"] = [{"urban_id": u, "urban": names.get(u), "street_id": sid, "myhome_street": n, "myhome_ads": ads}
                                for u, sid, n, ads in streets.match_anywhere(street, district_of=urban_id)[:3]]
            if row["elsewhere"]:
                row["how"] = "other neighbourhood" if urban_id else "no myhome neighbourhood"
            elif urban_id:  # the same name in another district: often another street of that name, for a person to check
                row["far"] = [{"urban_id": u, "urban": names.get(u), "street_id": sid, "myhome_street": n, "myhome_ads": ads}
                              for u, sid, n, ads in streets.match_anywhere(street)[:3]]
                if row["far"]:
                    row["how"] = "other district (check)"
        out[f"{place}|{street}"] = row
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    rows = list(out.values())
    print(f"{len(rows)} ss.ge streets, {sum(r['ads'] for r in rows)} ads → {OUT.relative_to(ROOT)}")
    for how, n in collections.Counter(r["how"] for r in rows).most_common():
        ads = sum(r["ads"] for r in rows if r["how"] == how)
        print(f"  {how:24s} {n:5d} streets  {ads:6d} ads ({ads / sum(r['ads'] for r in rows):.0%})")


if __name__ == "__main__":
    main()
