"""Users, quote jobs, the request log and each user's analysed flats, in PostgreSQL (tables in db.py).

Every request is kept: its kind (link or upload), the link or the upload's description fingerprint, when it came
and how it ended, so we can see later whether people send the same links (the user, 16 Dec 2026: "we need to see
if users are sending same links at all"), before any caching is built. A priced quote also files the flat under its
user (listings: one row per flat and user, its latest price on top, its quotes its history).
"""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.exc import IntegrityError

from app import db
from app.db import auth_attempts, listings, quotes, upload_checks, users

DATA = Path(__file__).resolve().parents[1] / "data"

# A quote counts against the month when it was priced or is still being priced; one that failed (a refused link, an
# upload missing facts, our own error) gives its place back (the user, 17 Dec 2026)
COUNTED = ("queued", "reading", "pricing", "done")
RUNNING = ("queued", "reading", "pricing")
LISTING_FIELDS = ("id", "source", "url", "neighbourhood", "address", "area_m2", "floor", "floors_total", "building",
                  "rooms", "bedrooms", "renovation", "house_type", "estimate_usd", "range_low_usd", "range_high_usd",
                  "confidence", "photos", "description", "first_analysed", "last_analysed", "last_quote_id")


def now():
    return datetime.now(timezone.utc)


def month_bounds(at=None):
    """(start of this calendar month, start of the next), UTC."""
    at = at or datetime.now(timezone.utc)
    start = at.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    nxt = start.replace(year=start.year + 1, month=1) if start.month == 12 else start.replace(month=start.month + 1)
    return start, nxt


def _row(r):
    return dict(r._mapping) if r is not None else None


def _number(v):
    return float(v) if v is not None else None


def listing_facts(result, description=None):
    """A priced quote's facts as a listings row: what the engine read about the flat and its price."""
    inputs = result.get("inputs") or {}
    low, high = (list(result.get("range") or []) + [None, None])[:2]
    ht = result.get("house_type")
    address = " ".join(str(x) for x in (inputs.get("street") or inputs.get("description_street"),
                                         inputs.get("house_number")) if x) or None
    return {"neighbourhood": result.get("neighbourhood") or inputs.get("neighbourhood"), "address": address,
            "area_m2": result.get("area_m2") or inputs.get("area"), "floor": inputs.get("floor"),
            "floors_total": inputs.get("total_floors"), "building": result.get("building") or inputs.get("building"),
            "rooms": inputs.get("rooms"), "bedrooms": inputs.get("bedrooms"),
            "renovation": inputs.get("condition") or result.get("photo_level"),
            "house_type": ht.get("house_type") if isinstance(ht, dict) else ht,
            "estimate_usd": result.get("estimate"), "range_low_usd": low, "range_high_usd": high,
            "confidence": result.get("confidence"), "description": description}


def public_listing(row):
    out = {k: row.get(k) for k in LISTING_FIELDS}
    for k in ("area_m2", "estimate_usd", "range_low_usd", "range_high_usd"):
        out[k] = _number(out[k])
    return out


