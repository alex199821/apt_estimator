# backend

The quote API in front of the engine (FastAPI). A quote takes about 2 minutes, so it runs as a job.

| Call | What it does |
| --- | --- |
| `POST /quotes/link` `{"url": "..."}` | A myhome.ge or home.ss.ge listing link → `{"id", "status": "queued"}` |
| `POST /quotes/upload` (form: `description`, `photos`) | A new listing: its description and 1–40 photos (JPEG, PNG, WebP, ≤ 15 MB each) |
| `GET /quotes/{id}` | The job: `queued` → `reading` → `pricing` → `done` (with the quote) or `failed` (with the reason) |
| `GET /quotes/usage` | This month: `limit`, `used`, `quotes_left`, `running`, `running_limit`, `resets` |
| `GET /listings?limit=20&offset=0` | My priced flats, newest first: facts and latest estimate, one row per flat |
| `GET /listings/{id}` | One flat and every quote of it |
| `DELETE /listings/{id}` | Take a flat off my list (its quotes still count this month) |
| `GET /health` | Is it up |
| `POST /auth/register` `{"email", "password"}` | New account (password 8+ characters) → `201` |
| `POST /auth/login` `{"email", "password"}` | `{"access_token", "token_type": "bearer", "expires_in"}` (24 h) |
| `GET /auth/me` | The logged-in user; send the header `Authorization: Bearer <access_token>` |

An upload is priced only when its description states the neighbourhood, area, floor, the building's floors and
old or new building; otherwise the job fails and says what is missing.

Every request is logged in `data/quotes.sqlite` (kind, link, time, how it ended) to see whether people send the
same links. Uploaded photos are kept in `data/uploads/`. Both stay off git. Brute-force limits: 5 wrong passwords per email or 20 per connection in 15 minutes, 2 registrations per connection an hour; past either the answer is `429` with `Retry-After`, the password not checked (table `auth_attempts`, kept a day). Behind an HTTPS proxy set `TRUST_PROXY=1` so the visitor's address comes from `X-Forwarded-For`. Passwords are stored only as Argon2 hashes (`users` table in PostgreSQL). Every quote call needs a login (header `Authorization: Bearer <access_token>`); a user sees only their own quotes, and each quote is logged with its user. Limits: 10 quotes per user and calendar month (UTC), 2 being priced at a time; past either the answer is `429`, with nothing queued. Quotes that fail (refused link, upload missing facts, our error) do not count. Every quote reply carries `quotes_left` and `resets`. No caching yet.

## Database

PostgreSQL 17 in Docker (`db` service; this Mac's port **5434**, since 5432 and 5433 are other projects'). Tables:
`users`, `quotes` (every request, its status and result), `listings` (one row per flat a user priced). Data lives in
the `pgdata` volume. Schema changes are Alembic migrations in `migrations/versions/`; the API applies them on start.
`backend/.env` holds `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` (never in git). `make db` starts it,
`make psql` opens a SQL prompt. Tests make a throwaway database on the same server and drop it.

## Run

`backend/.env` holds `BACKEND_SECRET_KEY` (32+ random characters; it signs login tokens). It is never in git; make
one with `python3 -c "import secrets; print('BACKEND_SECRET_KEY=' + secrets.token_urlsafe(48))" > .env`.

```bash
uv sync
uv run uvicorn app.main:app --port 8000      # try it at http://localhost:8000/docs
uv run pytest                                # no network, no model calls
```

The engine (`../engine`) is installed from its folder; it reads `../engine/.env` and the local market copy.
