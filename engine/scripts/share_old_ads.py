"""Shares the reading of ss.ge's old ads with a server, and brings the server's part back. Reads nothing from ss.ge itself.

    .venv/bin/python scripts/share_old_ads.py pack 35200000 36300000 server.tar.gz   what the server needs for these numbers
    .venv/bin/python scripts/share_old_ads.py merge ads_from_server.sqlite            puts the server's ads into ours

The pack holds the two scripts and the numbers already read (no ads), so the server reads nothing twice. Merging can be done
again and again, also while the reader runs here: an ad we have is never overwritten, and an empty page never replaces an ad.
Give merge a finished copy (the server's ads.copy.sqlite), not the file the server is writing to."""
import sqlite3, sys, tarfile, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OURS = ROOT / "data" / "old_ads" / "ads.sqlite"


def pack(first, last, out, ours=OURS):
    with tempfile.TemporaryDirectory() as t:
        path = Path(t) / "ads.sqlite"
        here, new = sqlite3.connect(f"file:{ours}?mode=ro", uri=True), sqlite3.connect(path)
        rows = here.execute("SELECT number, kind, read_at FROM numbers WHERE number >= ? AND number < ?", (first, last)).fetchall()
        with new:
            new.execute("CREATE TABLE numbers(number INTEGER PRIMARY KEY, kind TEXT NOT NULL, read_at TEXT NOT NULL)")
            new.executemany("INSERT INTO numbers VALUES(?,?,?)", rows)
        new.close()
        here.close()
        with tarfile.open(out, "w:gz") as tar:
            for name in ("read_old_ads.py", "bank_words.py"):
                tar.add(ROOT / "scripts" / name, f"old-ads/scripts/{name}")
            tar.add(path, "old-ads/data/old_ads/ads.sqlite")
    return len(rows)


def merge(theirs, ours=OURS):
    """(numbers added, ads added)"""
    theirs = Path(theirs).resolve(strict=True)
    db = sqlite3.connect(ours, timeout=60)
    db.execute("ATTACH ? AS s", (f"{theirs}",))
    if db.execute("PRAGMA s.quick_check").fetchone()[0] != "ok":
        raise SystemExit("the server's file is damaged: nothing was merged")
    count = lambda: [db.execute(f"SELECT COUNT(*) FROM main.{t}").fetchone()[0] for t in ("numbers", "ads")]
    before = count()
    with db:
        db.execute("INSERT OR IGNORE INTO main.ads SELECT * FROM s.ads")
        db.execute("""INSERT INTO main.numbers SELECT number, kind, read_at FROM s.numbers WHERE true
                      ON CONFLICT(number) DO UPDATE SET kind = excluded.kind, read_at = excluded.read_at
                      WHERE main.numbers.kind = 'empty' AND excluded.kind <> 'empty'""")
    after = count()
    db.close()
    return after[0] - before[0], after[1] - before[1]


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "pack":
        print(f"{pack(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]):,} numbers already read are in the pack")
    elif len(sys.argv) == 3 and sys.argv[1] == "merge":
        print("added: {:,} numbers, {:,} Tbilisi flats for sale".format(*merge(sys.argv[2])))
    else:
        sys.exit(__doc__)