class Store:
    def __init__(self, address=None, migrate=True):
        if migrate:
            db.migrate(address)
        self.engine = db.engine(address)
        with self.engine.begin() as c:  # jobs that were running when the server stopped never finish
            c.execute(update(quotes).where(quotes.c.status.in_(RUNNING))
                      .values(status="failed", error="the server restarted", finished=now()))

    # quotes

    def _usage(self, c, user_id, at=None):
        start, nxt = month_bounds(at)
        used = c.execute(select(func.count()).select_from(quotes).where(
            quotes.c.user_id == user_id, quotes.c.created >= start, quotes.c.status.in_(COUNTED))).scalar_one()
        running = c.execute(select(func.count()).select_from(quotes).where(
            quotes.c.user_id == user_id, quotes.c.status.in_(RUNNING))).scalar_one()
        return {"used": used, "running": running, "resets": nxt.date().isoformat()}

    def usage(self, user_id, at=None):
        """{"used", "running", "resets"}: this calendar month's counted quotes, those still being priced, and when
        the count starts again."""
        with self.engine.connect() as c:
            return self._usage(c, user_id, at)

    def add(self, id, kind, url=None, listing=None, photos=None, user_id=None):
        with self.engine.begin() as c:
            c.execute(insert(quotes).values(id=id, user_id=user_id, kind=kind, url=url, listing=listing,
                                            photos=photos, status="queued", created=now()))

    def reserve(self, user_id, monthly, at_once, id, kind, url=None, listing=None, photos=None):
        """Adds the quote when the user is under both limits. The user's row is locked while counting, so two
        requests at the same moment cannot both take the last place. (None, usage) when added, ("month" or
        "running", usage) when not."""
        with self.engine.begin() as c:
            c.execute(select(users.c.id).where(users.c.id == user_id).with_for_update())
            usage = self._usage(c, user_id)
            if usage["used"] >= monthly:
                return "month", usage
            if usage["running"] >= at_once:
                return "running", usage
            c.execute(insert(quotes).values(id=id, user_id=user_id, kind=kind, url=url, listing=listing,
                                            photos=photos, status="queued", created=now()))
        return None, usage | {"used": usage["used"] + 1, "running": usage["running"] + 1}

    def step(self, id, status):
        with self.engine.begin() as c:
            c.execute(update(quotes).where(quotes.c.id == id).values(status=status))

    def finish(self, id, result=None, error=None, description=None):
        """Ends the job; a priced one also files its flat under the user (listings), newest price on top."""
        result = json.loads(json.dumps(result, ensure_ascii=False, default=str)) if result is not None else None
        with self.engine.begin() as c:
            c.execute(update(quotes).where(quotes.c.id == id).values(
                status="failed" if error else "done", result=result, error=error, finished=now()))
            job = _row(c.execute(select(quotes).where(quotes.c.id == id)).first())
            if error or not result or not job or not job["user_id"] or not job["listing"]:
                return
            at = now()
            row = {"user_id": job["user_id"], "listing_key": job["listing"], "source": job["listing"].split(":")[0],
                   "url": job["url"], "photos": job["photos"], "last_quote_id": id, "first_analysed": at,
                   "last_analysed": at, **listing_facts(result, description)}
            stmt = pg_insert(listings).values(**row)
            keep = {"user_id", "listing_key", "first_analysed"}
            listing_id = c.execute(stmt.on_conflict_do_update(
                constraint="listings_user_listing", set_={k: stmt.excluded[k] for k in row if k not in keep})
                .returning(listings.c.id)).scalar_one()
            c.execute(update(quotes).where(quotes.c.id == id).values(listing_id=listing_id))

    def get(self, id):
        with self.engine.connect() as c:
            return _row(c.execute(select(quotes).where(quotes.c.id == id)).first())

    def repeats(self):
        """How often the same listing was asked for: [(listing, times, first, last)], most asked first."""
        n = func.count().label("n")
        with self.engine.connect() as c:
            rows = c.execute(select(quotes.c.listing, n, func.min(quotes.c.created), func.max(quotes.c.created))
                             .group_by(quotes.c.listing).having(func.count() > 1).order_by(n.desc())).all()
        return [tuple(r) for r in rows]

    # upload checks

    def checks_this_month(self, user_id):
        start, _ = month_bounds()
        with self.engine.connect() as c:
            return c.execute(select(func.count()).select_from(upload_checks).where(
                upload_checks.c.user_id == user_id, upload_checks.c.created >= start)).scalar_one()

    def add_check(self, user_id, listing, photos, result):
        with self.engine.begin() as c:
            c.execute(insert(upload_checks).values(user_id=user_id, listing=listing, photos=photos,
                                                   result=json.loads(json.dumps(result, default=str)), created=now()))

    # listings

    def listings_of(self, user_id, limit=20, offset=0):
        """(the user's analysed flats, newest first, a page; how many there are in all)."""
        with self.engine.connect() as c:
            rows = c.execute(select(listings).where(listings.c.user_id == user_id)
                             .order_by(listings.c.last_analysed.desc(), listings.c.id.desc())
                             .limit(limit).offset(offset)).all()
            total = c.execute(select(func.count()).select_from(listings)
                              .where(listings.c.user_id == user_id)).scalar_one()
        return [public_listing(_row(r)) for r in rows], total

    def listing(self, user_id, listing_id):
        """One of the user's flats with every quote of it, newest first; None when it is not theirs."""
        with self.engine.connect() as c:
            row = _row(c.execute(select(listings).where(listings.c.id == listing_id,
                                                        listings.c.user_id == user_id)).first())
            if not row:
                return None
            runs = c.execute(select(quotes.c.id, quotes.c.status, quotes.c.result, quotes.c.created,
                                    quotes.c.finished).where(quotes.c.listing_id == listing_id)
                             .order_by(quotes.c.created.desc(), quotes.c.id)).all()
        out = public_listing(row)
        out["quotes"] = [{"id": r.id, "status": r.status, "estimate_usd": _number((r.result or {}).get("estimate")),
                          "created": r.created, "finished": r.finished} for r in runs]
        return out

    def delete_listing(self, user_id, listing_id):
        """Takes the flat off the user's list (its quotes stay in the log and still count this month)."""
        with self.engine.begin() as c:
            return c.execute(delete(listings).where(listings.c.id == listing_id,
                                                    listings.c.user_id == user_id)).rowcount > 0

    # brute-force limits (auth.py)

    def attempts(self, kind, minutes, email=None, ip=None):
        """How many attempts of this kind came in the last minutes, for this email or this ip; and when the oldest
        of them was (so the caller can say how long to wait)."""
        since = now() - timedelta(minutes=minutes)
        where = [auth_attempts.c.kind == kind, auth_attempts.c.created >= since,
                 auth_attempts.c.email == email if email is not None else auth_attempts.c.ip == ip]
        with self.engine.connect() as c:
            n, oldest = c.execute(select(func.count(), func.min(auth_attempts.c.created)).where(*where)).one()
        return n, oldest

    def add_attempt(self, kind, email=None, ip=None):
        with self.engine.begin() as c:
            c.execute(insert(auth_attempts).values(kind=kind, email=email, ip=ip, created=now()))
            c.execute(delete(auth_attempts).where(auth_attempts.c.created < now() - timedelta(days=1)))

    def clear_attempts(self, kind, email):
        with self.engine.begin() as c:
            c.execute(delete(auth_attempts).where(auth_attempts.c.kind == kind, auth_attempts.c.email == email))

    # users

    def add_user(self, email, password_hash):
        """The new user's row, or None when the email is already registered."""
        try:
            with self.engine.begin() as c:
                id = c.execute(insert(users).values(email=email, password_hash=password_hash, created=now())
                               .returning(users.c.id)).scalar_one()
        except IntegrityError:
            return None
        return self.user(id)

    def user(self, id):
        with self.engine.connect() as c:
            return _row(c.execute(select(users).where(users.c.id == id)).first())

    def user_by_email(self, email):
        with self.engine.connect() as c:
            return _row(c.execute(select(users).where(users.c.email == email)).first())

    def logged_in(self, id):
        with self.engine.begin() as c:
            c.execute(update(users).where(users.c.id == id).values(last_login=now()))
