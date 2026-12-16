"""Save every test apartment's photos to data/photos/<key>/, so the blind test keeps working after a flat is sold
and its listing (and photos) come down. Files are numbered in the listing's order: 01.webp, 02.webp, ...
Already saved files are skipped, so it can be re-run after new apartments are added.

    uv run python scripts/download_photos.py
"""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

import httpx

DATA = Path(__file__).resolve().parents[1] / "data"
PHOTOS = DATA / "photos"


def local_name(url, n):
    ext = Path(url.split("?")[0]).suffix.lower() or ".jpg"
    return f"{n:02d}{ext}"


def save(job):
    url, path = job
    if path.exists() and path.stat().st_size:
        return "kept"
    try:
        r = httpx.get(url, timeout=30, follow_redirects=True)
        r.raise_for_status()
    except Exception as e:
        return f"failed: {type(e).__name__}"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".part")
    tmp.write_bytes(r.content)
    tmp.replace(path)
    return "saved"


def main():
    apartments = json.loads((DATA / "apartments_blind.json").read_text())["apartments"]
    apartments = apartments.values() if isinstance(apartments, dict) else apartments
    jobs = [(u, PHOTOS / a["key"] / local_name(u, n))
            for a in apartments for n, u in enumerate(a.get("photos") or [], 1)]
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(save, jobs))
    failed = [(u, p.parent.name) for (u, p), r in zip(jobs, results) if r.startswith("failed")]
    size = sum(p.stat().st_size for p in PHOTOS.rglob("*") if p.is_file())
    print(f"{len(jobs)} photos of {len({p.parent.name for _, p in jobs})} apartments: "
          f"{results.count('saved')} saved, {results.count('kept')} already there, {len(failed)} failed; "
          f"{size / 1e6:.0f} MB in {PHOTOS.relative_to(DATA.parent)}")
    for u, key in failed:
        print("  failed:", key, u)


if __name__ == "__main__":
    main()
