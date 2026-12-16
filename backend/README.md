# backend

The quote API in front of the engine (FastAPI). A quote takes about 2 minutes, so it runs as a job.

| Call | What it does |
| --- | --- |
| `POST /quotes/link` `{"url": "..."}` | A myhome.ge or home.ss.ge listing link → `{"id", "status": "queued"}` |
| `POST /quotes/upload` (form: `description`, `photos`) | A new listing: its description and 1–40 photos (JPEG, PNG, WebP, ≤ 15 MB each) |
| `GET /quotes/{id}` | The job: `queued` → `reading` → `pricing` → `done` (with the quote) or `failed` (with the reason) |
| `GET /health` | Is it up |

An upload is priced only when its description states the neighbourhood, area, floor, the building's floors and
old or new building; otherwise the job fails and says what is missing.

Every request is logged in `data/quotes.sqlite` (kind, link, time, how it ended) to see whether people send the
same links. Uploaded photos are kept in `data/uploads/`. Both stay off git. No users, limits or caching yet.

## Run

```bash
uv sync
uv run uvicorn app.main:app --port 8000      # try it at http://localhost:8000/docs
uv run pytest                                # no network, no model calls
```

The engine (`../engine`) is installed from its folder; it reads `../engine/.env` and the local market copy.
