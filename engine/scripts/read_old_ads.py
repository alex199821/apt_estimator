"""Reads ss.ge's ads of 2026 by their numbers, live and expired ones, and keeps the Tbilisi flats for sale. No AI, no cost.

    .venv/bin/python scripts/read_old_ads.py               start, or go on where it stopped
    .venv/bin/python scripts/read_old_ads.py --hours 8     the same, and stop after 8 hours
    .venv/bin/python scripts/read_old_ads.py --status      how far it is (also while it runs)
    Ctrl+C                                                 stop; everything read is saved

Progress: every number read and every Tbilisi flat for sale is written to data/old_ads/ads.sqlite every 2 seconds. A number
counts as read only once it is written there, so a crash, a lost connection or an empty battery costs 2 seconds of work
at most, and the next start goes on with the numbers that are left. A second copy of the file is made every 30 minutes.

Speed: at most 7 pages a second (on 14 Dec 2026 ss.ge answered "429, too many" at about 11 a second). Every such refusal
lowers this limit to 70% of the speed at which it came, and the lower limit is kept for the next starts too.

Errors: it starts with 3 readers and adds one at a time while all goes well (--readers, at most 10). On an error it
halves them and waits, longer each time, or as long as ss.ge asks. Without internet it waits until the connection is
back. When ss.ge refuses us again and again it stops and says so; it never tries to get around a refusal. A page that
is neither an ad nor ss.ge's own "no such ad" page is an error, never a read number.

Empty pages: ss.ge has spells of a few minutes in which it shows some real ads as "no such ad" (14 Dec 2026: 17% of the
numbers are empty, up to 30% in a spell; not caused by our speed). Such a number is saved as "empty" and asked once more
at a later start, after all new numbers: a new number gives more than a second look. Empty twice is saved as "gone"."""
import argparse, array, collections, csv, fcntl, html, itertools, json, os, queue, random, re, shutil, signal, socket, sqlite3
import statistics, subprocess, sys, threading, time, zlib
from datetime import datetime
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bank_words

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://home.ss.ge"
FIRST, LAST, SEED = 34_100_000, 37_660_000, 2026  # January 2026 to 14 December 2026, in a fixed random order
TBILISI = 95
START_READERS, MOST_PER_SECOND, LEAST_PER_SECOND = 3, 7.0, 0.5
SAVE_EVERY, COPY_EVERY, SAY_EVERY = 2, 1800, 30  # seconds
WAITS = [60, 180, 600, 1200, 1800]  # seconds to wait after the 1st, 2nd ... refusal; after the last one it stops
CALM = 300  # pages without trouble after which the waits start from the beginning
PAGE_LIMIT = 60  # seconds one page may take in all
TRIES = 4  # tries for one number in one run; then it is left for the next start
EMPTY_IN_A_ROW = 7  # one number in six is empty: after 7 in a row an ad that is known to exist is opened as a check
PRIVATE = re.compile(r"phone|^user|agency|contact|company", re.I)  # sellers' data is not kept
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/143.0 Safari/537.36")
TITLE = re.compile(r"<title[^>]*>(.*?)</title>", re.S)
DATA = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)


class Refused(Exception):
    """ss.ge does not want to answer (403, 429, 503, a bot check, or a page we do not know)."""
    wait = 0  # seconds, when ss.ge says how long


class Trouble(Exception):
    """A page that did not come through (a timeout, a broken connection, a server error)."""


# ---------------------------------------------------------------- one page

def read_number(client, site, number):
    """("empty" | "other" | "sale" | "tbilisi", the ad or None). Only the first lines are loaded unless it is a flat for sale."""
    began = time.monotonic()
    try:
        with client.stream("GET", f"{site}/ka/udzravi-qoneba/{number}") as r:
            if r.status_code in (404, 410):
                return "empty", None
            if r.status_code in (401, 403, 429, 503) or "cf-mitigated" in r.headers:
                e = Refused(f"answer {r.status_code}")
                asked = r.headers.get("retry-after", "")
                e.wait = min(int(asked), 7200) if asked.isdigit() else 0
                raise e
            if r.status_code != 200:
                raise Trouble(f"answer {r.status_code}")
            page, title = "", None
            parts = r.iter_text(1024)  # one reader for the whole page: a second one fails
            for part in parts:
                page += part
                if time.monotonic() - began > PAGE_LIMIT:
                    raise Trouble("the page took too long")
                if title is None:
                    found = TITLE.search(page)
                    if not found:
                        continue
                    title = html.unescape(found.group(1)).strip()
                    kind = kind_of(title, number)
                    if kind != "sale":
                        return kind, None
            if title is None:
                raise Refused("a page without a title")
    except httpx.HTTPError as e:
        raise Trouble(type(e).__name__) from e
    found = DATA.search(page)
    try:
        ad = json.loads(found.group(1))["props"]["pageProps"]["applicationData"]
        assert int(ad["applicationId"]) == number
    except Exception as e:
        raise Trouble("the ad's data is cut off") from e
    if (ad.get("address") or {}).get("cityId") != TBILISI:
        return "sale", None
    return "tbilisi", {k: v for k, v in ad.items() if not PRIVATE.search(k) and v not in (None, False, "", [], {})}


