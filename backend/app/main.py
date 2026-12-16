"""The quote API: a myhome.ge / ss.ge link, or a new listing's photos and description, in; a quote job out.

    POST /quotes/link     {"url": "https://home.ss.ge/..."}                       -> 202 {"id", "status"}
    POST /quotes/upload   form: description (text), photos (1-40 image files)     -> 202 {"id", "status"}
    POST /quotes/check    form as /quotes/upload -> what the upload lacks (required / recommended), in seconds; not priced
    GET  /quotes/usage    this month's quotes: limit, used, quotes_left, running, resets
    GET  /quotes/{id}     the job: status queued | reading | pricing | done | failed, and the quote when done
    GET  /listings        my priced flats, newest first (?limit=20&offset=0)
    GET  /listings/{id}   one flat and every quote of it;  DELETE /listings/{id} takes it off my list
    GET  /health
    POST /auth/register, POST /auth/login, GET /auth/me   (auth.py: email and password)

A quote takes about 2 minutes (photos and text read by Gemini, then priced), so it runs as a job: ask with the id
until the status is done or failed. Every call needs a login (auth.py: header "Authorization: Bearer <token>"),
and a user sees only their own quotes. Every request is logged with its user in PostgreSQL (store.py, db.py),
and each priced flat is filed under its user (listings). 10 quotes per user and
calendar month, 2 at a time (429 past either); every reply says quotes_left and when they reset. No caching yet.

Run:  uv run uvicorn app.main:app --port 8000      (from backend/; docs at http://localhost:8000/docs)
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
import hashlib
from pathlib import Path
import re
import tempfile
import uuid

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, Response, UploadFile
from pydantic import BaseModel

from apartment_estimator import listing_source, myhome, quote, upload_check

from app import auth
from app.store import DATA, Store

WORKERS = 4                  # quotes priced at the same time
MONTHLY_QUOTES = 10          # per user and calendar month (UTC); failed quotes do not count (store.COUNTED)
AT_ONCE = 2                  # per user, being priced at the same time
MONTHLY_CHECKS = 30          # upload checks (POST /quotes/check) per user and calendar month
MAX_PHOTOS = 40
MAX_PHOTO_BYTES = 15_000_000
MIN_DESCRIPTION = 30         # characters
IMAGE_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
UPLOADS = DATA / "uploads"

store = None  # the database (store.py); connected and migrated when the server starts


@asynccontextmanager
async def lifespan(app):
    global store
    if store is None:
        store = Store()
    yield


app = FastAPI(title="Tbilisi apartment quote", version="0.2.0", lifespan=lifespan)
pool = ThreadPoolExecutor(WORKERS)
app.include_router(auth.router)


class LinkIn(BaseModel):
    url: str


def listing_of(url):
    """"myhome:<number>" or "ss:<number>" for a link the engine can read; None otherwise."""
    if not re.match(r"https?://([\w-]+\.)*(myhome\.ge|ss\.ge)/", url.strip(), re.I):
        return None
    try:
        if "myhome.ge" in url:
            return f"myhome:{myhome.listing_id(url)}"
        found = re.findall(r"\d{6,}", url)
        return f"ss:{found[-1]}" if found else None
    except ValueError:
        return None


def _run(id, work, description=None):
    """One job: the quote, its steps and its end in the store; the engine's refusals as a plain message."""
    try:
        result = work(lambda step: store.step(id, step) if step not in ("done", "failed") else None)
        if result.get("missing"):
            store.finish(id, result, error="The description does not state: " + ", ".join(result["missing"]))
        elif result.get("failed"):
            store.finish(id, result, error=str(result["failed"]))
        else:
            store.finish(id, result, description=description)
    except listing_source.NotPriceable as e:
        store.finish(id, error=str(e))
    except Exception as e:  # the message only: no trace leaves the server
        store.finish(id, error=f"The quote failed ({type(e).__name__}): {e}")


@app.get("/health")
def health():
    return {"ok": True}


def left(usage):
    """What a reply says about the user's quotes: how many are left this month and when they come back."""
    return {"quotes_left": max(MONTHLY_QUOTES - usage["used"], 0), "resets": usage["resets"]}


def take_place(user, id, kind, **row):
    """Adds the quote to the log when the user is under both limits; 429 with the reason when not."""
    over, usage = store.reserve(user["id"], MONTHLY_QUOTES, AT_ONCE, id, kind, **row)
    if over == "month":
        day = date.fromisoformat(usage["resets"])
        raise HTTPException(429, f"You've used your {MONTHLY_QUOTES} quotes this month; they reset on "
                                 f"{day.day} {day:%B}.", headers={"Retry-After": str(_seconds_until(day))})
    if over == "running":
        raise HTTPException(429, f"You already have {AT_ONCE} quotes being priced; wait for one to finish "
                                 "(about 2 minutes).", headers={"Retry-After": "60"})
    return usage


def _seconds_until(day):
    return max(int((datetime.combine(day, datetime.min.time(), timezone.utc) - datetime.now(timezone.utc)).total_seconds()), 0)


@app.get("/quotes/usage")
def usage(user=Depends(auth.current_user)):
    """This month's quotes: the limit, how many are used and left, how many are being priced, when they reset."""
    u = store.usage(user["id"])
    return {"limit": MONTHLY_QUOTES, "used": u["used"], **left(u), "running": u["running"], "running_limit": AT_ONCE}


