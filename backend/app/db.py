"""The backend's PostgreSQL tables (the user, 17 Dec 2026: "yeah lets do posgresql"). Changes to them are Alembic
migrations (backend/migrations/); `alembic upgrade head` brings a database up to date.

    users     one per account: email, Argon2 hash of the password
    quotes    every quote request: who, link or upload, status, the result (counts toward the monthly limit)
    listings  one per flat a user analysed: its facts and latest price; its quotes are its history
    upload_checks  every check of an upload before pricing (what it lacks)
    auth_attempts  failed logins and registrations, for the brute-force limits (kept a day)
"""
import os

from dotenv import load_dotenv
from sqlalchemy import (JSON, Column, DateTime, ForeignKey, Index, Integer, MetaData, Numeric, String,
                        Table, Text, UniqueConstraint, create_engine, func)
from sqlalchemy.dialects.postgresql import JSONB

load_dotenv()
metadata = MetaData()
Json = JSON().with_variant(JSONB(), "postgresql")

users = Table(
    "users", metadata,
    Column("id", Integer, primary_key=True),
    Column("email", String(320), nullable=False, unique=True),     # lower-case
    Column("password_hash", Text, nullable=False),                 # Argon2 (auth.py); never the password itself
    Column("created", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("last_login", DateTime(timezone=True)),
)

listings = Table(
    "listings", metadata,
    Column("id", Integer, primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
    Column("listing_key", String(80), nullable=False),     # myhome:<number>, ss:<number> or upload:<text fingerprint>
    Column("source", String(16), nullable=False),          # myhome, ss or upload
    Column("url", Text),
    Column("neighbourhood", String(120)),
    Column("address", Text),
    Column("area_m2", Numeric(8, 2)),
    Column("floor", Integer),
    Column("floors_total", Integer),
    Column("building", String(8)),                         # old or new
    Column("rooms", Integer),
    Column("bedrooms", Integer),
    Column("renovation", String(40)),                      # the photos' level (modern, standard, ...)
    Column("house_type", String(40)),                      # an old building's kind as the AI judged it
    Column("estimate_usd", Numeric(12, 0)),                # the latest quote's bank-appraisal estimate
    Column("range_low_usd", Numeric(12, 0)),
    Column("range_high_usd", Numeric(12, 0)),
    Column("confidence", String(10)),
    Column("photos", Integer),
    Column("description", Text),                           # an upload's text as sent
    Column("last_quote_id", String(32)),
    Column("first_analysed", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("last_analysed", DateTime(timezone=True), nullable=False, server_default=func.now()),
    UniqueConstraint("user_id", "listing_key", name="listings_user_listing"),
)
Index("listings_user_last", listings.c.user_id, listings.c.last_analysed.desc())

quotes = Table(
    "quotes", metadata,
    Column("id", String(32), primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id", ondelete="SET NULL")),   # None: from before logins
    Column("listing_id", Integer, ForeignKey("listings.id", ondelete="SET NULL")),
    Column("kind", String(8), nullable=False),             # link or upload
    Column("url", Text),
    Column("listing", String(80)),                         # the listing key, as in listings.listing_key
    Column("photos", Integer),
    Column("status", String(10), nullable=False),          # queued, reading, pricing, done, failed
    Column("error", Text),
    Column("result", Json),
    Column("created", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("finished", DateTime(timezone=True)),
)
upload_checks = Table(
    "upload_checks", metadata,                             # POST /quotes/check: what an upload lacks (30 a month)
    Column("id", Integer, primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
    Column("listing", String(80)),                         # upload:<text fingerprint>, as in quotes.listing
    Column("photos", Integer),
    Column("result", Json),                                # what was found and what is missing
    Column("created", DateTime(timezone=True), nullable=False, server_default=func.now()),
)
Index("upload_checks_user_created", upload_checks.c.user_id, upload_checks.c.created)

auth_attempts = Table(
    "auth_attempts", metadata,                             # failed logins and every registration (auth.py limits)
    Column("id", Integer, primary_key=True),
    Column("kind", String(16), nullable=False),            # login_failed or register
    Column("email", String(320)),                          # lower-case, as typed (may not be an account)
    Column("ip", String(64)),
    Column("created", DateTime(timezone=True), nullable=False, server_default=func.now()),
)
Index("auth_attempts_email", auth_attempts.c.kind, auth_attempts.c.email, auth_attempts.c.created)
Index("auth_attempts_ip", auth_attempts.c.kind, auth_attempts.c.ip, auth_attempts.c.created)

Index("quotes_listing", quotes.c.listing)
Index("quotes_user_created", quotes.c.user_id, quotes.c.created)



def url():
    """The database's address: DATABASE_URL, or built from POSTGRES_* in backend/.env (DB_HOST and DB_PORT: Docker
    sets db:5432; outside Docker this Mac's port 5434)."""
    if os.environ.get("DATABASE_URL"):
        return os.environ["DATABASE_URL"]
    user, password = os.environ.get("POSTGRES_USER", "apt"), os.environ.get("POSTGRES_PASSWORD", "")
    host, port = os.environ.get("DB_HOST", "localhost"), os.environ.get("DB_PORT", "5434")
    return f"postgresql+psycopg://{user}:{password}@{host}:{port}/{os.environ.get('POSTGRES_DB', 'apt')}"


def engine(address=None):
    return create_engine(address or url(), pool_pre_ping=True, future=True)


def migrate(address=None):
    """Brings the database up to the newest migration (backend/migrations/versions)."""
    from alembic import command
    from alembic.config import Config
    from pathlib import Path
    cfg = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", (address or url()).replace("%", "%%"))
    command.upgrade(cfg, "head")
