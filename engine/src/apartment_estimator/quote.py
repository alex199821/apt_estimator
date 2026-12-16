"""One quote, the way the tests measured it: a listing link, or an upload of photos and a description, in; the
bank-appraisal estimate and how it was reached, out.

    from apartment_estimator.quote import quote_link, quote_upload
    result = quote_link("https://www.myhome.ge/...")
    result = quote_upload(description_text, ["/path/01.jpg", "/path/02.jpg"])

Both read the flat (listing_source), then run the tested pipeline (pipeline.run_one): photos graded on Flash Lite,
the description read, the agent's research, the price from the local market copy, the AI appraiser's blend. About
2 minutes. Never the asking price: the listing's prices are removed before anything reads it. progress(step) is
called with "reading", "pricing" and "done" (or "failed").
"""
from dotenv import load_dotenv

from apartment_estimator import listing_source, pipeline
from apartment_estimator.model import get_model

load_dotenv()

# What a quote returns (the pipeline's own fields; no bank figure, no grade)
FIELDS = ("key", "listing_id", "url", "neighbourhood", "area_m2", "building", "estimate", "range", "confidence",
          "confidence_problems", "comparables", "comparable_list", "photo_level", "category", "house_class",
          "building_era", "building_class", "house_type", "stalin_between", "appraiser", "street_level", "complex", "found", "questions",
          "corrections", "inputs", "seconds", "failed")


def _price(blind, answer, progress):
    progress("pricing")
    out = pipeline.run_one(blind, answer, get_model(timeout=60))  # the tests' agent model and timeout
    result = {k: out.get(k) for k in FIELDS}
    progress("failed" if result["failed"] else "done")
    return result


def quote_link(url, progress=lambda step: None):
    """The quote of a myhome.ge or home.ss.ge listing. Raises listing_source.NotPriceable for a link it cannot read."""
    progress("reading")
    blind, answer = listing_source.from_link(url)
    return _price(blind, answer, progress)


def quote_upload(description, photo_paths, progress=lambda step: None):
    """The quote of an uploaded flat: its description and photos. When the description lacks a fact the price needs
    (neighbourhood, area, floor, the building's floors, old or new building) or there is no photo, nothing is priced:
    {"missing": [...]} says what to add."""
    progress("reading")
    blind, answer, missing = listing_source.from_upload(description, photo_paths)
    if missing:
        progress("failed")
        return {"key": blind["key"], "missing": missing, "estimate": None,
                "failed": "The description does not state: " + ", ".join(missing)}
    return _price(blind, answer, progress)
