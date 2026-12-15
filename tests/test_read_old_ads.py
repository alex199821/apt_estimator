"""scripts/read_old_ads.py against a false ss.ge that fails on purpose."""
import collections, json, random, re, signal, sqlite3, subprocess, sys, threading, time, zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import read_old_ads as R

FIRST, LAST = 34_100_000, 34_100_600
NONE = "<html><head><title>ss.ge | სიტყვა და საქმე უფასო განცხადებების საიტი</title></head></html>"


def kind(n):
    return ("empty", "rent", "rent", "rent", "tbilisi", "batumi", "rent", "rent", "tbilisi", "land")[n % 10] if n % 7 else "empty"


def page(n):
    k = kind(n)
    if k == "empty":
        return NONE
    title = {"rent": "ქირავდება 2 ოთახიანი ბინა ვაკეში", "land": "იყიდება მიწის ნაკვეთი"}.get(k, "იყიდება 3 ოთახიანი ბინა ვაკეში")
    ad = {"applicationId": n, "address": {"cityId": 95 if k == "tbilisi" else 96, "subdistrictTitle": "ვაკე"}, "totalArea": "60",
          "floor": "3", "floors": "9", "orderDate": "2026-03-14T15:34", "status": "Expired", "userId": "secret",
          "applicationPhones": ["599123456"], "contactPerson": "Nino", "appImages": [{"fileName": "https://static.ss.ge/20260512/555123456.jpg"}],
          "description": {"ka": "ბინა შეფასებულია ბანკის მიერ 120 000 $. ტელ 599 12 34 56" if n % 3 == 0 else "კარგი ბინა"}}
    data = json.dumps({"props": {"pageProps": {"applicationData": ad}}}, ensure_ascii=False)
    return f'<html><head><title>{title} - {n} | ss.ge</title></head>{"x" * 5000}<script id="__NEXT_DATA__" type="application/json">{data}</script></html>'


class FalseSite:
    """Answers every number; `fault(count, n)` may return a status, "cut", "hidden" or "strange" instead."""
    def __init__(self, fault=lambda count, n: None):
        self.fault, self.count, self.asked, self.lock, self.busy, self.most = fault, 0, [], threading.Lock(), 0, 0
        me = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_GET(self):
                n = int(self.path.rsplit("/", 1)[1])
                with me.lock:
                    me.count += 1
                    me.asked.append((time.monotonic(), n))
                    f = me.fault(me.count, n)
                body = {"hidden": NONE, "strange": "<title>Just a moment...</title>"}.get(f, page(n)).encode()
                try:
                    self.send_response(f if isinstance(f, int) else 200)
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body[:400] if f == "cut" else body)
                    if f == "cut":
                        self.close_connection = True
                except OSError:
                    pass

            def log_message(self, *a):
                pass
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()


def outage(fault, after=200, seconds=.3):
    """The site fails from its `after`-th answer on, for a short while."""
    end = []

    def f(count, n):
        if count >= after and not end:
            end.append(time.monotonic() + seconds)
        return fault if end and time.monotonic() < end[0] else None
    return f


def run(site, folder, said, last=LAST, online=lambda: True, **more):
    more.setdefault("per_second", None)
    args = SimpleNamespace(**{**dict(site=site.url, folder=folder, first=FIRST, last=last, readers=10, hours=None, numbers=None,
                                     second=0.01, online=online), **more})
    r = R.Run(args, said.append)
    r.go()
    return r


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(R, "MOST_PER_SECOND", 20)


def check(folder, last=LAST, wrong=0):
    """Every number is there once, with the right kind, and every Tbilisi flat has its ad (`wrong`: so many may be empty)."""
    db = sqlite3.connect(Path(folder) / "ads.sqlite")
    want = {n: {"rent": "other", "land": "other", "batumi": "sale"}.get(kind(n), kind(n)) for n in range(FIRST, last)}
    got = {n: "empty" if k == "gone" else k for n, k in db.execute("SELECT number, kind FROM numbers")}
    if wrong:
        bad = [n for n in want if got.get(n) != want[n]]
        assert len(bad) < wrong and {got[n] for n in bad} <= {"empty"} and len(got) == len(want)
        return db
    assert got == want
    assert {n for n, in db.execute("SELECT number FROM ads")} == {n for n, k in want.items() if k == "tbilisi"}
    return db


def test_a_clean_run_saves_everything_and_no_private_data(tmp_path):
    said = []
    run(FalseSite(), tmp_path, said)
    db = check(tmp_path)
    for n, text, figure, speaks, blob in db.execute("SELECT number, text, bank_figure, speaks_of_bank, ad FROM ads"):
        ad = json.loads(zlib.decompress(blob))
        assert not {"userId", "applicationPhones", "contactPerson"} & set(ad) and "599" not in text + json.dumps(ad["description"])
        assert ad["appImages"][0]["fileName"].endswith("555123456.jpg")  # a link is never touched
        assert (figure, speaks) == ((120000, 1) if n % 3 == 0 else (None, 0))
    assert "all numbers are read" in " ".join(said) and (tmp_path / "found.csv").read_text("utf-8-sig").count("https://home.ss.ge/ka/") \
        == db.execute("SELECT COUNT(*) FROM ads WHERE speaks_of_bank").fetchone()[0]