def kind_of(title, number):
    """What the title says: "იყიდება 3 ოთახიანი ბინა დიღმის მასივში - 34441614 | ss.ge"."""
    if re.search(rf"\b{number}\b", title):
        return "sale" if "იყიდება" in title and "ბინა" in title else "other"
    if title.startswith("ss.ge |"):
        return "empty"
    raise Refused(f"an unknown page: {title[:60]!r}")


def without_phones(text):
    return re.sub(r"(?<!\d)(\+?995)?[ -]?5\d\d([ -]?\d){6}(?!\d)", "(phone)", text)


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    return without_phones(x) if isinstance(x, str) else x


def text_of(ad):
    d = ad.get("description") or {}
    return "\n".join(dict.fromkeys(str(d.get(k)) for k in ("ka", "en", "ru", "text") if d.get(k)))


# ---------------------------------------------------------------- what is saved

class Store:
    def __init__(self, folder, say=print):
        self.folder, self.say = Path(folder), say
        self.folder.mkdir(parents=True, exist_ok=True)
        self.path = self.folder / "ads.sqlite"
        self.mend()
        self.db = sqlite3.connect(self.path, timeout=30)
        # written through to the disk at every save, so that also a power cut loses nothing
        self.db.executescript("""PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; PRAGMA fullfsync=1;
            CREATE TABLE IF NOT EXISTS numbers(number INTEGER PRIMARY KEY, kind TEXT NOT NULL, read_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS settings(name TEXT PRIMARY KEY, value REAL);
            CREATE TABLE IF NOT EXISTS ads(number INTEGER PRIMARY KEY, posted TEXT, status TEXT, m2 REAL, floor TEXT,
                floors TEXT, place TEXT, photos INTEGER, speaks_of_bank INTEGER, bank_figure REAL, text TEXT, ad BLOB);""")
        self.db.commit()

    def mend(self):
        """When the file is damaged, put it aside and go on from the second copy."""
        if not self.path.exists():
            return
        try:
            db = sqlite3.connect(self.path, timeout=30)
            good = db.execute("PRAGMA quick_check").fetchone()[0] == "ok"
            db.close()
        except sqlite3.DatabaseError as e:
            if "locked" in str(e):
                raise
            good = False
        if good:
            return
        aside = f"damaged-{datetime.now():%d%b-%H%M%S}"
        for end in ("", "-wal", "-shm"):
            old = Path(f"{self.path}{end}")
            if old.exists():
                old.rename(self.folder / f"{aside}.sqlite{end}")
        copy = self.folder / "ads.copy.sqlite"
        if copy.exists():
            shutil.copy(copy, self.path)
        self.say(f"the save file was damaged: it is kept as {aside}.sqlite, "
                 + ("going on from the second copy" if copy.exists() else "and there was no copy yet: starting new"))

    def done(self):
        return {n for n, in self.db.execute("SELECT number FROM numbers")}

    def empty(self):
        return [n for n, in self.db.execute("SELECT number FROM numbers WHERE kind = 'empty'")]

    def known(self):
        """The last three ads seen."""
        return [n for n, in self.db.execute("SELECT number FROM numbers WHERE kind NOT IN ('empty', 'gone') ORDER BY read_at DESC LIMIT 3")]

    def limit(self, value=None):
        """The speed limit learned from ss.ge's refusals."""
        if value is not None:
            with self.db:
                self.db.execute("INSERT OR REPLACE INTO settings VALUES('per_second_refused', ?)", (value,))
        return next((v for v, in self.db.execute("SELECT value FROM settings WHERE name = 'per_second_refused'")), None)

    def save(self, rows):
        """All of them or none (one transaction). rows: (number, kind, ad)."""
        now = datetime.now().isoformat(timespec="seconds")
        with self.db:
            for number, kind, ad in rows:
                if ad:
                    try:
                        row = self.row(number, ad)
                    except Exception as e:  # one strange ad must not end the night; it stays unread
                        self.say(f"ad {number} could not be saved: {type(e).__name__}: {e}")
                        continue
                    self.db.execute("INSERT OR REPLACE INTO ads VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", row)
                self.db.execute("INSERT OR REPLACE INTO numbers VALUES(?,?,?)", (number, kind, now))

    @staticmethod
    def row(number, ad):
        text, place = text_of(ad), ad.get("address") or {}
        try:
            m2 = float(str(ad.get("totalArea")).replace(",", "."))
        except ValueError:
            m2 = None
        ad = {k: clean(v) if k in ("description", "comment", "title", "metaTitle") else v for k, v in ad.items()}
        return (number, str(ad.get("orderDate"))[:10], ad.get("status"), m2, str(ad.get("floor") or ""),
                str(ad.get("floors") or ""), ", ".join(str(place[k]) for k in ("subdistrictTitle", "streetTitle", "streetNumber")
                                                       if place.get(k)),
                len(ad.get("appImages") or []), int(bank_words.wide(text)), bank_words.clear(text, m2),
                without_phones(text), zlib.compress(json.dumps(ad, ensure_ascii=False).encode()))

    def copy(self):
        """A second copy of everything, made beside and then put in place, so that a good one always exists."""
        new = self.folder / "ads.copy.new"
        new.unlink(missing_ok=True)
        with sqlite3.connect(new) as other:
            self.db.backup(other)
        other.close()
        new.replace(self.folder / "ads.copy.sqlite")

    def counts(self):
        one = lambda q: self.db.execute(q).fetchone()[0]
        return {"read": one("SELECT COUNT(*) FROM numbers"), "flats": one("SELECT COUNT(*) FROM ads"),
                "speak": one("SELECT COALESCE(SUM(speaks_of_bank), 0) FROM ads"),
                "figure": one("SELECT COUNT(bank_figure) FROM ads"),
                "different": one("SELECT COUNT(*) FROM (SELECT DISTINCT round(m2), floor, floors, place FROM ads "
                                 "WHERE bank_figure IS NOT NULL)")}

    def export(self):
        """The ads that speak of a bank valuation, as a table to open in Numbers or Excel."""
        out = self.folder / "found.csv"
        new = self.folder / f"found.{os.getpid()}.new"
        with open(new, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["link", "posted", "status", "m2", "floor", "floors", "place", "photos", "bank figure (to be checked)", "text"])
            for n, *rest in self.db.execute("SELECT number, posted, status, m2, floor, floors, place, photos, bank_figure, text "
                                            "FROM ads WHERE speaks_of_bank ORDER BY bank_figure IS NULL, posted"):
                w.writerow([f"{SITE}/ka/udzravi-qoneba/{n}", *rest])
        new.replace(out)
        return out


