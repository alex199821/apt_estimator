"""The quote API: a myhome.ge / ss.ge link, or a new listing's photos and description, in; a quote job out.

    POST /quotes/link     {"url": "https://home.ss.ge/..."}                       -> 202 {"id", "status"}
    POST /quotes/upload   form: description (text), photos (1-40 image files)     -> 202 {"id", "status"}
    GET  /quotes/{id}     the job: status queued | reading | pricing | done | failed, and the quote when done
    GET  /health

A quote takes about 2 minutes (photos and text read by Gemini, then priced), so it runs as a job: ask with the id
until the status is done or failed. Every request is logged (store.py). No users, limits or caching yet.

Run:  uv run uvicorn app.main:app --port 8000      (from backend/; docs at http://localhost:8000/docs)
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import re
import uuid

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from apartment_estimator import listing_source, myhome, quote

from app.store import DATA, Store

WORKERS = 4                  # quotes priced at the same time
MAX_PHOTOS = 40
MAX_PHOTO_BYTES = 15_000_000
MIN_DESCRIPTION = 30         # characters
IMAGE_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
UPLOADS = DATA / "uploads"

app = FastAPI(title="Tbilisi apartment quote", version="0.1.0")
store = Store()
pool = ThreadPoolExecutor(WORKERS)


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


def _run(id, work):
    """One job: the quote, its steps and its end in the store; the engine's refusals as a plain message."""
    try:
        result = work(lambda step: store.step(id, step) if step not in ("done", "failed") else None)
        if result.get("missing"):
            store.finish(id, result, error="The description does not state: " + ", ".join(result["missing"]))
        elif result.get("failed"):
            store.finish(id, result, error=str(result["failed"]))
        else:
            store.finish(id, result)
    except listing_source.NotPriceable as e:
        store.finish(id, error=str(e))
    except Exception as e:  # the message only: no trace leaves the server
        store.finish(id, error=f"The quote failed ({type(e).__name__}): {e}")


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/quotes/link", status_code=202)
def quote_link(body: LinkIn):
    listing = listing_of(body.url)
    if not listing:
        raise HTTPException(422, "Send a myhome.ge or home.ss.ge listing link.")
    id = uuid.uuid4().hex
    store.add(id, "link", url=body.url.strip(), listing=listing)
    pool.submit(_run, id, lambda progress: quote.quote_link(body.url.strip(), progress))
    return {"id": id, "status": "queued"}


@app.post("/quotes/upload", status_code=202)
def quote_upload(description: str = Form(...), photos: list[UploadFile] = File(...)):
    text = description.strip()
    if len(text) < MIN_DESCRIPTION:
        raise HTTPException(422, f"Describe the flat in at least {MIN_DESCRIPTION} characters: neighbourhood, area, "
                                 "floor, the building's floors, old or new building.")
    if not photos or len(photos) > MAX_PHOTOS:
        raise HTTPException(422, f"Send 1 to {MAX_PHOTOS} photos.")
    id = uuid.uuid4().hex
    folder = UPLOADS / id
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for n, f in enumerate(photos, 1):
        ext = IMAGE_TYPES.get((f.content_type or "").lower())
        if not ext:
            raise HTTPException(422, f"{f.filename}: only JPEG, PNG or WebP photos.")
        data = f.file.read(MAX_PHOTO_BYTES + 1)
        if len(data) > MAX_PHOTO_BYTES:
            raise HTTPException(422, f"{f.filename}: a photo may be at most {MAX_PHOTO_BYTES // 1_000_000} MB.")
        path = folder / f"{n:02d}{ext}"
        path.write_bytes(data)
        paths.append(path)
    store.add(id, "upload", listing="upload:" + hashlib.sha1(text.encode()).hexdigest()[:12], photos=len(paths))
    pool.submit(_run, id, lambda progress: quote.quote_upload(text, [str(p) for p in paths], progress))
    return {"id": id, "status": "queued"}


@app.get("/quotes/{id}")
def get_quote(id: str):
    job = store.get(id)
    if not job:
        raise HTTPException(404, "No such quote.")
    return {k: job[k] for k in ("id", "kind", "url", "status", "error", "created", "finished", "result")}