def test_server_errors_and_cut_pages_slow_it_down_and_nothing_is_lost(tmp_path):
    rnd, said, down = random.Random(1), [], outage("cut")
    run(FalseSite(lambda c, n: down(c, n) or (500 if rnd.random() < .02 else None)), tmp_path, said)
    assert any("do not come through" in x and "reader" in x for x in said)
    run(FalseSite(), tmp_path, said)  # the few that failed four times are read at the next start
    check(tmp_path)


@pytest.mark.parametrize("fault", [429, 403, "strange", "hidden"])
def test_a_refusal_makes_it_wait_and_no_number_is_taken_for_empty(tmp_path, fault):
    said, site = [], FalseSite(outage(fault))
    r = run(site, tmp_path, said)
    assert any(("weak spell" if fault == "hidden" else "ss.ge refuses") in x for x in said)
    times = [t for t, _ in site.asked]
    assert max(b - a for a, b in zip(times, times[1:])) >= .5  # the first wait: 60 of the tests' short seconds
    assert (r.pace.per_second < R.MOST_PER_SECOND) == (fault != "hidden")  # a weak spell says nothing about our speed
    after = run(FalseSite(), tmp_path, said)
    assert after.pace.per_second == r.pace.per_second  # and the lower speed is remembered
    check(tmp_path, wrong=R.EMPTY_IN_A_ROW if fault == "hidden" else 0)


def test_it_waits_as_long_as_the_site_asks():
    said = []
    p = R.Pace(10, said.append, .001)
    p.refused("answer 429", time.monotonic(), 900)
    assert "waiting 900 s" in said[-1] and p.per_second < R.MOST_PER_SECOND


def test_it_gives_up_when_refused_again_and_again_and_goes_on_later(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "WAITS", [5, 5, 5])
    said, site = [], FalseSite(lambda c, n: 403 if c > 150 else None)
    run(site, tmp_path, said)
    assert any("STOPPED: ss.ge refused us 4 times" in x for x in said) and site.count < 200  # it did not hammer
    saved = sqlite3.connect(tmp_path / "ads.sqlite").execute("SELECT COUNT(*) FROM numbers").fetchone()[0]
    assert saved > 100
    empty = sqlite3.connect(tmp_path / "ads.sqlite").execute("SELECT COUNT(*) FROM numbers WHERE kind = 'empty'").fetchone()[0]
    again = FalseSite()
    run(again, tmp_path, said)
    check(tmp_path)
    asked = collections.Counter(n for _, n in again.asked)
    assert len(asked) <= LAST - FIRST - saved + empty + 3  # only new and empty ones


def test_lost_internet_is_waited_out(tmp_path):
    said, down = [], {"until": None}

    def fault(c, n):
        if c == 200:
            down["until"] = time.monotonic() + .8
        return "cut" if down["until"] and time.monotonic() < down["until"] else None
    run(FalseSite(fault), tmp_path, said, online=lambda: not (down["until"] and time.monotonic() < down["until"]))
    check(tmp_path)
    text = " ".join(said)
    assert "no internet: waiting" in text and "the internet is back" in text


def test_killed_in_the_middle_it_goes_on_from_there(tmp_path):
    site = FalseSite()
    command = [sys.executable, str(SCRIPTS / "read_old_ads.py"), "--folder", str(tmp_path), "--site", site.url, "--first", str(FIRST),
               "--last", str(LAST), "--second", "0.1"]
    for _ in range(2):
        p, before = subprocess.Popen(command, stdout=subprocess.DEVNULL), site.count
        while site.count < before + 150:
            time.sleep(.02)
        p.send_signal(signal.SIGKILL)  # as when the battery runs out
        p.wait()
    db = sqlite3.connect(tmp_path / "ads.sqlite")
    saved = db.execute("SELECT COUNT(*) FROM numbers").fetchone()[0]
    db.close()
    assert saved > 100
    full = {n for n, in sqlite3.connect(tmp_path / "ads.sqlite").execute("SELECT number FROM numbers WHERE kind != 'empty'")}
    before = len(site.asked)
    done = subprocess.run(command, capture_output=True, text=True, timeout=60)
    assert f"{saved:,} numbers were read before" in done.stdout
    assert len(full & {n for _, n in site.asked[before:]}) <= 3  # none is read again but the ads opened as a check
    check(tmp_path)
    assert "600 of 600" not in done.stderr and f"read {LAST - FIRST:,} of" in done.stdout


