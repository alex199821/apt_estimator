import sqlite3, sys, tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import read_old_ads, share_old_ads


def fill(folder, numbers, ads=()):
    store = read_old_ads.Store(folder)
    with store.db:
        store.db.executemany("INSERT INTO numbers VALUES(?,?,?)", [(n, k, t) for n, k, t in numbers])
        store.db.executemany("INSERT INTO ads(number, text) VALUES(?,?)", ads)
    store.db.close()
    return Path(folder) / "ads.sqlite"


def test_pack_and_merge(tmp_path):
    ours = fill(tmp_path / "ours", [(10, "tbilisi", "a"), (11, "empty", "a"), (12, "other", "a"), (99, "other", "a")], [(10, "ours")])
    assert share_old_ads.pack(10, 20, tmp_path / "p.tar.gz", ours) == 3
    with tarfile.open(tmp_path / "p.tar.gz") as tar:
        tar.extractall(tmp_path / "server", filter="data")
    folder = tmp_path / "server" / "old-ads" / "data" / "old_ads"
    store = read_old_ads.Store(folder)  # the reader opens the pack and knows what is read
    assert store.done() == {10, 11, 12} and store.known() and store.empty() == [11]
    with store.db:
        store.db.execute("UPDATE numbers SET kind='tbilisi', read_at='b' WHERE number=11")
        store.db.execute("UPDATE numbers SET kind='empty', read_at='b' WHERE number=12")
        store.db.execute("INSERT INTO numbers VALUES(13,'tbilisi','b')")
        store.db.executemany("INSERT INTO ads(number, text) VALUES(?,?)", [(10, "theirs"), (11, "new"), (13, "new")])
    store.copy()
    assert share_old_ads.merge(folder / "ads.copy.sqlite", ours) == (1, 2)
    assert share_old_ads.merge(folder / "ads.copy.sqlite", ours) == (0, 0)
    db = sqlite3.connect(ours)
    assert dict(db.execute("SELECT number, kind FROM numbers")) == {10: "tbilisi", 11: "tbilisi", 12: "other", 13: "tbilisi", 99: "other"}
    assert dict(db.execute("SELECT number, text FROM ads")) == {10: "ours", 11: "new", 13: "new"}
