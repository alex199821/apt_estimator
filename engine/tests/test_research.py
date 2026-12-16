# The agent's research tools (apartment_estimator.research): no price ever reaches the agent, and the facts it
# needs come through. Reads the local crawl and korter export; no network.
import json
import re

from apartment_estimator import research as R

MONEY = re.compile(r"\$\s*\d|\d[\d,. ]*\s*(?:\$|usd|gel|₾|ლარ|დოლარ)", re.I)


def test_prices_and_phones_are_removed_from_texts():
    text = ("The apartment has commercial status. It has no balcony. Price: $118,000; negotiable. "
            "Installment 550 GEL a month. Call +995 555 12 34 56. Built in 2020.")
    out = R.clean(text)
    assert "commercial status" in out and "no balcony" in out and "Built in 2020" in out
    assert "118" not in out and "550" not in out and "555" not in out
    # reposts that state the bank's figure (the test's answer) or a bare price
    for text in ("🔥 Apartment for sale in Vake! 🔥 Bank valuation: 185,000 💥 For sale at 167,000. Bright rooms.",
                 "For sale: 87 m2 apartment, appraised by the bank at 130,000. Newly built.",
                 "3 rooms, 2 bedrooms 💲 116 000 🛏️ All rooms are bright", "The bank has appraised it at 88,000",
                 "🔲 164. 5 მ² 💲 285 000 ☎️ 🏢სართ: 5 / 10"):
        out = R.clean(text)
        assert not re.search(r"185|167|130|116|88|285", out.replace("164", "")), out
    assert "Bright rooms" in R.clean("Bank valuation: 185,000. Bright rooms.")
    assert "built in 2019, 76.5 m²" in R.clean("built in 2019, 76.5 m²")


def test_build_year_is_read_from_text():
    assert R.build_year("A new building, completed in 2019, near the metro") == 2019
    assert R.build_year("აშენებულია 2015 წელს") == 2015
    assert R.build_year("under construction, handover next year") == R.NOW + 1
    assert R.build_year("renovated flat") is None


def test_other_listings_of_apt_042_find_the_reposts_facts_without_prices():
    o = R.other_listings("Vake-Saburtalo", 76, 2, urban_id=46, street_id=7174, rooms=3)
    dump = json.dumps(o, ensure_ascii=False)
    assert "usd" not in dump and not MONEY.search(dump)
    texts = " ".join(t["text"] for t in o["same_street"]["texts"]).lower()
    assert "commercial status" in texts and "datuashvili" in texts
    assert o["same_street"]["listings"] >= 50


def test_streets_buildings_and_korter():
    s = R.street_buildings("Datuashvili", "Vake-Saburtalo")
    assert s["streets_matched"] >= 1 and s["buildings"][0]["listings"] > 50
    names = {c["name"] for c in R.korter("Datuashvili 5")}
    assert {"Blox Nucubidze", "Apex Nutsubidze"} <= names
    assert R.korter("Blox Nucubidze")[0]["completion"] == "2023"
