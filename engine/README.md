# apartment-estimator

Estimates a Tbilisi apartment's price from live myhome.ge listings: a **bank-appraisal level**, a **likely
sale price** and a **liquidation price** (sell within about a week). A Gemini agent (LangChain) reads the
listing and writes the answer; plain code finds the comparables and does every calculation.

## Setup

```bash
uv sync
cp .env.example .env    # AI_MODEL=google_genai:gemini-3.8-flash, and either GOOGLE_API_KEY
                        # or GOOGLE_CLOUD_PROJECT (Vertex AI, after `gcloud auth application-default login`)
```

## Run

```bash
uv run python -m apartment_estimator.agent        # terminal chat: paste a myhome.ge link
uv run python -m apartment_estimator.web          # the form: http://localhost:8765
uv run python -m apartment_estimator.model        # checks the model connection
uv run pytest                                      # no network, no model calls
```

## Quote a flat

Two ways in, both priced by the tested pipeline (`pipeline.py`, the code the blind test runs), about 2 minutes:

```python
from apartment_estimator.quote import quote_link, quote_upload
quote_link("https://www.myhome.ge/...")                   # a myhome.ge or home.ss.ge listing
quote_upload(description_text, ["01.jpg", "02.jpg"])      # photos and a detailed description
```

An upload is priced only when its description states the neighbourhood, area, floor, the building's floors and
old or new building, and there is at least one photo; otherwise the answer lists what is missing. Prices in a
listing or description are removed before anything reads it. The main search reads the local market copy
(`scripts/crawl_market.py`, every 3 days); without a fresh copy it searches myhome.ge live.

## How it works

| File | What it does |
| --- | --- |
| `myhome.py` | Reads myhome.ge search pages and listing pages (the JSON inside each page) |
| `estimate.py` | The algorithm: filter, merge duplicates, adjust for renovation and floor, median, three prices |
| `tools.py` | Two LangChain tools: `read_listing` and `estimate_price` |
| `agent.py` | The Gemini agent: instructions, tools, backup model, terminal chat |
| `web.py` | The form: type the flat's facts, get the quote and what would firm it up (no AI model) |
| `model.py` | Gemini through Vertex AI or an API key |

One estimate reads up to 5 search pages (24 listings each) and up to 60 listing pages (condition is only
there), with 1 second between requests: about a minute.

## Accuracy so far

Checked against real bank valuations, on listings captured live on 8 Dec 2026 (`tests/data`):

| Apartment | Our bank-appraisal level | Bank | Gap |
| --- | --- | --- | --- |
| Saburtalo, Nutsubidze plateau, 80 m², 5/5 | $101,000 | $105,000 | −4% |
| Chughureti, 66 m², 2/2 | $100,000 | $100,000 | 0% |
| Vake, Axis Tamarashvili, 111 m², 7/14 | $292,000 | $285,000 | +3% |

`APPRAISAL_FACTOR` (0.94) was fitted on these same three, so the table is not yet proof. Add every new
bank-valued apartment to `tests/test_estimate.py` before changing a factor; 20–30 are needed.

## Known limits

- myhome.ge loads a Cloudflare bot check. If requests from a server get challenged, run from a home
  connection or fetch pages with a real browser (Playwright) and pass the HTML to `parse_search`/`parse_listing`.
- Comparables come from the whole neighbourhood. Mixed areas (Vake: 10-year-old blocks next to luxury
  towers; Chughureti: quiet streets next to tourist streets) need building age and distance filters next.
- Renovation costs (`RENOVATION_USD_M2`) and floor factors are starting guesses.
- robots.txt allows listings as input for one person's estimate (`ai-input=yes`), not for training (`ai-train=no`).