def test_ctrl_c_saves_and_a_second_window_is_refused(tmp_path):
    site = FalseSite()
    command = [sys.executable, str(SCRIPTS / "read_old_ads.py"), "--folder", str(tmp_path), "--site", site.url, "--first", str(FIRST),
               "--last", str(FIRST + 5000)]
    p = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
    while site.count < 40:
        time.sleep(.02)
    other = subprocess.run(command, capture_output=True, text=True)
    assert other.returncode and "already running" in other.stderr
    status = subprocess.run([*command, "--status"], capture_output=True, text=True)
    assert "numbers, the last one at" in status.stdout
    p.send_signal(signal.SIGINT)
    out = p.communicate(timeout=20)[0]
    assert "STOPPED: stopped by you" in out and p.returncode == 0
    assert sqlite3.connect(tmp_path / "ads.sqlite").execute("SELECT COUNT(*) FROM numbers").fetchone()[0] >= 35


def test_a_damaged_file_is_replaced_by_the_second_copy(tmp_path):
    said = []
    run(FalseSite(), tmp_path, said, numbers=300)
    saved = sqlite3.connect(tmp_path / "ads.copy.sqlite").execute("SELECT COUNT(*) FROM numbers").fetchone()[0]
    assert saved >= 300
    data = bytearray((tmp_path / "ads.sqlite").read_bytes())
    data[0:200] = b"x" * 200
    (tmp_path / "ads.sqlite").write_bytes(data)
    run(FalseSite(), tmp_path, said)
    assert any("was damaged" in x and "second copy" in x for x in said) and list(tmp_path.glob("damaged-*"))
    check(tmp_path)


def test_one_strange_ad_does_not_stop_the_run(tmp_path, monkeypatch):
    real, said = R.Store.row, []
    monkeypatch.setattr(R.Store, "row", staticmethod(lambda n, ad: 1 / 0 if n == FIRST + 4 else real(n, ad)))
    assert kind(FIRST + 4) == "tbilisi"
    run(FalseSite(), tmp_path, said, last=FIRST + 100)
    assert any(f"ad {FIRST + 4} could not be saved" in x for x in said)
    assert sqlite3.connect(tmp_path / "ads.sqlite").execute("SELECT COUNT(*) FROM numbers").fetchone()[0] == 99


def test_readers_grow_only_while_all_is_well():
    said = []
    p = R.Pace(10, said.append, .001)
    assert p.allowed == 3
    for _ in range(600):
        p.good(.3)
    assert p.allowed == 10
    for _ in range(3):
        p.trouble("ReadTimeout", time.monotonic())
    assert p.allowed == 5 and "waiting 15 s" in said[-1]
    for _ in range(3):
        p.trouble("ReadTimeout", time.monotonic())
    assert p.allowed == 2 and "waiting 30 s" in said[-1]  # longer each time
    for _ in range(120):
        p.good(.3)
    grown = p.allowed
    for _ in range(60):
        p.good(5)
    assert p.allowed < grown and "answers slowly" in said[-1]


def test_the_words_of_a_bank_valuation():
    from bank_words import clear, wide
    assert clear("ბინა შეფასებულია ბანკის მიერ 120 000 $", 60) == 120000
    assert clear("Official appraisal: $96,700 (Livo)", 60) == 96700
    assert clear("bank appraisal $2000 per sq.m.", 60) == 120000
    assert clear("ბანკის შეფასებაზე ნაკლებ ფასად 91 000 $", 60) is None and wide("ბანკის შეფასებაზე ნაკლებ ფასად 91 000 $")
    assert wide("For sale at bank appraisal price") and not wide("კარგი ბინა ვაკეში 120 000 $") and not wide("")


def test_many_empty_numbers_at_a_restart_are_not_taken_for_a_refusal(tmp_path, monkeypatch):
    said = []
    run(FalseSite(), tmp_path, said, last=FIRST + 100)
    monkeypatch.setitem(globals(), "kind", lambda n, real=kind: real(n) if n < FIRST + 100 else "empty")
    run(FalseSite(), tmp_path, said, last=FIRST + 160)
    assert not any("refuses" in x or "weak spell" in x for x in said)
    check(tmp_path, last=FIRST + 160)


def test_an_ad_shown_as_empty_in_a_weak_spell_is_found_at_the_second_look(tmp_path):
    said, rnd = [], random.Random(5)
    run(FalseSite(lambda c, n: "hidden" if rnd.random() < .15 else None), tmp_path, said)
    db = sqlite3.connect(tmp_path / "ads.sqlite")
    missed = lambda: db.execute("SELECT COUNT(*) FROM numbers WHERE kind = 'empty'").fetchone()[0] - sum(kind(n) == "empty" for n in range(FIRST, LAST))
    assert missed() > 30 and not any("refuses" in x or "weak spell" in x for x in said)  # a weak spell is no refusal
    run(FalseSite(), tmp_path, said)
    check(tmp_path)
    assert db.execute("SELECT COUNT(*) FROM numbers WHERE kind = 'gone'").fetchone()[0] == sum(kind(n) == "empty" for n in range(FIRST, LAST))
    quiet = FalseSite()
    run(quiet, tmp_path, said)
    assert quiet.count == 0  # all is done: nothing is asked a third time