@app.post("/quotes/link", status_code=202)
def quote_link(body: LinkIn, user=Depends(auth.current_user)):
    listing = listing_of(body.url)
    if not listing:
        raise HTTPException(422, "Send a myhome.ge or home.ss.ge listing link.")
    id = uuid.uuid4().hex
    u = take_place(user, id, "link", url=body.url.strip(), listing=listing)
    pool.submit(_run, id, lambda progress: quote.quote_link(body.url.strip(), progress))
    return {"id": id, "status": "queued", **left(u)}


def read_upload(description, photos):
    """(the description, [(extension, bytes)]) of an upload; 422 for a short text or a photo that cannot be used."""
    text = description.strip()
    if len(text) < MIN_DESCRIPTION:
        raise HTTPException(422, f"Describe the flat in at least {MIN_DESCRIPTION} characters: neighbourhood, area, "
                                 "floor, the building's floors, old or new building.")
    if not photos or len(photos) > MAX_PHOTOS:
        raise HTTPException(422, f"Send 1 to {MAX_PHOTOS} photos.")
    images = []
    for f in photos:
        ext = IMAGE_TYPES.get((f.content_type or "").lower())
        if not ext:
            raise HTTPException(422, f"{f.filename}: only JPEG, PNG or WebP photos.")
        data = f.file.read(MAX_PHOTO_BYTES + 1)
        if len(data) > MAX_PHOTO_BYTES:
            raise HTTPException(422, f"{f.filename}: a photo may be at most {MAX_PHOTO_BYTES // 1_000_000} MB.")
        images.append((ext, data))
    return text, images


def save_photos(folder, images):
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for n, (ext, data) in enumerate(images, 1):
        path = folder / f"{n:02d}{ext}"
        path.write_bytes(data)
        paths.append(path)
    return paths


def fingerprint(text):
    return "upload:" + hashlib.sha1(text.encode()).hexdigest()[:12]


@app.post("/quotes/check")
def check_upload(description: str = Form(...), photos: list[UploadFile] = File(...), user=Depends(auth.current_user)):
    """What an upload lacks, before it is priced: one quick Flash Lite reading (upload_check.py). Nothing is priced;
    it does not count toward the monthly quotes, only toward MONTHLY_CHECKS."""
    text, images = read_upload(description, photos)
    if store.checks_this_month(user["id"]) >= MONTHLY_CHECKS:
        raise HTTPException(429, f"You've used your {MONTHLY_CHECKS} checks this month.")
    with tempfile.TemporaryDirectory() as folder:
        paths = save_photos(Path(folder), images)
        try:
            found = upload_check.check(text, [str(p) for p in paths])
        except Exception as e:  # the message only: no trace leaves the server
            raise HTTPException(503, f"The check failed ({type(e).__name__}); try again.") from e
    store.add_check(user["id"], fingerprint(text), len(images), found)
    return {**found, "checks_left": max(MONTHLY_CHECKS - store.checks_this_month(user["id"]), 0)}


def priced_upload(text, paths, progress):
    """An upload's quote, with what it lacked (the check runs beside the pricing, so it adds no time)."""
    with ThreadPoolExecutor(1) as side:
        advice = side.submit(upload_check.check, text, [str(p) for p in paths])
        result = quote.quote_upload(text, [str(p) for p in paths], progress)
        try:
            result["missing_recommended"] = advice.result(timeout=60)["missing_recommended"]
        except Exception:  # the quote stands without the advice
            result["missing_recommended"] = None
    return result


@app.post("/quotes/upload", status_code=202)
def quote_upload(description: str = Form(...), photos: list[UploadFile] = File(...), user=Depends(auth.current_user)):
    text, images = read_upload(description, photos)  # every photo checked before the quote takes a place
    id = uuid.uuid4().hex
    u = take_place(user, id, "upload", listing=fingerprint(text), photos=len(images))
    paths = save_photos(UPLOADS / id, images)
    pool.submit(_run, id, lambda progress: priced_upload(text, paths, progress), text)
    return {"id": id, "status": "queued", **left(u)}


@app.get("/quotes/{id}")
def get_quote(id: str, user=Depends(auth.current_user)):
    job = store.get(id)
    if not job or job["user_id"] != user["id"]:  # someone else's quote is "not found", never shown
        raise HTTPException(404, "No such quote.")
    return {**{k: job[k] for k in ("id", "kind", "url", "status", "error", "created", "finished", "result")},
            **left(store.usage(user["id"]))}


@app.get("/listings")
def my_listings(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0), user=Depends(auth.current_user)):
    """The flats this user had priced, newest first: facts and latest estimate (one row per flat)."""
    items, total = store.listings_of(user["id"], limit, offset)
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@app.get("/listings/{listing_id}")
def my_listing(listing_id: int, user=Depends(auth.current_user)):
    """One flat and every quote of it, newest first."""
    found = store.listing(user["id"], listing_id)
    if not found:
        raise HTTPException(404, "No such listing.")
    return found


@app.delete("/listings/{listing_id}", status_code=204)
def delete_listing(listing_id: int, user=Depends(auth.current_user)):
    """Takes the flat off the user's list; its quotes stay in the log and still count toward this month."""
    if not store.delete_listing(user["id"], listing_id):
        raise HTTPException(404, "No such listing.")
    return Response(status_code=204)