# ---------------------------------------------------------------- how fast

class Pace:
    """How many readers may work now, and until when all of them wait."""

    def __init__(self, most, say, second=1.0, per_second=None):
        self.most, self.say, self.second = most, say, second  # second: shorter in the tests
        self.per_second, self.starts = min(per_second or MOST_PER_SECOND, MOST_PER_SECOND), collections.deque()
        self.lock = threading.Lock()
        self.allowed, self.wait_until, self.next_start = min(START_READERS, most), 0.0, 0.0
        self.calm, self.refusals, self.cuts, self.cut_at, self.give_up = 0, 0, 0, 0.0, None
        self.times, self.usual, self.errors, self.bad = collections.deque(maxlen=60), None, 0, collections.deque(maxlen=50)

    def may_start(self, reader):
        with self.lock:
            now = time.monotonic()
            if reader >= self.allowed or now < self.wait_until or now < self.next_start:
                return False
            self.next_start = now + self.second / self.per_second
            self.starts.append(now)
            while now - self.starts[0] > 60 * self.second:
                self.starts.popleft()
            return True

    def good(self, seconds):
        with self.lock:
            self.calm += 1
            self.bad.append(0)
            self.times.append(seconds)
            if self.calm >= CALM:
                self.refusals = self.cuts = 0
            if len(self.times) == self.times.maxlen and self.calm % 60 == 0:
                typical = statistics.median(self.times)
                self.usual = min(self.usual or typical, typical)
                if typical > max(3 * self.usual, 2.0) and self.allowed > 1:
                    self._cut(f"ss.ge answers slowly ({typical:.1f} s a page)", 10)
                elif self.allowed < self.most:
                    self.allowed += 1

    def _cut(self, why, wait):
        now = time.monotonic()
        self.cut_at, self.allowed, self.calm = now, max(1, self.allowed // 2), 0
        self.wait_until = max(self.wait_until, now + wait * self.second)
        self.times.clear()
        self.bad.clear()
        self.say(f"{why}: {self.allowed} reader{'s' * (self.allowed > 1)} from now on, waiting {wait:.0f} s")

    def trouble(self, why, began):
        """One lost page is tried again later; three of the last 50 slow everything down."""
        with self.lock:
            self.errors += 1
            self.calm = 0
            if began < self.cut_at:  # asked for before the last cut: the same trouble, not a new one
                return
            self.bad.append(1)
            if sum(self.bad) >= 3:
                self._cut(f"pages do not come through ({why})", min(15 * 2 ** self.cuts, 300))
                self.cuts += 1

    def refused(self, why, began, asked=0, too_fast=True):
        with self.lock:
            self.errors += 1
            self.calm = 0
            if began < self.cut_at:
                return
            if self.refusals >= len(WAITS):
                self.give_up = f"ss.ge refused us {self.refusals + 1} times ({why})"
                return
            if not too_fast:  # a weak spell of ss.ge's own: wait, but it says nothing about our speed
                self._cut(f"a weak spell of ss.ge ({why})", WAITS[self.refusals])
                self.refusals += 1
                return
            speed = len(self.starts) / max((self.starts[-1] - self.starts[0]) / self.second, 10) if self.starts else self.per_second
            self.per_second = round(max(LEAST_PER_SECOND, .7 * min(speed, self.per_second)), 2)
            self._cut(f"ss.ge refuses ({why}); at most {self.per_second:g} pages a second from now on", max(asked, WAITS[self.refusals]))
            self.refusals += 1

    def restart(self):
        with self.lock:
            self.allowed, self.wait_until, self.calm = min(START_READERS, self.most), 0.0, 0
            self.times.clear()
            self.bad.clear()


def online():
    for host in (("1.1.1.1", 443), ("8.8.8.8", 443), ("9.9.9.9", 443)):
        try:
            socket.create_connection(host, timeout=4).close()
            return True
        except OSError:
            continue
    return False


# ---------------------------------------------------------------- the run

class Run:
    def __init__(self, args, say):
        self.args, self.say = args, say
        self.store = Store(args.folder, say)
        self.pace = Pace(args.readers, say, args.second, args.per_second or self.store.limit())
        self.stop, self.offline = threading.Event(), threading.Event()
        self.results, self.again, self.later = queue.Queue(), queue.Queue(), queue.Queue()
        self.numbers_lock, self.tries = threading.Lock(), collections.Counter()
        self.client, self.in_hand, self.order_over, self.left_over = self.new_client(), 0, False, 0

    def new_client(self):
        return httpx.Client(headers={"User-Agent": UA, "Accept-Encoding": "gzip"}, follow_redirects=True,
                            timeout=httpx.Timeout(20, connect=10),
                            limits=httpx.Limits(max_connections=self.args.readers + 2, max_keepalive_connections=self.args.readers))

    def plan(self):
        order = array.array("i", range(self.args.first, self.args.last))
        random.Random(SEED).shuffle(order)  # always the same order: every start sees the same list
        done = self.store.done()
        self.total, self.before = len(order), len(done)
        self.known = collections.deque(self.store.known(), maxlen=3)
        new = [n for n in order if n not in done] if done else order
        self.second_look = set(self.store.empty())
        self.order = itertools.chain(new, [n for n in order if n in self.second_look] if self.second_look else [])

    def take(self):
        """The next number, or None when there is none at this moment."""
        with self.numbers_lock:
            n = self.again.get_nowait() if not self.again.empty() else next(self.order, None)
            if n is None:
                self.order_over = True
                if self.later.empty():
                    return None
                n = self.later.get_nowait()
            self.in_hand += 1
            return n

    def put_back(self):
        """Called when the number taken is dealt with: its result, or the number itself, is already in a queue."""
        with self.numbers_lock:
            self.in_hand -= 1

    def finished(self):
        with self.numbers_lock:
            return self.order_over and not self.in_hand and self.again.empty() and self.later.empty() and self.results.empty()

    def reader(self, me):
        """A reader never keeps a number while it waits: a paused reader would hold the whole run up."""
        while not self.stop.is_set():
            number = None
            if not self.offline.is_set() and self.pace.may_start(me):
                number = self.take()
            if number is None:
                self.stop.wait(0.05 * self.args.second)
                continue
            began = time.monotonic()
            try:
                kind, ad = read_number(self.client, self.args.site, number)
                self.pace.good(time.monotonic() - began)
                self.results.put((number, kind, ad))
            except Refused as e:
                self.pace.refused(str(e), began, e.wait)
                self.again.put(number)
            except Exception as e:  # a page that did not come through, or a fault of ours: never the end of the run
                if not self.args.online():
                    self.offline.set()
                    self.again.put(number)
                else:
                    self.pace.trouble(str(e) if isinstance(e, Trouble) else f"{type(e).__name__}: {e}", began)
                    self.tries[number] += 1
                    if self.tries[number] < TRIES:
                        self.later.put(number)
                    else:
                        self.left_over += 1
            finally:
                self.put_back()

    def wait_for_internet(self):
        self.say("no internet: waiting for it to come back; everything read so far is saved")
        while not self.stop.is_set() and not self.args.online():
            self.stop.wait(10 * self.args.second)
        if not self.stop.is_set():
            self.client = self.new_client()  # the old connections are dead
            self.pace.restart()
            self.say("the internet is back: going on")
        self.offline.clear()

    def go(self):
        self.plan()
        self.say(f"{self.before:,} numbers were read before, {self.total - self.before:,} are left" if self.before
                 else f"{self.total:,} numbers to read")
        began = saved = copied = said = time.monotonic()
        threads = [threading.Thread(target=self.reader, args=(i,), daemon=True) for i in range(self.args.readers)]
        for t in threads:
            t.start()
        rows, empties, new, speed, limit, why = [], [], 0, collections.deque(), self.pace.per_second, "all numbers are read"
        try:
            while True:
                try:
                    r = self.twice(self.results.get(timeout=0.2 * self.args.second))
                    if r[1] in ("empty", "gone"):  # held back until a real ad follows: ss.ge may be hiding its ads from us
                        empties.append(r)
                        if len(empties) >= EMPTY_IN_A_ROW:  # (also "gone" ones, see twice())
                            if self.really_empty():
                                rows += empties
                            else:
                                for n, _, _ in empties:
                                    self.again.put(n)
                            empties = []
                    else:
                        rows += empties + [r]
                        empties = []
                        self.known.append(r[0])
                except queue.Empty:
                    r = None
                now = time.monotonic()
                over = r is None and self.finished()
                if rows and (now - saved >= SAVE_EVERY * self.args.second or over):
                    self.store.save(rows)
                    new += len(rows)
                    speed.append((now, new))
                    rows, saved = [], now
                if self.pace.per_second != limit:
                    limit = self.store.limit(self.pace.per_second)
                if now - said >= SAY_EVERY * self.args.second:
                    said = now
                    while len(speed) > 2 and now - speed[0][0] > 120 * self.args.second:
                        speed.popleft()
                    self.report(new, (speed[-1][1] - speed[0][1]) / max(speed[-1][0] - speed[0][0], 1e-9) if len(speed) > 1 else 0)
                if now - copied >= COPY_EVERY * self.args.second:
                    copied = now
                    self.store.copy()
                    self.store.export()
                if self.offline.is_set():
                    if rows:
                        self.store.save(rows)
                        new, rows = new + len(rows), []
                    self.wait_for_internet()
                if self.pace.give_up:
                    why = self.pace.give_up + ". Everything is saved; try again tomorrow with fewer readers (--readers 3)"
                    break
                if over:  # the last rows are written below
                    rows += empties
                    empties = []
                    if self.left_over:
                        why = "the rest of the numbers could not be read now; the next start tries them again"
                    break
                if self.stop.is_set():
                    why = "stopped by you"
                    break
                if self.args.hours and now - began >= self.args.hours * 3600:
                    why = f"{self.args.hours:g} hours are over"
                    break
                if self.args.numbers and new + len(rows) >= self.args.numbers:
                    why = f"{self.args.numbers:,} numbers are read"
                    break
                if shutil.disk_usage(self.store.folder).free < 1e9:
                    why = "less than 1 GB is free on the disk"
                    break
        finally:
            self.stop.set()
            for t in threads:
                t.join(timeout=5)
            while not self.results.empty():  # what the readers finished while stopping
                r = self.twice(self.results.get())
                if r[1] in ("empty", "gone"):
                    empties.append(r)
                else:
                    rows += empties + [r]
                    empties = []
            if rows:
                self.store.save(rows)
                new += len(rows)
            self.store.copy()
            table = self.store.export()
            self.say(f"STOPPED: {why}")
            self.report(new, new / max(time.monotonic() - began, 1e-9))
            self.say(f"saved in {self.store.path}; the ads with a bank valuation in {table}. The same command goes on from here.")
            self.store.db.close()

    def twice(self, r):
        """A number that is empty again at its second look is gone."""
        return (r[0], "gone", None) if r[1] == "empty" and r[0] in self.second_look else r

    def really_empty(self):
        """Do ads that are known to exist still show? If not, ss.ge is hiding them and the empty pages mean nothing."""
        began = time.monotonic()
        try:
            for n in reversed(self.known):
                if read_number(self.client, self.args.site, n)[0] != "empty":
                    return True
            self.pace.refused("it shows its ads as empty", time.monotonic(), too_fast=False)
        except Refused as e:
            self.pace.refused(str(e), began, e.wait)
        except Exception as e:
            if self.args.online():
                self.pace.trouble(f"{type(e).__name__}: {e}", began)
            else:
                self.offline.set()
        return False

    def report(self, new, per_second):
        c = self.store.counts()
        self.say(f"read {c['read']:,} of {self.total:,} ({100 * c['read'] / self.total:.1f}%), {new:,} in this run, {per_second:.1f} a second, "
                 f"{self.pace.allowed} readers | Tbilisi flats for sale {c['flats']:,} | speak of a bank valuation {c['speak']:,} | "
                 f"clear figure {c['figure']:,} (different flats {c['different']:,}) | errors {self.pace.errors}")


def main(argv=None):
    p = argparse.ArgumentParser(description="Reads ss.ge's ads of 2026 by number; goes on where it stopped.")
    p.add_argument("--hours", type=float, help="stop after so many hours")
    p.add_argument("--numbers", type=int, help="stop after so many numbers")
    p.add_argument("--readers", type=int, default=10, help="at most so many at once (1 to 10)")
    p.add_argument("--per-second", type=float, help=f"at most so many pages a second (up to {MOST_PER_SECOND:g})")
    p.add_argument("--status", action="store_true", help="only say how far it is")
    p.add_argument("--folder", default=ROOT / "data" / "old_ads", help=argparse.SUPPRESS)
    p.add_argument("--site", default=SITE, help=argparse.SUPPRESS)
    p.add_argument("--first", type=int, default=FIRST, help=argparse.SUPPRESS)
    p.add_argument("--last", type=int, default=LAST, help=argparse.SUPPRESS)
    p.add_argument("--second", type=float, default=1.0, help=argparse.SUPPRESS)  # the tests' faster clock
    args = p.parse_args(argv)
    args.readers, args.online = max(1, min(10, args.readers)), online
    folder = Path(args.folder)
    if args.status:
        if not (folder / "ads.sqlite").exists():
            print("nothing is read yet")
            return
        store = Store(folder)
        c = store.counts()
        last = store.db.execute("SELECT MAX(read_at) FROM numbers").fetchone()[0]
        print(f"read {c['read']:,} of {args.last - args.first:,} numbers, the last one at {last}\nTbilisi flats for sale {c['flats']:,}\n"
              f"speak of a bank valuation {c['speak']:,}\nwith a clear figure {c['figure']:,}, different flats {c['different']:,}\ntable: {store.export()}")
        return
    folder.mkdir(parents=True, exist_ok=True)
    lock = open(folder / "running.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit("It is already running in another window. See how far it is with --status.")
    log = open(folder / "log.txt", "a", encoding="utf-8")

    def say(text):
        line = f"{datetime.now():%d %b %H:%M:%S}  {text}"
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()
    if sys.platform == "darwin":  # the Mac does not fall asleep while this runs (it does when the lid is closed)
        subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])
    run = Run(args, say)

    def stop(*_):
        if run.stop.is_set():
            os._exit(1)  # a second Ctrl+C: at once; only the last 2 seconds are read again
        print("\nstopping and saving, a few seconds ...", flush=True)
        run.stop.set()
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    run.go()


if __name__ == "__main__":
    main()
