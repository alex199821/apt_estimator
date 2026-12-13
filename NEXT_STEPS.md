# Next steps

## Holdout: 60 flats, apt_121-apt_180 (13 Dec 2026)

All 60 were run on 13 Dec 2026 (run 2026-12-13_1646_holdout), totals only.
Never change the program because of any of the 60.

Third search (13 Dec, afternoon), at the user's word: 10 more flats, apt_171-apt_180. Solid: apt_171-apt_175. Weaker
(`holdout_weak`): apt_176-apt_180. The holdout is now 42 solid and 18 weak.
- Most had been in the saved candidates all along: the earlier repost filter (size within 8 m2 and the same figure, any floor)
  hid them. Use area within 1.2 m2 + same floor + same figure, then confirm with photo hashes.
- myhome.ge phrases re-searched with slices split until none reached the site's 120-result cap: almost nothing new.
- Removed ss.ge listings still open by direct link (no price), but the site's search hides them; a web search finds some.
  About 14 such valuations were seen in snippets without a listing ID, so they could not be added.
- Other property types searched too (flats are sometimes filed as house or hotel); gancxadebebi.ge: two valuations, both from
  2025, too old; saxliko.ge: none for a flat.
- brokeri.ge: about 1,000 of its 4,012 pages read (stopped, slow).
- apt_176: the listing's neighbourhood field is wrong (Sop. Dighomi; really Saburtalo, Vazha-Pshavela II quarter).

### Second search: apt_157-apt_170

Second search the same day, at the user's word: bank names, misspellings (შეპასება, შესაფასა) and all word forms on ss.ge and
myhome.ge (~4,100 listings' text read), livo.ge (same listings as myhome.ge), all 1,137 makler.ge and 603 place.ge flats for
sale (no bank valuations there). Not read: binebi.ge (robots.txt bars its search), korter.ge, mymarket.ge (bot check). It gave 3 new
flats (apt_157, apt_158, apt_159); everything else was a repost or gives no figure. Both big sites are exhausted for now:
new cases come only with new listings, so repeat the search weekly.
The weaker cases listed below were added too, at the user's word: apt_160-apt_170. The 13 weaker ones (apt_158-apt_170) carry
`holdout_weak` (the reason) in bank_valuations.json, from `bank_figures.HOLDOUT_WEAK`: score them apart from the other 37.
apt_165 (no neighbourhood) and apt_169 (Okrokana, not in URBAN_IDS) may not be priceable.

### First search (apt_129-apt_156): ss.ge searched for the first time

ss.ge's search reads the whole description: `https://home.ss.ge/ka/real-estate/l/Flat/For-Sale?cityIdList=95&currencyId=2&searchString=<word>&page=N`
(16 a page, data in __NEXT_DATA__ pageProps.applicationList; `query=` is ignored). 30 phrases gave 539 listings; the same
day's myhome.ge search used the old phrases plus 14 more. Every figure hand-checked, reposts caught by area/floor and by
photo hashes. Added 28 flats, apt_129-apt_156 (20 saved from ss.ge, 8 from myhome.ge), all in
`bank_figures.HOLDOUT`: locked, NOT run, never tune on them. First 128 entries unchanged by the rebuild.

Weaker evidence (first left out, then added as apt_160-apt_170):
- Priced "at the bank valuation", no figure stated: my 26998524 (Mirian Mepe, 55 m2), my 26513002 (Varazi, 60 m2),
  ss 37199290 (Grozny 11a, 73 m2), ss 36877826 (Brtskinvale 54, 77 m2), ss 35853933 (Tabidze 41, 187 m2),
  ss 37550095 (100 m2, no street).
- "Valued at", no bank named: ss 37303034 (Permtserta 1), ss 37376217 (Petre Iberi), ss 37561410
  (Tsintsadze 1).
- Other: my 26521487 (Okrokana: neighbourhood not in URBAN_IDS), ss 37655310 (Tsatskhvebi: built in May).
Rejected: valued before renovation or without it (Machavariani 63; ss 36473570, 35122658, 37476195), at the time of an old
mortgage (ss 36476407), 1+ years old (Mirian Mepe 120 m2, Budapest St 83 m2, my 15019132, ss 33741565, ss 33648822, my
22329652), garage or attic included (Vazha-Pshavela III-23, Tsabadze), a house (ss 37358986), conflicting facts
(Tsatskhvebi ss 37300607 / 37531846), reposts of apt_005 (ss 37606536) and apt_034 (ss 37589444).

## Push to 95% within 5% (11 Dec 2026, afternoon): replay, AI appraiser, income method

The user's order: reach the goal; never argue a ceiling. Every run since 06:37 sits at 43–47 of 114 within 5%.

**Tools built**
- `scripts/replay.py`: re-prices all 114 flats from the crawl with a saved run's inputs in ~2 s (live search
  emulated: newest 2 pages per condition). Fidelity: median 0.6–0.9% from the live run per flat, same scores.
  Use it to try any pricing rule before a live run.
- `scripts/ai_appraiser.py`: the bank's market approach done by the model: picks the 3–6 listings most like the
  flat, adjusts each for what our rules miss, weights them. `--photos` adds the flat's photos and each candidate's
  first photos (live search, saved in data/ai_appraiser/search/); `--research` adds the run's FOUND lines.
  Answers in data/ai_appraiser/<run><tag>.json.
- `scripts/income_method.py` + `scripts/crawl_market.py --rent` (data/rent_full.json.gz): the income method an
  appraiser named to the user (rent ÷ the area's capitalization rate, weighted with the market value).
- `src/apartment_estimator/reposts.py`, `photos.subject_era/label_comparable_eras/EraCache`, the era inputs in
  `estimate_price` and `blind_test.py` (era of the building from the flat's and its reposts' photos).

**Measured (replay of run 1444 inputs, 114 flats; within 5% / within 10% / median)**
| Variant | ±5% | ±10% | median |
|---|---|---|---|
| current (no era) | 43 | 76 | 6.9% |
| era: same-era comparables + factors (as built in run 1444) | 39 | 73 | 7.0% |
| class only, market-measured: economy ×0.93, business ×1.036, premium ×1.15 | 48 | 76 | 6.7% |
| corrections by neighbourhood/district/condition/class/size/street/bank (leave-one-out) | 38–45 | 73–79 | — |
| parameter sweeps (outlier cut, area band, size exponent) | 40–47 | 73–77 | — |
| gradient-boosted market model (crawl, 31k listings) alone | 41 | 62 | 8.2% |
| AI appraiser (text) alone | 42 | 78 | 7.9% |
| current + AI (text) 0.75/0.25 | 48–51 | 79–83 | 6.1–6.7% |
| current + AI + GBM 0.5/0.3/0.2 | 48 | 83 | 5.8% |

| AI appraiser with photos (flat + 12 candidates × 3 thumbnails) alone | 36 | 68 | 7.9% |
| AI appraiser stating the flat's percentile among all comparables, alone | 44 | 83 | 6.4% |
| gemini-3.1-pro-preview as appraiser (71 flats): same signal as Flash (+0.43), blend 31 vs 28 of 71 | | | |
| income method, neighbourhood yield (rent ×12 ÷ cap rate, city or district) | 41–46 | 66–75 | — |
| income method, rents on the flat's own street | 31–36 | 73–74 | — |

The AI's shift from our figure points toward the bank: corr(AI − current, bank − current) +0.38 (text), +0.44
(text + research), +0.38 (photos), +0.43 (Pro). Photos add noise, not judgement; text + research is kept.
Income method: gross yields new 7.2% (4.9–8.4%), old 6.7%; the flat's yield against its area's says nothing about
the bank's deviation (corr +0.03 city, −0.04 district, +0.03 street). Same-building rentals (28 flats): +0.27, too
few to use yet. Rentals per test flat are saved in data/income/<key>.json (13,057 listings).

**Kept (built into the estimator, 11 Dec 2026):** `estimate.CLASS_FACTOR` (class only, era not priced, same-era
comparables off: `ERA_SAME_MIN = None`), and the AI appraiser in `estimate_price` (`appraiser_brief`; blend weight
0.25 in logs; the blind test builds the brief from the facts, photo readings and the agent's `building_research`).
`blind_test.py --all --local` runs without LangSmith (its monthly trace limit is used up).

**Live run 2026-12-11_1555** (local, no LangSmith; class factors + AI appraiser, 15.6 min, 114 flats): median 6.3%
(best yet), ±3% 27, **±5% 47 (41%)**, **±10% 82 (72%)**, ±20% 110 (96%), lean −1.4%. Against 1444: ±5% 43 → 47,
±10% 79 → 82; against 0444 (blind-3c4b71ea): ±5% 46 → 47, ±10% 74 → 82, ±20% 105 → 110. apt_033 failed (as before).
apt_107 +16.5 → +4.1%, apt_038 +20 → +16.3%.

**LangSmith (11 Dec 2026):** the "Personal" org is on the free plan (tier free_10_2026, no payment method): 5,000
base traces a month, 4,841 used by 11 Dec (billing API: 24.2 LSU at 0.005 per trace), so ingestion is refused
(429 "Monthly unique traces usage limit exceeded") until the period ends on 1 Jan 2027, or until a payment method
is added. Used by: blind experiments (~115 traces a run, 18 runs since 9 Dec), stray traces of model calls made in
threads (era votes: 3 traces per flat, in project apartment-estimator-blind-test), and every script's model calls
(.env had LANGSMITH_TRACING=true and LANGSMITH_PROJECT=tema-ops, shared with the other app). Fixed: .env now has
tracing off and project apartment-estimator; blind_test.py turns tracing on for itself (off with --local); the era
votes run in the flat's context (one trace per flat).
**Then replaced by Arize Phoenix** (the user: LangSmith's $0.005 a trace is too expensive): free, on this machine,
UI http://localhost:6006 (start: the "phoenix" entry in .claude/launch.json, or `uv run phoenix serve`; data in
~/.phoenix). `blind_test.py --all` traces each flat as one trace (project apartment-estimator-blind-test) and logs it
to an experiment on the dataset "apartment-estimator-blind" with scores error_pct, abs_error_pct, within_3/5/10/20pct
and confidence; `--local` = results file only; `--langsmith` = the old LangSmith path. Saved runs upload with
`uv run python scripts/phoenix_log.py data/blind_results/<run>.jsonl` (0444, 1444, 1555 and 1634 are uploaded).
Each experiment shows only its own flats (a dataset split named by them, e.g. "5 flats: 014 026 038 077 107"), not
"No Run" for the rest; inputs are labelled fields (flat, address, details, description), outputs read "🟢 Acceptable
-5.7% · ours · bank · confidence · found". Each flat's trace id is saved in the results file, so a re-upload keeps its
cost, tokens and latency (Phoenix prices Gemini 3.8 Flash itself: about $0.04 a flat).
**Same-class neighbour streets (11 Dec 2026, the user's idea).** src/apartment_estimator/street_peers.py: an AI
judge (Gemini Flash, temperature 0) picks, per street, the nearby streets of its neighbourhood a buyer would take as
the same class (names and listing counts only, no prices; the flat's full address as its name); cached in
data/street_peers.json, names from data/street_names.json (build_names()). Mayakovsky: quiet streets by Mushtaid
Garden, not Tsereteli; Abashidze: Paliashvili first. Placed 86 of the 93 test streets. Measured on 114 flats (1555
inputs): pooling them into a thin street's level (streets.PEERS, off) 48 -> 48 within 5%, 76 -> 77 within 10%;
comparables only from street + same-class streets 31-36 within 5% (worse, not kept); labels for the AI appraiser
(scripts/ai_appraiser.py --street-class), 3 runs each, blend weight 0.25: 47/47/47 -> 48/48/48 within 5%, averaged
AI 46 -> 49, but 82 -> 80 within 10%. Wired into the live tool (11 Dec, the user: "run it"): appraiser.STREET_CLASS,
and tools.estimate_price has the judge rule on the flat's street first (once per street, cached). Smoke run 1826 (3
flats, local): no errors; full run with it started 18:2x.
Full run 17:38 (Phoenix): 46 within 5% (40%), 80 within 10%, 29 within 3%, median 6.4%, $4.67, 63 s a flat; the
same as 1555 (47/82) within run-to-run noise. apt_033 fails every run: "No comparable listings".

**Open: a hung model call.** On 11 Dec a Gemini call hung 18 min (then "Server disconnected") right after myhome.ge
took 6 min on one search: the 60 s timeout is per network read, not per call, so one stuck call stalls a flat. Needs a
wall-clock limit per call (or per flat) with a retry.

**Locked holdout, 8 flats (11 Dec 2026, the user: "now now"): apt_121-apt_128.** Of the bank-quoting listings in the
10 Dec crawl (21 distinct flats not matching a test flat by a loose check) and the 10 Dec live search (275 with a
figure: all but 13 distinct flats are test flats under other listing ids), hand-checked: 7 kept (25241146 Avlabari,
26470340 Lisi lake, 26808372 Ortachala, 26573168 Digomi 1-9, 26743873 Mukhiani, 26810834 Didi Digomi, 26930655
Saburtalo), plus apt_121. Left out: 4 reposts of test flats (caught by scripts/add_listing.py), valuations 1-2 years
old or "before the renovation", a phone number taken for a figure, parking or garage or a 64 m2 attic in the figure,
a house, a 2023 listing, one flat with conflicting facts. So myhome.ge's bank-quoting listings are nearly all in the
set already: new holdout flats come only as new listings appear. Run: `blind_test.py --all --holdout`; never tune on it.
(Earlier count, before the hand check:) 19 bank-quoting flats in the crawl are not in the test set (crawl listings with a valuation phrase and a $ figure:
314, 105 flats after merging reposts, 86 already in). By the user's rule they would join the locked holdout.

Facts behind it: the bank's figure lands anywhere in the flat's comparables' adjusted spread (deciles 9 10 14 9 12
12 20 11 9 8): the median cannot place it, something about the flat must. Group-level corrections do not help:
the error is per flat. Runs agree with each other (median spread 1.3%), the AI's runs too (0.9%).
Era (2000-2012 same-era comparables) hurt apt_055 and apt_003 (+5 → −17%, −1 → −16%): not kept as built.

## Detailed listings only (the user, 11 Dec 2026), and the two product modes

The user's product: (1) the owner types the facts and uploads photos, and is asked for everything that makes the
quote precise; (2) a myhome.ge link: after reading the listing, say what is missing ("give us X and Y and the
quote is much more precise; without them, a rougher ballpark"). And: test only flats whose listing has 5+ details.

`scripts/listing_details.py` counts the detail fields the seller filled on the flat's own page (`--min 5` gives
the keys: 25 test flats). Note: the project's .env points GOOGLE_APPLICATION_CREDENTIALS at
`<folder of GOOGLE_APPLICATION_CREDENTIALS in .env>`, so a sign-in must be refreshed there:
`CLOUDSDK_CONFIG=<folder of GOOGLE_APPLICATION_CREDENTIALS in .env> gcloud auth application-default login` (the plain command refreshes the
default folder, which the project does not read).

**Live run `2026-12-11_1415`** (LangSmith `blind-88e6d5fe`, 4.1 min, 8 at a time, no failures), the 25 flats with
5+ details: median 3.9%, ±3% 10/25 (40%), ±5% 15/25 (60%), ±10% 17/25 (68%), ±20% 24/25, lean +1.2%. Same as
run 1331 on these flats (3 moved by 1+ point: apt_037 +4.2 → +1.2, apt_036 +2.2 → +1.1, apt_026 +16.4 → +18.2).
Confidence inside this set: high 4 flats 50% within 5% (two of them are the complex misses apt_013, apt_022),
medium 12 flats 75%, low 9 flats 44%.

The 8 misses beyond 10%, with the seller's ask used only to diagnose:
- The bank disagrees with the market (our quote within ±5% of the seller's own ask): apt_076 −15% (ask 13% under
  the bank), apt_013 −13% (ask 13% under), apt_026 +18% (ask 12% over), apt_024 +14% (ask 8% over). A market
  method cannot reach these; only the bank's view of the building would.
- We price the flat above its own seller: apt_077 +42% (30% over the ask), apt_107 +17% (14% over), apt_022
  +12.5% (12.5% over; bank = ask), apt_038 +20% (10% over). Something about the flat or building the seller knows
  and we don't: these are the ones more facts can fix. The research asked the right questions on two (apt_077:
  house number or complex on Tskneti Hwy, year built; apt_107: house number on Ioseliani St); on apt_022 and
  apt_038 it asked nothing.
- The close 15 average 1.1 open questions, the far 8 1.4: the questions do not separate them.

### The 8 big misses one by one (run 1415; photos, comparables and crawl checked by hand, 11 Dec 2026)

| Flat | Miss | What happened | Fix to test |
|---|---|---|---|
| apt_077 Bagebi 115 m² 6/8 | +42% | A 2000s building (gas meter and pipes on the facade, Soviet blocks next door, renovation ~2013) labelled "new"; the 8-floor flats on Tskneti Hwy are brand-new complexes (Archi, Tskneti Hwy 65) asking ~$2,650/m². Older buildings there ask $1,340 (6 floors). Bank $1,548. | Building era from exterior photos (scripts/photo_era.py: 2000–2012 −9%) for the subject AND the comparables |
| apt_038 Vake 37 m² old 6/8 | +20% | Dated 1990s renovation. Comparables with a new renovation ask ~$2,850/m², dated ones ~$2,420 (one in its own building, Chavchavadze 75 at $2,287); we take off only a flat $200/m² for the renovation gap, which at Vake prices is ~$430. | Renovation gap as a share of the price level, not fixed $/m²: measure on the crawl |
| apt_026 Saburtalo 250 m² 3/10 | +18% | Very large, 2000s building and renovation; comparables 175–325 m² spread $1,160–2,280, many frames. Bank $1,320. | Era (as apt_077); few true peers at this size |
| apt_107 Saburtalo 103 m² 4/4 | +17% | A 4-storey building compared with towers: Saburtalo new renovated 75–135 m² ask $1,868/m² in buildings of ≤5 floors vs $2,311 at 16+. Same street, 4 floors: ~$2,050. Seller priced at the bank. | Building height class of comparables (tested on 10 Dec as an adjustment, not kept; retest as matching) |
| apt_076 Avlabari 65 m² 16/23 | −15% | High floor in a tower with an Old Tbilisi panorama; floor factor is 1.0 for every middle floor. City-wide, new towers of 16+ floors: floors 11–15 ask +2.8% (1,784 listings), floors 16+ +5.8% (1,629). Avlabari floor 15+ $2,359 vs $2,195. Seller asks 13% under the bank. | High-floor factor for towers (+3% / +6%), on subject and comparables |
| apt_024 Digomi 96 m² old 5/6 | +14% | A Khrushchev-series flat enlarged to 96 m² by an extension (the research found it in reposts). Old buildings mentioning an extension ask −6% to −7.5% (160 listings, 95% −10 to −5); Khrushchev −4% to −6% (81). | Extension and Khrushchev factors (both from the text; ask the owner) |
| apt_013 Nadzaladevi 60 m² 9/11 | −13% | Retro Dadiani: the bank values the complex far above the market (ask 13% under the bank). Our +10% complex factor rests on ONE 90 m² penthouse reposted twice. | Bank figures for the complex, not reachable from asks |
| apt_022 Vashlijvari 64.5 m² 15/17 | +12.5% | Kinor Vashlijvari complex factor 1.08 from 4 "listings" that are ONE designer flat (65 m², 7/17) reposted under 3 street IDs; the same building is also in the directory as "Kinor" (5, ~−4%) and "Kinori" (~−10%). Area includes 10.2 m² of balconies (plan: 54.3 + 10.2). Without the factor ≈ +5.6%. | Collapse reposts inside a complex (same m², floor, floors, price ±5%, any street) and merge name variants; but Retro Dadiani then loses its factor (apt_013 −13 → ~−21%) |

Two kinds: building type the comparables don't share (077, 026, 107: 2000s or low-rise buildings among new towers;
024: Khrushchev with extension; 076: high floor in a tower) — fixable with facts about the building; and the bank
crediting a complex or view more than the market (013, part of 076) — not reachable from asking prices.

Earlier, from the saved full runs (same pipeline):

| Run | Flats | Median miss | ±3% | ±5% | ±10% | ±20% |
|---|---|---|---|---|---|---|
| 0711, 5+ details | 25 | 4.2% | 40% | 60% | 68% | 92% |
| 1257, 5+ details | 25 | 4.4% | 32% | 56% | 64% | 96% |
| 1331, 5+ details | 25 | 4.2% | 36% | 60% | 68% | 96% |
| 1331, 0–4 details | 89 | 6.7% | 18% | 34% | 70% | 94% |

- Detailed listings are either close or far: 15 of 25 within 5%, 8 beyond 10%; ±10% is no better than the rest.
  The far ones: apt_077 +42% (building likely older than its "new" label), apt_038 +20% (Vake, old, 37 m²), apt_107
  +16.5%, apt_026 +16.4% (250 m²), apt_076 −15% (Avlabari, 16/23), apt_024 +13.9%, apt_013 −13.3% (Retro Dadiani),
  apt_022 +12.5% (Kinor Vashlijvari). Their details don't explain them (same fields as the close ones).
- Posted Sep 2026 or later and 5+ details: 21 flats, 67% within 5%, 71% within 10% (before Sep: 4 flats, 25%).
- The estimator prices none of these fields (heating, parking, hot water, material...): the gain is what a fully
  filled listing signals (a careful seller: true area, true condition, a standard building), not the information
  itself. So asking for heating or parking in the typed-in mode would not by itself sharpen a quote.
- One agent (broker 3418): 6 test flats, lean +15% (apt_077 +42, apt_101 +16.6, apt_107 +16.5, apt_110 +15.0,
  apt_071 +7.6, apt_063 −2.8); each quotes "a bank valuation" in its own text, bank not named. Either one
  conservative bank/appraiser or flats the bank marked down; cannot be used in a quote (the agent is not a fact
  of the flat) but worth knowing when reading misses.

How wide the misses are by what is known at quote time (run 1331; run 0711 alike):

| Tier | Flats | ±5% | ±10% | half within | 80% within | 90% within |
|---|---|---|---|---|---|---|
| 5+ details, confidence medium/high | 16 | 69% | 69% | 3.9% | 13.3% | 16.5% |
| 5+ details, low | 9 | 44% | 67% | 7.4% | 13.9% | 16.4% |
| 0–4 details, high | 18 | 61% | 94% | 4.5% | 7.4% | 8.8% |
| 0–4 details, medium | 34 | 32% | 65% | 6.7% | 15.0% | 16.9% |
| 0–4 details, low | 37 | 22% | 62% | 8.2% | 17.6% | 18.8% |

The quote's band today is a fixed ±1.5% (BANK_BAND) whatever is known: it should come from this table.

What the form (web.py) already has: typed facts, fill from a link (site's condition label, no photo check, no
research), questions that change the price first, confidence problems with "would help". Missing for the two
modes: photo upload and the photo check in the form; the research (reposts, description) in link mode; a band that
widens with what is missing ("precise" vs "ballpark"), measured as above.

## Owner's facts priced (balcony, commercial status, year built), 11 Dec 2026

`scripts/measure_owner_facts.py` reads each fact from the seller's text in the full crawl (29,795 listings after
reposts with a yardstick cell, 25,167 with a text) and compares asking $/m2 with listings without it in the same
neighbourhood, building type, condition and size band, also after the street's own level (leave-one-out):

| Fact | Listings | Gap | After street |
|---|---|---|---|
| "no balcony", new building, floor 2+, vs balcony mentioned | 16 | −7% (95% −16 to +4) | −5% |
| "no balcony", new building, all floors, vs balcony mentioned | 23 | −5% | −9% (−16 to −1) |
| "no balcony", old building, floor 2+ | 20 | +7% (−1 to +14) | +10% |
| balcony mentioned vs not mentioned | 6,181 | +0.3% | +0.7% |
| 2+ balconies vs 1 (new) | 693 | +1.6% | +2.1% |
| terrace (new) | 488 | −2.7% | −2.8% |
| apart-hotel (new) | 17 | +3% | +6% |
| commercial / non-residential status | 3 | too few | |
| year stated, new 1990–2009 | 19 | −17% (wide) | |

- **Commercial status cannot be measured from asking prices**: sellers state it in 3 of ~30,000 listings ("suitable
  for commercial space" is first-floor marketing, not the registry status). Stays a confidence problem only.
  Calibrating it needs bank figures for commercial-status flats (apt_042 is the only one: +18.8%).
- **Year built**: as measured before (section on building age below): real (−6% for 2013–2021), but the comparables
  nearby already carry it; not priced.
- **No balcony: built** (`NO_BALCONY_FACTOR = 0.95`, estimate.py; new building, floor 2+, not half-basement, owner or
  research says no balcony). Old buildings excluded (a missing balcony there is usually glazed into the rooms).
  Evidence is thin (the 95% range includes 0), the bank leans the same way. Replay of runs 1257 and 1331: only
  apt_042 qualifies, +18.8% → +12.8%; no flat crosses a threshold (±5% / ±10% counts unchanged). apt_110 (+15.0%,
  no balcony) is a first floor (new first floors without a balcony: 3 listings, not priced). Tests: 68 pass.
- Not run live: Gemini's Google Cloud sign-in had expired (`gcloud auth application-default login` needed).

**Found on the way: how fully the flat's own listing is filled in predicts the ±5% hit rate.** On the 110 test flats
with a saved page, counting filled detail fields (balconies, balcony area, hot water, heating, parking, windows,
material, storeroom, bathrooms, build year, living room, ceiling height, porch/loggia/yard area):

| Fields filled | Flats | Within 5% (run 1331) | Within 5% (run 0711) | Within 10% |
|---|---|---|---|---|
| 0–1 | 35 | 23% | 26% | 69–71% |
| 2–4 | 50 | 42% | 44% | 68–70% |
| 5+ | 25 | 60% | 60% | 68% |

It holds inside each confidence level (run 1331: high and balcony filled 80% within 5% vs 50%; medium 58% vs
20%; low 43% vs 12%), but not for ±10%: it marks fine precision, not big misses. Likely the details sellers who
fill the form also give a true area and condition. Not built: needs the subject's page fields passed to
estimate_price (they are the subject's own facts, not its price), and for typed-in quotes the count of owner's
answers would stand in. Next: add it as a confidence problem ("listing details sparse") and replay.

## Done: the agent researches each flat itself, 11 Dec 2026

The user (11 Dec 2026): in the automated test the agent must gather what it needs for every listing itself, and
ask the owner only specific questions. `src/apartment_estimator/research.py` gives it three tools, used by
`scripts/blind_test.py` for every flat before it calls estimate_price:
- other_listings_of_this_flat: the crawl's listings with the same district, floor and m² (±1.5): those on the
  listed street summed up (addresses, floor counts, house numbers, complex names, build years) with up to 25
  distinct texts, most informative first; the closest ones on other streets.
- buildings_on_street: the street's buildings by number of floors (house numbers, complex names, build years).
- korter_lookup: the user's korter export by complex name or street + house number.
The agent then passes building_street, total_floors, complex_name, house_number, build_year, legal_status,
balcony and the same flat's other listing IDs, and replies FOUND (facts with sources) and QUESTIONS (up to 3,
each naming the conflict, e.g. "listing 26763537 says Gobronidze 59, 26776401 says 39: which is on the deed?").

Blind integrity: reposts state the bank's figure ("Bank valuation: 185,000", "appraised by the bank at 130,000")
or bare prices ("💲 285 000"). research.clean drops every sentence with a number and a money or valuation word
and blanks any other number of 10,000+; checked on all 119 Tbilisi flats (both tools): no price or bank figure
gets through (tests/test_research.py).

Run `2026-12-11_1257` (LangSmith `blind-066e3c14`), 13.2 min with 8 at a time, against `0711` on the same 114:

| | median | ±3% | ±5% | ±10% | ±20% | lean |
|---|---|---|---|---|---|---|
| 0711 | 6.7% | 21% | 41% | 69% | 93% | +1.3% |
| research | 7.0% | 20% | 38% | 68% | 95% | +1.2% |

The research works as fact-finding: reposts found for 113 flats, 146 specific questions for 78 flats, build year
for 19, the street corrected for 50, the complex named for 39. It barely moves the price: 36 flats got changed
inputs, median move 0.0 (most corrections were already made by the description step, and balcony, house
number, year and status are not priced). Better: apt_029 +5.5 → +2.9 (Nutsubidze St), apt_011 +2.1 → +0.5,
apt_038 +23.8 → +20.0. Worse: apt_022 +4.2 → +11.5 (Kinor Vashlijvari complex factor now applied), apt_118
+15.0 → +18.8 (Zura Chachua lane, 8 floors). apt_057 −4.1 → −10.3: excluding its 13 reposts took the Axis
Chavchavadze complex factor away, so its earlier −4.1% leaned on its own reposts' asking prices: the new figure is
the honest one. apt_042 +20.5 → +18.8: the agent asks which street the entrance is on and confirms commercial.

Pricing from the building the research identifies, tested offline the same day (`scripts/research_building_test.py
<run>`): the building's listings (same street, house number and floors; the flat's own listings and look-alikes
out) as ratios to their neighbourhood cell, blended with the street as 5 listings, to the power 0.75 (the complex
rule), in place of the street factor. On run 1257: 31 flats with a house number, 16 better and 10 worse, median
7.0% → 6.7%, ±5% 38% → 37%. Floors ±1/±3, same building type, dropping outlier listings: no better. Street and
floors alone, without a house number: 1257 median 6.5%, but on runs 0711, 0637 and 1803 ±5% falls 41% → 35% and
38% → 32% (as on 10 Dec: towers of one height share a street). Not built: no variant raises ±5%.

What the research does tell: whether the quote can be trusted. On run 1257, flats with no house number found
were within 5% 26% of the time (42% with one); no reposts found 17%; three open questions 17% (lean +9.5%).
So "building not identified" (no house number from the owner or the research) is now a confidence problem
(estimate.py, `building_unidentified`): high-confidence quotes within 5% 51% → 54%, within 10% 78% → 83%,
coverage 32% → 21%. Prices do not change.

Confirmed by a second research run, `2026-12-11_1331` (LangSmith `blind-af3c39a0`, 15.6 min with 8 at a time:
just over the 15-minute limit; try 10 at a time): median 6.5%, ±3% 22%, ±5% 39%, ±10% 69%, ±20% 95%, lean +1.2%.
Its prices match run 1257 (median move 0.0 points, 5 flats moved 2+), so the research's choices are stable.
Confidence: high 24 flats (21%) within 5% 62%, within 10% 88%, median 4.5%; medium 44 flats 41% / 66%; low 46
flats 26% / 63%.

Reposts the agent passes as "this flat" (apt_022: 63, every same-street listing of that size and floor) stay out
of the comparables, the street level and the complex level. That is right: they carry the flat's own asking
price, which is never an input (apt_057's −4.1% before leaned on its reposts through the Axis complex level).

## Done: the valuation form, 11 Dec 2026

The user (11 Dec 2026): testing goes through a form where they type the flat's facts, or the tool asks them.
`uv run python -m apartment_estimator.web` serves http://localhost:8765 (`src/apartment_estimator/web.py`, stdlib
only, no AI model: it calls `tools.estimate_price` directly, the same tool the agent uses).

- Fields: neighbourhood, street (Georgian or English), house number, complex, m², floor and floors, rooms and
  bedrooms, old or new building, condition (the photo scale: ruined … premium, in progress, frames), lift,
  attic, half-basement, first-floor kind (floor 1 only), year built, residential or commercial, balcony.
- "Fill from listing" fills it from a myhome link (no photo check: the site's condition label is shown with a
  warning to check it); the listing's ID is excluded from the comparables; its asking price is shown only.
- The street is matched by name, then by surname (so "Paata Datuashvili St" finds street 10123), then in the
  district's other neighbourhoods (priced where myhome files it). An unknown street comes back as a question
  with up to five close names, compared in Latin letters ("Abashidz" offers "abashidze i").
- The answer: bank-appraisal level ±1.5%, likely sale, liquidation, confidence and how it was priced, the 10
  closest comparables, and "To firm up the quote, tell me": every confidence problem plus the missing facts,
  each marked changes the price / raises the confidence / saved, not in the price yet, with a button to the field.
- "Testing only": the bank's figure, never priced from, shows the miss. Every quote goes to
  `data/form_quotes.jsonl` (facts, quote, confidence, miss), so form tests can be scored like the blind test.
- Checked live: apt_042 (Datuashvili 5, 76 m², 2/7, modern, commercial, no balcony) $141,000, medium, +20.5%
  against the bank's $117,000, as in the blind run; Vake, Abashidze, 70 m², 4/9, old, standard: $189,000, low.
- Not yet: photo upload for the condition (the form asks for the level instead), and pricing the owner's facts.

## Done: street price levels (suggestions 2 and 3), 10 Dec 2026

Streets of one neighbourhood ask very different prices: in Vake, Ilia Abashidze asks +26% over Vake's average,
Chavchavadze +12% (its side section +19%), Paliashvili +16%, Barnovi −1%. In place since 10 Dec 2026:

- `scripts/crawl_market.py`: every Tbilisi listing for sale, by neighbourhood x condition (84,489 listings on
  10 Dec, `data/market_full.json.gz`); saves each finished search in `data/crawl_parts/` and continues there
  when re-run (`--fresh` starts over). Takes about 80 minutes; re-crawl every few weeks.
- `scripts/street_levels.py`: builds `data/street_levels.json` (29,707 listings with a yardstick on 1,389
  streets); `--fit --run <run>` re-prices a blind run made without street levels.
- `src/apartment_estimator/streets.py`: the street's level, shrunk toward its neighbourhood (5 pseudo-
  listings) and applied at half weight; the subject's own listings and look-alikes never count.
- The blind facts carry the listing's street ID; the upload form should let the user pick the street from
  myhome's list (address text alone matched only 58 of 114).

Blind test `2026-12-10_1803` (LangSmith experiment `blind-e3489da3`), the same 114 flats against `2026-12-10_1424`:
median 7.3% → 7.1%, ±5% 37% → 39%, ±10% 61% → 61%, ±20% 90% → 91%, lean +1.8% → +2.0%. The street moved
estimates by 1.0% typically and the live market by 0.6%. Into ±10%: apt_007, apt_016, apt_041, apt_057, apt_091.
Out: apt_002 and apt_008 (Italian yards on good streets), apt_025 (street ×0.96), apt_039 and apt_113 (just
over 10% from listings that changed since the earlier run). Big fixes: apt_063 Lisi Veranda −27% → −11%,
apt_056 +36% → +20%, apt_093 Dirsi +43% → +27%. Offline on the earlier run's listings: ±10% 64%.

Why not more: half the test flats are on streets within 1–2% of their neighbourhood; long roads average
very different stretches (apt_038 on Chavchavadze +16% → +24%); and most big misses come from the building or
flat (complex, attic, half-basement, penthouse, Italian yard, wrong listing facts), which the street cannot see.

Double counting, tested 10 Dec 2026 (`scripts/street_per_comparable.py`): about 11% of a flat's comparables
are on its own street, so their prices already carry the street, and one factor on the whole median counts the
street twice for them. Bringing each comparable from its own street to the flat's street instead (same street:
no correction) ties with the one factor on both runs (1803: ±10% 63% vs 62%, median 7.2% vs 7.1%; 1424: ±10%
62% vs 64%, ±20% 93% vs 91%), so the simpler one factor stays. The rule matters once comparables come from the
flat's own building or complex (step 1 below): then all of them carry the street, and the street factor must be
skipped for them (or applied per comparable).

Open: long roads by house number (only about a quarter of listings give one; 43 of the 120 test flats).

Nearby streets from OpenStreetMap (11 Dec 2026, the user asked): `scripts/osm_match_streets.py` places our streets
by name only (no listing pins) on OSM geometry (`data/osm_streets.json`, ODbL: credit OpenStreetMap if shown in the
product): 926 of 1,122 streets, 87% of listings. `scripts/osm_nearby_test.py`: the streets within 0.3–0.8 km do
NOT predict a street's level (correlation +0.10, slope +0.03; streets 15% dearer or 14% cheaper than their
neighbourhood sit in areas at +0%). Prices change street by street (Abashidze +26% next to Kipshidze −5%), so no
"nearby streets" fallback. Possible later uses of the placed streets: distance to metro, parks, the lake, busy roads;
long roads in sections.

## Done: the four biggest misses, 11 Dec 2026

From run 2026-12-11_0353: apt_106 +61%, apt_077 +42%, apt_120 +37%, apt_083 −34%. Three fixes built, all
facts the description states that the site's fields get wrong:

1. **The street the description names** (apt_106: listed on Marshal Gelovani in Saburtalo; the text says Vaso
   Godziashvili Street, "the start of the Vashlijvari ascent", which myhome files under Vashlijvari).
   `scripts/description_facts.py` reads the street (and attic, see 4) from each description with Gemini Flash
   Lite, only a street the flat is ON, not one it is near; cached in `data/description_facts.json`.
   `streets.stated_street()` matches it by surname (Georgian transliterated), in the flat's neighbourhood first,
   then the other neighbourhoods of its district (`districts` now in `data/street_levels.json`), and needs 5+
   listings on it. estimate_price takes `description_street` and prices the flat there. Of the 120 test flats,
   47 name a street; 9 differ from the listing, 5 of them only in spelling, 2 not found, 2 moved (apt_106,
   apt_078).
2. **New building from a known complex** (apt_083: listed as an old building; the text names the Archi Alley
   complex, "newly built"). The complex directory holds only complexes from new-building listings, so a flat
   whose complex is found there is priced as new. Only apt_083 in the test set.
3. **Attic flat** (apt_120, apt_103): see 4 below.

Offline on three runs (crawl re-priced before and after each change, the live estimate scaled): 5 flats change,
the rest not at all. 0353: ±10% 63 → 64%, ±20% 90 → 91%, lean +2.1 → +1.7%, median 6.9% unchanged; 1803 and 1424
the same picture. Into ±10%: apt_103; none out. Live check of the 5 flats through the agent (11 Dec, not a full
run): apt_106 +61.0 → +16.3%, apt_083 −34.0 → −18.8%, apt_103 +16.7 → +7.0%, apt_120 +36.7 → +25.6%, apt_078
−5.9 → −7.1%. Tests: 46 pass.

Live blind run 2026-12-11_0444 (LangSmith experiment blind-3c4b71ea, 6 minutes), the same 115 flats as 0353:
median 6.9% → 6.9%, ±5% 40% → 40%, ±10% 63% → 64%, **±20% 90% → 92%**, lean +2.1% → +1.7%. The fixes fired on
exactly the 5 flats above, with the same results as the live check. Into ±10%: apt_103; into ±20%: apt_106 and
apt_083; none out. Other flats moved by under 3 points (live market). Against the targets: median ≤7% met, ±20%
≥90% met, lean within ±2% met; ±10% at 64% against 70%: 6 more flats needed.

Still open:
- apt_106 +16%: priced in Vashlijvari now ($1,493/m² vs Saburtalo $2,039); its photo level is standard.
- apt_083 −19%: the bank ($92,400) is above the asking prices of the same 74.7 m² ground-floor flats in Archi
  Alley ($83,000–88,000), so market data cannot reach it.
- **apt_077 +42%, no cause found.** Bagebi, Tskneti highway, 115 m², 6/8, "new building", renovated. Newly built
  8-floor buildings on that road ask $2,300–2,900/m² renovated (Tskneti Hwy 65: $2,650–2,900); its own seller asks
  $1,696, the bank $1,548. Most likely an older building than its "new" label: gas pipes and a meter on the
  facade, basement and attic storerooms, a renovation in the style of about 2013 (the photo model said modern).
  Measured: new-building listings that give a build year before 2013 ask −16% (22 listings); listings that mention a
  basement or attic −4% (191); no complex named −4% vs named. Next: the building's age or era from exterior
  photos and the text.
- apt_104 −30% (280 m² penthouse), apt_093 +30% (Dirsi), new flats of 90–120 m² in Saburtalo (lean +19%).

korter.ge (the user asked, 11 Dec): lists 540 Tbilisi complexes with address and house number per building,
floors, completion quarter, delivered finishing, developer price per m² by layout with history back to 2022,
construction technology, cadastral number, and resale listings per complex. Its terms forbid scraping and
automated access, and Cloudflare blocks plain requests: not collected. If korter agrees to share data,
the most useful parts: complex names and spellings, per-building address, floors, completion and finishing, prices
with dates, and the resale listings tagged with their complex (with myhome / ss.ge IDs for dedup). One export,
then monthly updates.

## Over-10% work, 11 Dec 2026 (from run 0444: 41 flats over 10%)

Split by whether our price or the bank is the odd one out (our asking level = estimate ÷ 0.94, ÷ 0.92 on a first
floor, against the flat's own ask): 15 "bank unusual" (our level within 10% of the ask, the bank not), 25 "our
level off", 1 other. The 15 are written up for the user's hand review in the Claude Doc "15 flats where the bank
valuation was unusual" (and `reports/bank_unusual_15.md`).

Across all 115 flats the bank sits closer to the seller's ask than we do: bank vs ask median gap 5.1%, 77% within
10%; ours vs ask 5.7%, 66%; ours vs bank 6.9%, 63%. So quoting every seller's exact ask would score about 77%
within ±10% of the bank: roughly the ceiling for a market-based method against this answer key.

The user's hand review of flats 1–4 (apt_083, 021, 076, 013):
- Comparables' descriptions are not read: wrong condition labels (26971450 "old renovation", text says newly
  built and furnished), off-plan flats taken as finished white frames (26869307, completion 2027), complex names.
- Renovated new-building flats are priced mostly from unfinished ones: their pools are 45% white frame, 10% black,
  13% old renovation, 31% renovated, bridged by a fixed $/m².
- Same-complex flats are used only for premium complexes (≥ +15%); Archi Alley (+6%, 28 listings) was ignored.
- apt_021: the blind copy dropped the line naming Ortachala Turfa because it also held the bank pitch.
- Measured: off-plan white frames ask the same as finished-building ones (ratio 1.01, 13 neighbourhoods);
  green frame ≈ white frame (+$19/m², 32 neighbourhoods); "urgent" sellers: bank 3% above the ask vs 2% below.

Tested and rejected (all offline on 0444/0353/1803): same-condition comparables only (±10% 63 → 64% at best,
mixed), dropping premium-complex comparables, resolving unmatched streets by name across the district, a lean
by photo level, a penthouse factor (market −8% vs other top floors), a high-first-floor factor (market +0 to +2%).
Listing age: flats posted before Sep 2026 miss by 9% vs 6.6% (both directions; current valuations in the product).

Built: **half-basement** ×0.82 against other first floors (market −19% old, 61 listings; −23% new, 9), read
from the description with a strict prompt (apt_066, apt_113): 0444 ±10% 64 → 66% offline.

Building class from photos (`scripts/photo_era.py`, `scripts/measure_building_class.py`, 590 market listings):
economy −7% (73, 95% −11 to −4), business +3% (92, +1 to +10), premium +45% (13), comfort 0%; era 2000–2012
−9% (50, −13 to −4). The test flats lean the same way (economy +7%, 2000–2012 +8%): not built yet.

### First floors by kind (the user, 11 Dec 2026)

"A first floor in a Soviet block is a minus, onto a dark Italian yard a big minus, with its own garden, terrace
or yard neutral or even a plus: use the photos and the description." `scripts/measure_first_floor.py` reads
every first floor's text in the crawl (2,331 after reposts, Gemini Flash Lite, cached in
`data/first_floor_facts.json`) and compares each kind with the middle floors of the same neighbourhood, building
type, condition and size band:

| First floor | Old buildings | New buildings |
|---|---|---|
| Ordinary | −6% (571) | −8% (534) |
| Italian yard | **−13%** (97; 95% −14 to −10) | +2% (9, too few) |
| Half-basement | −25% (82) | −29% (20) |
| Own yard, garden or terrace | −4% (62; −11 to +1) | −15% (109; −22 to −7) |
| Raised ("high first floor") | −6% (86) | −6% (77) |
| Own street entrance / commercial use | −7% (106) | −8% (67) |

Own outdoor space is no plus per listed m²: in new buildings the area often includes the yard ("72 m² = 48 m²
flat + 24 m² yard") and some are houses or cottages (17 listings, −25%). What a yard m² is worth against an
indoor m² came out too noisy to use (68 listings with both areas: 0.14–0.46, 95% ranges reaching 0).

Built (`estimate.FIRST_FLOOR_KINDS`, `Subject.first_floor`, estimate_price's `first_floor`): the subject's first-floor
kind from its description (the same Flash Lite reading, cached by listing ID) and its photos
(`photos.assess_first_floor`: own garden, Italian yard, daylight, what the windows face; test flats cached in
`data/photo_first_floor_subjects.json`), combined by `estimate.first_floor_kind()`: Italian yard first, then dark,
own garden, bright. A half-basement keeps its own factor. Comparables: a first floor whose text calls it an
Italian yard or a half-basement is lifted by that factor instead of the ordinary one (`tools.label_first_floors`
from `data/first_floor_facts.json`). Italian yard ×0.87: offline on 0444/0353/1803, apt_008 +17 → +10%, apt_066
+19 → +12% (in runs before its half-basement was read), apt_002 −9 → −8% (comparables); nothing else moves.

Daylight from photos (`measure_first_floor.py --photos`: 300 old + 200 new first floors, 10 thumbnails each, Gemini
Flash, cached in `data/photo_first_floor_market.json`; 492 judged), against middle floors:

| Photos show | Old buildings | New buildings |
|---|---|---|
| Dark | −9% (172; 95% −13 to −4) | **−23%** (54; −29 to −15) |
| Normal daylight | −2% (93) | −8% (72) |
| Bright | 0% (17) | −2% (47) |
| Italian yard | −13% (56) | 2 listings |
| Own garden or terrace | +6% (5) | +1% (21; −19 to +7) |
| Windows onto own garden or greenery | 0% (46) | −1% (31) |
| Windows onto the inner yard | −12% (83) | −8% (48) |
| Windows onto the street | −19% (21) | −11% (24) |

So `FIRST_FLOOR_KINDS` (factor against a middle floor, old / new): Italian yard 0.87 / 0.87, dark 0.91 / 0.77,
normal 0.98 / 0.92, bright 0.98 / 0.98, own garden 0.98 / 0.98; no kind (no photos) stays MARKET_FIRST_FLOOR 0.93.
The bank's extra first-floor cut (BANK_FIRST_FLOOR 0.92) is unchanged: too few bank-valued first floors to split it.

Offline on 0444 / 0353 / 1803 (all kinds, subject and comparables): ±10% 64 → 66%, 63 → 65%, 61 → 63%; ±20% and
median unchanged; lean +1.4 → +0.9%. 14 flats move: apt_113 +11 → −7%, apt_050 −12 → −6%, apt_094 −7 → −2%, apt_075
−25 → −21%, apt_102 −22 → −17%, apt_008 +17 → +10%, apt_066 +19 → +12%; worse: apt_095 +11 → +17% (old, normal
daylight, bank 22% under the ask), apt_005 +9 → +15% (the text says own garden; the photos show a shared lawn).
Italian yard + dark alone give the same ±10% with fewer moves; all kinds kept because every factor is measured on
the market, not on the test flats.

Full blind run 2026-12-11_0605 (LangSmith experiment blind-de12b874), first-floor kinds on, against 0444: median
6.9 → 6.7%, ±5% 40 → 41%, ±10% 64 → 67%, ±20% 92 → 92%, lean +1.7 → +1.6%. Into ±10%: apt_008 +17 → +9, apt_050
−12 → −5, apt_066 +19 → −2, apt_113 +11 → −9. Out: apt_005 +9 → +15 (text "own yard", photos a shared communal
lawn). Then own garden was changed to need the photos (`first_floor_kind`: a text claim alone measured −15% in new
buildings): apt_005 back to about +8%, so 0605 with it ≈ ±10% 68%, lean +0.6% (offline, not a new full run).
apt_074 +17 → +30% is not the first floors: run 0444 read its building as old, 0605 as new (the listing says new).

Full blind run 2026-12-11_0637 (LangSmith blind-096b6be5; apt_119 removed, black frames from black frames, own
garden from photos only): median 6.7%, ±5% 41%, ±10% 69%, ±15% 81%, ±20% 92%, lean +1.4% (114 flats). Into ±10%:
apt_004 −13.5 → −5.9, apt_005 +14.8 → +7.8; none out. (Low-quality kind built after this run.)

### Locked holdout (the user, 11 Dec 2026: "kept as test and we won't adjust to them")

`bank_figures.HOLDOUT` (listing IDs) → `holdout: true` in bank_valuations.json only (the blind file does not say).
`blind_test.py --all` skips them; `blind_test.py --all --holdout` runs only them, into `<date>_holdout.jsonl`, kept
apart from the runs tuning scripts read. Never change the estimator because of a holdout score.
`find_bank_valuations.py` on 11 Dec found 50 new listings with a valuation word since 10 Dec 13:46, 14 with a figure:
13 were reposts of 7 flats already in the set (added to their duplicate_listings: apt_011 ×7, apt_021, apt_048,
apt_059, apt_083, apt_086, apt_097), 1 new flat: apt_121 (26955370, Didube 53 m², 7/11 old), the first holdout flat. About one new bank-quoting flat a day on myhome: 30 holdout flats take weeks.
apt_059's repost 26981205 states "Bank of Georgia valuation: $549,000" (ask $515,000); the answer key has $525,000
(offered at the bank valuation). Not changed: for the user to decide.

### Confidence on every quote (the user, 11 Dec 2026: goal ±3–5% in 95%+ of cases; "if confidence is low we should
### see why, maybe I can give more data")

`estimate.quote_confidence()`: high with no problem, medium with one, low with two or more. Each problem carries
`why` and `would_help` (what the owner could add), printed by estimate_price and recorded by the blind test
(`confidence_problems`); the report now shows hit rate and coverage per level. Problems, all known before any bank
figure (and without the asking price): fewer than 15 comparables; comparables disagree (spread of the middle half /
sqrt(n) ≥ 2.5%); none on the subject's street; street not in the street table (<20 listings); renovation not clear
in the photos (`photo_confidence` medium/low/none, new estimate_price argument); white or black frame. Measured on
run 0637 before building: no problem 32% of flats, 62% within 5%, 84% within 10%; one 33%, 45% / 68%; two or more
34%, 18% / 56%. So "high" is not yet 95% within 5%: the misses inside it are the next work (several are flats whose
bank figure is far from the seller's ask, e.g. apt_013 "urgent", apt_042, apt_115). Rules set on the 114 test flats;
confirm on the holdout as it grows.

Full run 2026-12-11_0711 (LangSmith blind-db1c7670, confidence attached afterwards as a feedback column; from
the next run it is also in the Outputs line, plus metrics high_confidence_share and high_confidence_within_5pct):
median 6.7%, ±3% 21%, ±5% 41%, ±10% 69%, ±20% 93%, lean +1.3%. High 37 flats (32%): 62% within 5%, 84% within
10%; medium 43 (38%): 40% / 65%; low 34 (30%): 21% / 59%. Within 5% by problem: renovation unclear 0% (8), few
comparables 17% (6), no same street 24% (25), street unknown 26% (31), comparables disagree 29% (42), frame 36% (22).
The 14 high-confidence misses over 5%: apt_042 +20.5, apt_107 +17.1, apt_115 +16.1, apt_070 +16.0, apt_013 −14.0,
apt_039 +10.1, apt_017 +8.8, apt_071 +7.6, apt_089 +7.4, apt_090 +7.1, apt_108 −6.9, apt_117 −6.9, apt_114 −6.7,
apt_046 −6.6. In 7 of them the bank is within 4% of the seller's ask, so the miss is ours: the comparables say the
flat is worth more (or less) than its own seller thinks; something about the flat is not seen. Next: review them.

apt_042 (+20.5%, ours $141k, bank $117k, ask $123k), why: our level $1,971/m² comes from 94 comparables, 58 of
them white or black frames in brand-new 19–21-floor towers on the same street (ask ~$1,600–1,730/m², +$400 for the
missing renovation → ~$2,000) and 30 renovated flats at ~$2,000/m². The flat itself is cheaper than those in ways
its own listing does not say: another agent's repost (26799323) says it has commercial status (registered as
non-residential), no balcony, and the floor covering needs redoing; it is on floor 2 of a non-standard 16-floor
block. The market agrees with the bank: the same flat was posted 78 times between 10 Nov and 9 Dec 2026 at
$115k–$135k without selling, the later asks at $115–118k. To try: measure the price of "commercial status" flats
(text: "commercial status", "კომერციული სტატუს") and ask owners for it; read reposts' texts for facts the
subject's own listing leaves out.

Same condition only, for every condition (the user, 11 Dec 2026: "renovated with renovated, white frame with white
frame"), replayed offline on run 0711 (scratchpad samecond3.py): now (black frames only) median 6.7%, ±5% 41%, ±10%
69%; every condition when 8+ of that kind 7.4% / 42% / 66%; 15+ 7.4% / 41% / 66%; with "standard" counted as
renovated 7.0% / 42% / 67%; renovated only 6.7% / 39% / 69%; frames only 6.8% / 42% / 68%. By subject: renovated 6.2
→ 6.5%, old 6.8 → 7.8%, white frames 8.3 → 11.5%. Not kept. apt_042 does not move: its renovated neighbours alone
give $1,937/m² against $1,939 from all (offline pool, 391 comparables), so the frame uplift is not its problem; the
flat's building and status are.

korter.ge complexes (the user's spreadsheet, read 11 Dec 2026, saved as data/korter_complexes.json: 957 complexes,
name, Georgian street address with house number, developer, class premium/basic, price, completion year). Matched to
listings by street + house number or by the complex name read from the text (scratchpad korter_match.py): only 9% of
new-building listings match (77% of listings give no house number); 8 of the 114 test flats. Price against the same
neighbourhood, condition and size (24,024 new-building flats, one per flat): premium +3.4%, basic +1.4%, not in
korter 0%; by completion: basic finished 2011–2019 −13% (−16 to −8), basic 2020–2025 +7%, premium under construction
+4%. Replay of run 0711 (korter_test.py): comparables of the same korter class 6.7 → 6.4% median, ±5% 41 → 40%, ±10%
69 → 70%; outsiders without korter comparables 6.4% / 41% / 69%; same era 0 flats moved. Within noise: not kept.
apt_042's building (Kapaneli 5) is not in korter; the new towers on its street are (Archi Nutsubidze 2 at No. 15, New
Group at No. 19, Kokhta at lane 9, all premium), but most of its comparables give no house number, so they cannot be
told apart. The age signal is real (−13%, as the photo eras found −14% for 2000–2012); the problem is knowing it for
the subject and the comparables.

Building age, measured (the user, 11 Dec 2026: "we need to figure out new building age"). myhome's build_year field
is coarse (">2000") and mostly empty. Listing texts give a year ("built in 2013", "completed 5 years ago", "under
construction") for 796 of 60,796 new-building listings (scratchpad age_text.py); grouping listings into buildings by
street + total floors and adding korter completion years dates buildings holding 43% of renovated flats
(age_build.py). Renovated flats vs the same neighbourhood, condition and size: built 2022+ or building +2.3%,
2013–2021 −6.1% (−7.3 to −4.4), before 2013 −6.4%; frames still on sale in the building tell nothing (0%). Replay of
run 0711 (age_test.py): comparables adjusted to the subject's age 6.7 → 6.8% median, ±5% 41 → 39%; also for unknown
ages 6.8% / 37%; same age only 6.7% / 40%. Not kept. Why: the test flats in 2013–2021 buildings are already priced
4.8% too low (built 2022+ −2.2%), so their comparables nearby already carry the age and the banks do not take more
off. apt_042's building (Kapaneli, 16 floors) is dated 2022 by another listing ("built 4 years ago"), so age was not
its problem either. Flats in buildings with fewer than 3 other listings lean +5.4% (11 flats), with no data +12.7% (4).

Reposts of the 14 high-confidence misses read (the user, 11 Dec 2026; scratchpad reposts.py → reposts_14.json: every
crawl listing with the same street, floor, floors and area ±1.5 m²). Facts the main listing leaves out, 6 of 14:
apt_042 commercial status, no balcony, floor covering to redo (77 listings, $115k–135k, 10 Nov–9 Dec); apt_070 really
51 m² (not 53) at Pirtskhalava St 39, TBC $75k and BoG $73k; apt_013 really 56 m², "urgent", Retro Dadiani (complex
factor 1.10 already applied); apt_046 in the Blox Nutsubidze building (not in korter or our complex table), very large
veranda, "urgent, discounted"; apt_114 really floor 3 of 5 with a 32 m² veranda inside the 104 m²; apt_090 77.6 m²,
Nozadze 29g, "1st microdistrict of Mukhiani". Nothing new for apt_107, 115, 039, 017, 071, 089, 108, 117. Re-priced
offline: apt_070 +16.0 → +12.5%, apt_090 +7.1 → +6.3%, apt_013 −14.0 → −19.8% (worse), apt_046 unchanged.
"Commercial status" appears in 1 crawl listing of 84k: too rare to measure. Pattern across all 114 (run 0711): of 36
flats we price >5% above the bank, 33 have our quote above the seller's own ask; of 31 flats >5% below the bank, 19
have the bank above the ask (sellers asking under the bank, often "urgent"). Mukhiani leans +11.8% (2 flats), Gldani
+7.1% (3).

korter-mcp (github.com/lambda-house/korter-mcp, suggested by the user 11 Dec 2026; read, not installed): an MCP server
that fetches korter.ge project pages itself (1 request/s, stops on 403/429) and keeps their price history. Per
project: name, address, developer, coordinates and footprint, construction and sales status, unit types with prices
and areas, house attributes, price history. Only korter's developer projects, the same set as the user's spreadsheet;
nothing on older or non-developer buildings such as apt_042's, and it does not solve linking myhome listings to
buildings (77% give no house number). Not installed: third-party code from an unvetted source (0 stars, new
account), and it scrapes korter.ge, whose terms forbid scraping. The user disagrees with the scraping point (they may install it themselves; its
tools can then be used here). Pages read by hand in the browser instead.

apt_042's building (Kapaneli 5, 16 floors) is not on korter: Kokhta Nucubidze (Kapaneli lane 9) has 7 floors (2024),
Kapaneli 12 (Qualit Construction) 14 floors (2023), "4th microdistrict" by Ex City (Avto Varazi 64) 10 floors, Archi
Nutsubidze 2 (Kapaneli 15) 21 floors under construction. Likely match, not confirmed (no street number given):
Horvats Nucubidze by Horvats Development (geoln.com/georgia/tbilisi/3501): 16-storey, 4th microdistrict of
Nutsubidze plateau (one repost puts apt_042 there), finished March 2020, 140 flats, 3.0 m ceilings, sold without
finishing from $1,260/m². So a 2020 building by a small developer, not one of the new premium towers around it. Superseded the same day: the user found it on korter's resale map,
Paata Datuashvili St 5 (osm_house_id 85434555, between Kapaneli and Datuashvili; the listing's Kapaneli address is
wrong). korter shows the flat as floor 2 of 7 (myhome: 2/16; other cards at the same address say 15/20 and 14/18, so
agents' floor counts are unreliable) and gives no build year. Re-priced offline (a042_street.py) on Datuashvili
(street_id 10123): +20.5% → +21.9% (7 or 16 floors alike): renovated flats on Datuashvili ask $2,000/m² (147 flats),
street factor 1.013. The right street does not explain the gap; the flat itself does (commercial status, no
balcony, floor 2). Note: listing addresses are sometimes a neighbouring street.

Owner-typed build year (the user's question, 11 Dec 2026), simulated (scratchpad year_oracle.py): a year could be
found for 13 of the 88 test flats in new buildings (own text or reposts 4, korter 4, same street and floors 5). Lean
by year: before 2013 −11.9% (2 flats: apt_108 2010 −6.9%, apt_102 2012 −16.9%), 2013–2019 +5.8% (2), 2020–2024 +4.2%
(3), 2025+ or building −7.3% (6); unknown +1.5% (75). Too few to fit anything, and the older buildings are already
priced under the bank, so an age discount would push them further off. A year on the subject alone would not fix the
quote; the comparables' years are the missing half. Worth collecting as an input anyway (each quote dates a building).

Built 11 Dec 2026 (the user: "some info we lack can be asked from the user"): estimate_price takes build_year,
legal_status (residential/commercial) and balcony; Subject carries them; the result echoes them as owner_facts. Not in
the price yet. Commercial status adds a confidence problem ("banks may value it differently, not priced"; would
help: the bank's valuation or the registry extract). Each quote with owner facts appends the building's facts (street,
floors, year, status, balcony; nothing about the person) to data/owner_facts.jsonl, to date buildings as quotes come
in. Agent: without a link it asks for the exact address with house number, year built, legal status and balcony with
the rest; with a link it quotes first, then asks for those the listing does not state (blind runs are unaffected:
the blind facts carry none of them). Live check (Datuashvili 5, 76 m², 2/7, built 2020, commercial, no balcony):
$141,000, confidence medium for the commercial status; test entry removed from owner_facts.jsonl.

### Size window (the user, 11 Dec 2026, on apt_004, 157 m²: "±30% is too big; far fewer buyers for 157 m² than
### for 120 m²")

The size curve already prices that in: each comparable's $/m² is moved to the subject's size (−15% per doubling of
m² in old buildings, −8.9% in new; 157 against 120 m² in a new building: −3.5%). The test flats by size (0444): 120+
m² lean −1.9% (11 flats, median miss 11.4%), <50 m² +2.3% (7, 11.1%), 50–120 m² 4–8%. Tested offline on three runs:
- Narrower windows: ±15% gives ±10% +2 to +4 points but ±20% −2 to −4 (fewer comparables, noisier); ±20% and ±25%
  no better. 120+ m² flats improve on two runs (11.4 → 8.6%), not on the third.
- Weighting comparables by nearness in size (inside ±30%): the same trade (±10% +1 to +2, ±20% −2 to −5).
Not built. apt_004 moves under a point either way: its miss is the renovation mix (a black frame priced mostly from
renovated flats −$600/m²), not the size.

### Low-rise vs high-rise new buildings (the user, 11 Dec 2026, on apt_060: Bloom Bagebi, floor 3 of 5)

Measured on ~21,000 new-building listings against the same neighbourhood, condition and size band (own first/top
floor factored out; scratch height.py): 2–4 floors −2.7% (699), 5–16 floors −0.4 to −0.9%, 17–22 floors +1.9%,
23+ floors +5.7% (2,347; renovated +10%). Inside 23+ towers: own floor 1–4 +2%, 5–9 +6%, 23+ +11%. So low-rise is not
dearer city-wide; it depends on the area. Low-rise vs 7–16 floors: Krtsanisi +22%, Ortachala +17%, Chugureti +11%,
Lisi Lake +9%, Bagebi +8.5%, Mukhiani +9%; Vake −12%, Varketili −14%, Vazisubani −12%, Digomi −10%, Saburtalo −6%.
Tested offline on 0444 and 0605, each comparable moved to the subject's building height: (A) city table by building
height × own floor, (B) per neighbourhood low/mid/tall shrunk toward 1 (k=50), (A+B). None helps: ±10% −1 to +1
point, ±20% −0 to −2, median +0.1 to +0.3; 18–21 flats move ≥3 points both ways. apt_060 −11.5 → −8.7% with B. Not
built: the low-rise premium looks like the complex's class (boutique and villa complexes), not the floor count; see
the building-class work.

### Hand review of flats 10–13 (the user, 11 Dec 2026)

- **apt_113 and apt_095 (old first floors, "small windows, low quality: the cut should be bigger").** apt_113 already
  moved from +11% to −9% in 0605 (read as a half-basement). apt_095 (+17%): the photos show windows onto trees,
  and on the market old first floors facing greenery ask the same as middle floors. What the windows face matters
  most in old buildings (photos, 245 old first floors, middle floors = 0): inner yard −13% (71), street −25% (19),
  greenery 0% (37), not shown +1% (111); "dark" with windows not shown +1% (60). Not built yet: a windows rule for
  old buildings (inner yard ×0.87, street ×0.85, else ordinary) to be tested. The bank was 22% under apt_095's ask
  and 18% under apt_113's. Over all 16 first floors in 0605: old median −1.4%, new −4.8%, so no general bigger cut
  for old ones. The photo questions for the user's idea (window size, bars, ceiling, finish, entrance; scratch
  quality.py → data/photo_first_floor_quality.json, 508 judged) against middle floors: old first floors with small
  windows −13% (37), low finish −11% (101), worn entrance −11% (49); by count of low-quality signs 0 → +0%, 1 → −0%,
  2 → −11% (59), 3+ → −12% (34). New first floors: small windows −25% (24, 95% −36 to −19), bars −16% (35), 2 signs
  −24% (13). Built as the kind "low_quality" (old: 2+ signs ×0.89; new: small windows ×0.76), the questions joined to
  `photos.FirstFloorView` (one photo call), test flats' answers merged into data/photo_first_floor_subjects.json.
  On the test flats only apt_109 changes (+0.9 → −0.9%); apt_095's photos show normal windows and finish (0 signs).
- **apt_119 removed** (listing taken down): `bank_figures.REMOVED` by listing ID; build_bank_dataset.py marks it in
  `notes` so the blind test skips it and blind keys do not shift. Both data files patched directly too.
- **apt_092 ("search the same condition"):** tested offline on 0444/0605 with only the subject's condition (8, 12,
  20 or 30 needed): within 10% −2 to −5 points, ±20% −2 to −4, about 37 flats better and 38 worse each time; by
  subject: renovated 5.7 → 6.8% median, old 7.0 → 8.2%, white 8.3 → 11.5%, black (2 flats) 12.3 → 9.9%. apt_092
  +15 → +16%. On the market (each listing priced from its neighbours, scratch samecond_market.py, ~120 per class):
  black frames in new buildings 10.7 → 6.8%, white 9.4 → 9.0%, renovated 11.0 → 10.7%, old no change. Built for
  black frames only: `estimate.SAME_CONDITION_ONLY = {"black": 8}`. Offline on 0444/0605: apt_004 −13.5 → −5.4%, apt_025
  −12.0 → −15.2%, nothing else moves; totals unchanged (kept on the market evidence, 120 listings).
- **The bank step (user: "what if −10% or −8%?"),** on 0605 (114 flats): −4% median 6.3 / ±10% 66%, −5% 6.1 / 65%,
  −6% 6.7 / 67% (lean +0.6%), −7% 6.8 / 68% (lean −0.5%), −8% 7.1 / 67% (lean −1.5%), −10% 8.4 / 60% (lean −3.7%).
  Kept at −6%.

### The −6% step (APPRAISAL_FACTOR 0.94), asked by the user

Not a bank rule: our level is built from the asking prices of flats on the market now, which run above what flats
are valued at (bargaining; overpriced flats stay listed longer). Without it on 0444: median 6.9 → 9.3%, ±10% 64 →
56%, ±20% 92 → 80%, lean +1.4 → +7.9%. Without the extra first-floor 0.92 too: ±10% 53%. The best single factor in
hindsight is 0.95 (median 6.4%): not changed on in-sample evidence.

Next, in the order agreed with the user (numbers are their suggestions):

## 4. Attic (mansard) flats: BUILT 11 Dec 2026 at −8% (not −25%)

The 10 Dec figure (−25% in new buildings, 32 listings) mixed two kinds. Re-measured 11 Dec on the full crawl:
every top-floor listing that mentions an attic, its text classified by Gemini Flash Lite, against other top
floors of the same neighbourhood, building type, condition and size band (floor factor applied):

| | New buildings | Old buildings |
|---|---|---|
| The flat itself is the attic (mansard, sloped ceilings) | −7% (15 listings, 95%: −24% to +4%) | **−9%** (66, −13% to −3%) |
| Extra attic space comes with the flat (often counted in its m²) | −21% (7) | −2% (257) |
| The attic only mentioned (storage, roof) | +7% (9) | −17% (27, wide) |

Built: `ATTIC_FACTOR = 0.92` (estimate.py) on the subject when the flat itself is an attic; estimate_price takes
`attic`; the agent sets it only for an attic flat; the blind test reads it from the description
(`scripts/description_facts.py`). In the test set: apt_103 (old, mansard type) +17% → +7%, apt_120 (new, "attic
floor") +37% → +26%. apt_120 stays high: its own seller asks 25% below its neighbourhood cell, and the bank 15%
below that again; the attic explains part only. Next: sloped ceilings from the photos. A penthouse with terraces
(apt_104, −30%) goes the other way: keep it apart.

## 1. Information on the complex (building identification)

Tested 10 Dec 2026 on both blind runs (1424, 1803); nothing built into the estimator yet, because nothing below
improved the whole test set.

1. Same street + same number of floors + same building type as "the building" (`scripts/building_same_street_test.py`):
   found for 77 of 115 flats (53 with 3+ listings) in the full crawl. No net gain: it fixes Dirsi (apt_093
   +27% → +10%), apt_103 (+18% → +5%), Filigree (−20% → −2%), but Lisi and Didi Digomi have many towers of
   one height on one street (Lisi Veranda −11% → +27%).
2. Identified building (`scripts/building_names.py`: Gemini Flash Lite reads each description for the complex
   name and spellings, developer, house number, block; cached in `data/building_names.json`, 6,000+ listings;
   `scripts/building_identified_test.py`): same complex name (not only the developer's) or same house number
   on the same street, same floors. Complex named in 22 test flats, house number in 49; a building with
   listings for 24, 3+ for 8. No net gain (median 6.9–7.1%, ±10% 60–62%). (Wrong conclusion drawn on 10 Dec,
   corrected 11 Dec, see 5: banks do follow the building, about 3/4 of its premium, not all of it.)
3. What does show: the building's **class**. On both runs, flats in a named complex whose description says
   premium / business class / elite / pool (7 flats) come out 14–20% too low; named complexes without those
   words are fine (lean about 0). Premium words alone (16 flats): −8%.
4. Comparables of the same class (premium flat: only comparables whose own text says premium, if 3+): premium
   flats' lean −8% → −6%, ±20% 69–75% → 81%, Filigree −20% → −11%, Retro Dadiani −21% → −17%; overall
   unchanged. The words are a weak label: agents call ordinary buildings premium too.

5. 11 Dec 2026, the user's idea (premium flat: compare with premium complexes of its neighbourhood) and their
   correction ("banks don't follow the complex's asking prices": no proof). `scripts/building_names.py --crawl`
   read the complex name of every new-building listing in the crawl (23,220; a complex named in 5,250; cached in
   `data/building_names.json`); `scripts/premium_complex_test.py <run>` builds the directory (spellings merged
   only when nearly identical: Filigree / Filigreen, not Filigree with White Square) and each complex's
   **asking level** = median of its listings' $/m2 against their neighbourhood for the same building type,
   condition and size band (as street levels). The flat's own listings and look-alikes never count.
   - Banks DO follow the complex: across 13 test flats whose complex has 3+ other listings, bank vs the
     neighbourhood estimate follows the complex's level with slope 0.76. Lisi Veranda asks +47% over Lisi lake;
     the bank put our flat +36% over the neighbourhood estimate. The 10 Dec test priced it fully from its own
     building (+25% too high) and that was misread.
   - "Premium" in the description is mostly marketing: of the 7 named + premium-word flats only 3 complexes ask
     clearly above their neighbourhood: Lisi Veranda +47% (58 listings), Retro Dadiani +44% (2), Axis
     Chavchavadze +32% (2). Monolith Green City 0%, Bloom Bagebi +4%, Archi Alley +5%, Filigreen −4% ask like
     their neighbourhood, so their misses have other causes (apt_083 Archi Alley is labelled old: wrong type, fixed 11 Dec;
     apt_102 Filigree first floor −20%, apt_060 Bloom white frame −14%: open).
   - Premium complexes nearby as comparables (the user's idea; complex 15%+ above its neighbourhood): Axis
     Chavchavadze −9% → +5% (19 comparables in Vake), Lisi Veranda −11% → +29% (its premium neighbours ask more
     than the bank credits), Retro Dadiani unchanged (no other premium complex listed in Nadzaladevi).
   - Best: the flat's own complex level, shrunk (n×level + 3)/(n + 3), to the power 0.75, in place of the
     street factor, only for complexes 15%+ above their neighbourhood with 2+ other listings. Both runs, all 3
     improve: Retro Dadiani −21% → −11%, Axis Chavchavadze −9/−11% → −6/−8%, Lisi Veranda −11/−12% → −3/−4%;
     nothing else changes. Overall ±10% 62% → 63% (1803), 64% → 66% (1424); median 7.1 → 6.9%, 7.0 → 7.0%.
     For every complex (cheap ones too, e.g. Dirsi −21%): neutral, so not used.
   - How many listings are enough (51 complexes with 20+ listings; k drawn at random, against the complex's
     other listings): 1 listing typical miss 7.4% (1 in 4 off by 16%+), 3 → 4.8% (10%+), 5 → 4.0%, 10 → 3.2%,
     20 → 2.7% (5%+). 3 that agree within ±8% of each other (3 in 4 cases) → 4.3%, as good as 5 at random;
     3 that disagree → 7.3%, as bad as 1–2. Nearby buildings (the same street, other listings) predict a
     complex's level well (3.3%; flattered: unnamed listings of the complex sit on its street too), and a
     blend, street counted as 5 listings, beats either alone at every count (3 listings 3.3%, 10 → 2.9%).
   - Proposed rule (the user: 3 listings alone is thin, 20 is enough; check that the 3 agree; look at new buildings nearby): complex level =
     (n × complex median + 5 × street level) / (n + 5), n halved when its listings disagree (spread > ±8%);
     factor = level^0.75 in place of the street factor. On complexes 15%+ above their neighbourhood: both runs,
     3 of 3 better (Retro Dadiani −21 → −13%, Axis Chavchavadze −9/−11 → −3/−5%, Lisi Veranda −11/−12 →
     −2/−3%), ±10% 62 → 63% and 64 → 66%. On every complex: 8 better, 6–7 worse (Dirsi apt_093 +27 → +19%,
     apt_094 −7 → −13%), small net gain; so ordinary and cheap complexes stay on the street factor for now.
   - BUILT 11 Dec 2026: `src/apartment_estimator/complexes.py` (rule above; constants COMPLEX_*),
     `scripts/complex_directory.py` -> `data/complexes.json` (392 complexes with 2+ listings, 49 with 20+;
     developers' names with many projects, e.g. "Archi", are not complexes). estimate_price takes
     `complex_name`; the agent asks for it; the blind test passes the name read from the blind description
     (Gemini Flash Lite, cached in data/building_names.json). Tests: tests/test_complexes.py (45 pass).
   - Live blind run 2026-12-11_0353 (LangSmith experiment blind-0b6d38cd, 7.5 minutes), same 115 flats as 1803:
     median 7.1 → 6.9%, ±5% 38 → 40%, ±10% 61 → 63%, ±20% 91 → 90% (apt_068 +16.7 → +20.0%, live drift),
     lean +1.8 → +2.1%. Applied to 3 flats: Retro Dadiani −21.0 → −14.0%, Axis Chavchavadze −8.7 → −4.1%,
     Lisi Veranda −11.0 → −3.1%. Into ±10%: apt_063 (complex), apt_054 (full Saburtalo street table), apt_002
     (drift); none out.
   - Next for complexes: the upload form's complex field (matched to the directory, with suggestions);
     refresh the directory with each crawl; Retro Dadiani and Axis Chavchavadze rest on 2 listings each.

Later (the user's point 3): a description that says premium but names no complex: analyse more (photos,
amenities named: pool, concierge, underground parking); a premium label alone is not enough.

## 6. Italian yard

What moves the price (the user, 10 Dec 2026): old Italian-yard buildings are the most variable of all.
- Windows on the street are worth much more than windows on the yard: most yards are run down.
- In the cheapest ones the bathroom and kitchen are across the shared hallway, so you walk through public
  space to reach them: always a big drop.
- Some buildings are structurally broken and need serious work.
- Entering through the yard costs privacy; an own entrance from the street is priced differently.
Judge these from the photos and the description; give two figures when the entrance is not known.

Measured on 10 Dec 2026 in the full crawl (28,166 listings after reposts; asking $/m² against the same
neighbourhood, building type, condition and size band):

| Old buildings | Listings | Asking $/m² |
|---|---|---|
| Description names an Italian yard | 200 | **−8%** (95% range −10 to −4) |
| ... and mentions an own entrance | 20 | −6% (−16 to +2) |
| Other old buildings with windows on the street | 79 | +8% (+3 to +13) |
| Other old buildings with windows on the yard | 87 | +3% (0 to +9) |
| Shared or outside bathroom/kitchen | 5 | too few |
| Emergency status / cracks | 54 | too few, and most mentions are denials ("no emergency status") |

Sellers rarely write the bad traits (5 of 8,508 old-building listings mention a shared or outside bathroom),
so the description alone cannot find them. In the test set 2 flats are in Italian yards, both estimated too
high: apt_008 Sololaki +10%, apt_066 Didube +14% (with −8%: about +1% and +5%).

Photos find more (the user: many listings do not say it). On 10 Dec 2026 Gemini checked the photos of the 27
old-building test flats (`data/photo_traits_subjects.json`, from `scripts/photo_traits.py`; its prompt and
fields in the to-do below). Italian yard in 5: apt_008 and apt_066 (also in the description), apt_078 (site type
Italian), apt_002 (found only by the photos), and apt_050 (site type Italian; its photos show only rooms).
Our errors on them go both ways, as the user said they are the most variable:

| Flat | Error | What the photos show |
|---|---|---|
| apt_008 Sololaki | +10% | ground floor, windows and entrance on the yard |
| apt_066 Didube | +14% | duplex whose lower floor is a 66 m² half-basement; cracks on the facade |
| apt_078 Chugureti | −5% | wooden gallery onto the yard, entrance through the yard, a crack |
| apt_002 Chugureti | −10% | run-down yard and cracked gallery, but a balcony on the street |
| apt_050 Chugureti | −18% | renovated, 3.4 m ceilings |

So one −8% for every Italian yard would make three of the five worse: the traits decide the sign.

To do:
1. Apply the Italian-yard discount only together with the traits, once step 3 has measured them.
2. Extend the subject's photo check (done as a test on 27 flats): Italian yard yes/no/unclear, what the
   windows look onto (street, yard, both, greenery), the yard's state, bathroom and kitchen inside the flat or
   across a shared hallway, cracks or serious damage, entrance from the street or through the yard. Most
   listings show only rooms (20 of 27 were "unclear"), so the form has to ask too.
3. Calibrate those with photos: download the photos of the ~200 Italian-yard listings in the crawl, run the
   extended check and measure each trait's price gap (as above), so each gets its own figure.
4. Upload form: Italian yard? entrance from the street or the yard? windows on the street or the yard?
   bathroom and kitchen inside the flat? emergency status or cracks?

## 5. Old valuations

Not price drift (the user: prices do not move that much in 2–3 months, and the misses go both ways). The
valuations from before September 2026 are mostly the unusual flats that stayed unsold (penthouse, attics,
premium complexes): keep them in the test as the hard cases.


## Web search before asking the owner (11 Dec 2026, evening)

The user: "can't [we] perform a google search for questions like that, instead of asking owners". apt_076's agent
asked the owner twice whether Blox Avlabari has 21 or 23 floors; the developer's site says 22. Added
`research.web_search` (Gemini with Google Search grounding; every line with a money or valuation word dropped,
links and big numbers blanked; answers cached in data/web_search.json; 120 s wall clock) as a tool for the blind-test
agent and the live agent (tools.web_search, agent.TOOLS). Instructions: search before leaving a building fact as an
owner question; developer site and korter outweigh listings; never search a listing ID.
- 5 flats with building questions (apt_025/052/056/075/076): it found the facts (Eco Lisi 2023, York Orta 2020,
  house 41; Bochorma has two towers: Blox Avlabari 22 floors at No. 16, Sigma-geo 21 floors at No. 18), but 4 of 5
  estimates did not move: floors, build year and house number weigh little in the price. Its value so far: fewer,
  sharper owner questions.
- Full run 1932 with it: within 3% 28, within 5% 49 (43%), within 10% 79, within 20% 107, median 6.0% (1827: 31 /
  48 / 80 / 107 / 5.7%): accuracy unchanged within noise (0.5 points per flat). Owner questions 127 -> 75; flats
  asked about a building fact 61 -> 38. 188 searches on 114 flats. Failed: apt_033 (no comparables), apt_083 (504).
- COST: those 188 searches ran 2,618 Google queries (median 11 per search, up to 42), and Vertex bills grounding
  per query beyond a monthly free amount (5,000 for Gemini 3+, per the pricing page; to be confirmed in the user's
  billing). Fixed: thinking_level low + "at most 3 searches": 3-6 queries per search, same facts on the checks.
- Street-label run 1827 (full): within 3% 31, within 5% 48 (42%), within 10% 80, within 20% 107, median 5.7%
  (best so far on 3%, 5% and median); 2 failed (apt_033 no comparables, apt_054 server disconnect).
- Locked holdout (8 fresh flats, run once, 1919_holdout): within 5% 2/8, within 10% 4/8, median 10.4%, lean +7.2%;
  big misses are unusual flats (250 m2 Lisi Lake +56%, 153 m2 with an 80 m2 veranda +17%, old 107 m2 Ortachala +29%).
  Next lever from it, measured on the crawl not the holdout: price veranda/terrace m2 below living m2.
- REMOVED from both agents (11 Dec 2026, the user: "if search does not improve accuracy lets remove that").
  research.web_search and data/web_search.json stay, unused. A change has to improve accuracy to stay in.

## The description wins over the listing's fields (11 Dec 2026, night)

The user: "if facts in parameters and description don't match, we replace parameters with the description's data,
because the description is always more correct". `src/apartment_estimator/listing_facts.py`: Gemini (3.8 Flash)
reads each description once (cached by listing ID + text in data/listing_facts.json) for neighbourhood, area,
floor, building floors, old/new, rooms, bedrooms; `reconcile` puts the description's value wherever it contradicts
the field or the field is empty. Rules from checking every conflict on the 128 flats by hand:
- a specific neighbourhood (Lisi lake, Vedzisi) beats a different listed one; a broad name (Saburtalo, Vake,
  Isani) only when it is another of the site's districts ("in Saburtalo" for a Vedzisi flat is no conflict);
- the Dighomi massif is the site's "Digomi" (434 of 434 crawl listings with that address), not "Digomi 1-9"
  (mostly Bob Walsh St); "Dighomi" alone counts as nothing;
- area only when the text states the total (apt_044 "living area 64.14, basement 29.45", apt_013 "s.f. 56": parts);
  differences under 2% ignored; a floor above the top floor ignored.
13 of 128 flats corrected, e.g. apt_083 old -> new (Archi Alley), apt_045 floor 3/12 -> 2/9, apt_051 Tabakhmela ->
Didi Digomi, apt_096 Lisi lake -> Vashlijvari, apt_006 Lisi lake -> Nutsubidze plateau, apt_052 floor 1 -> 2 ("on
the second-floor level"). apt_056's "main entrance to Lisi" is not caught (its "building in Lisi" sentence was
cut from the blind text with the bank figure). Used in blind_test.py (reposts still searched by the listed
fields) and in the live read_listing. The web form (no AI) is unchanged.
Also fixed: the 7 new holdout flats had no old/new, rooms or condition (scripts/fetch_page_details.py was not run
for them); fetched and rebuilt, test flats unchanged. Full run started (full_run4.log). A holdout re-run was started too and stopped at the user's word (5 of 8 done in data/blind_results/2026-12-11_2051_holdout.jsonl: partial, not read). Run the holdout only once, after a round of changes. Then re-run in full at the user's word (holdout_run3.log) alongside full_run4.
- 11 Dec 2026, the user: "please dont use them yet". The holdout (apt_121-apt_128) is NOT to be run or used in any
  analysis or diagnosis until the user says so. (It was run twice tonight: 1919, 2056.)

## Test speed (11 Dec 2026, the user: "115 flats in 1 hour???")

Phoenix's spans (read from ~/.phoenix/phoenix.db; its API times out on a full run): about 60 s per flat =
research agent ~20 s (4-5 model turns one after another) + estimate_price ~38 s (AI appraiser ~22 s, myhome.ge live
search ~10 s, up to 45 s). Only 4 flats ran at once, and myhome.ge is held to 8 pages in flight, ~1 page a second
for the whole program (bot checks), so every run re-downloaded the same search pages. Changed: myhome searches and
listings are cached on disk (data/myhome_cache, parsed results, MYHOME_CACHE_HOURS; blind_test sets 12 h, live
quotes stay fresh), and blind_test runs 12 flats at once by default. Expected: the first run of a day is still
bound by the site; later runs that day ~10 min. Next if needed: the AI appraiser's 22 s (thinking level).

## First floors and large flats (11 Dec 2026, night)

- First floors: BANK_FIRST_FLOOR x0.92 off (it stacked on the cut by kind added 11 Dec). Live run 2135 on the 15
  first-floor test flats: within 5% 3 -> 6, lean -6.9% -> -1.1% (median |error| 7.1 -> 7.8: still scattered by
  kind: apt_008 italian yard +16, apt_044 dark +14, apt_095 +27; apt_075 bright -11). Combined current picture (1827 +
  description-corrected flats from 2051/2114 + first floors from 2135): within 3% 35, within 5% 51 (45%), within 10%
  82, within 20% 106, median 5.6% (1827: 31 / 48 / 80 / 107 / 5.7%).
- Large flats (130 m2+, 9 test flats): not a size-rule problem (comparables are 175-345 m2; size adjustment small).
  Median and AI appraiser miss in opposite directions; replay with the AI's share at 0.5 for 130 m2+: large flats
  within 5% 3 -> 6, whole set 48 -> 51. Only 9 flats; general versions (0.5 when comparables disagree, or under 30
  comparables) gain nothing (split halves: +-1). Not built. To validate without the holdout: on ~60 large crawl
  listings, does the AI or the median predict the asking price better?
- apt_104 (280 m2 white-frame penthouse) and apt_026 (250 m2, dated, 2000-2012 building) stay misses either way.
  Era 2000-2012 does not lean high in general (12 flats, -2.0%). Era 2013-2019 leans -4.8% (30 flats, 8 within 5%):
  a bigger group worth a look.
- Large flats, checked on the market (11 Dec, night): 60 crawl listings of 130 m2+ priced by median and by the AI
  appraiser against their own asks: more AI weight does not help (within 5% of the ask: 0 -> 13, 0.25 -> 11, 0.5 ->
  10); the two land on opposite sides of the ask in 7 of 60. The 9-flat gain was luck: not built.
- 2013-2019 buildings: SUBJECT_ERA_FACTOR x1.03, measured on 1,962 market listings with a photo era (renovated
  2013-2019 -3.7% vs other eras -0.7%; scratch era_market_check.py). Live run 2151 on the 30 test flats in 2013-2019
  buildings: within 5% 8 -> 11, within 10% 18 -> 20, lean -4.8% -> -2.0%. KEPT.
  Current picture (1827 + description fixes 2051/2114 + first floors 2135 + era 2151), 113 flats: within 3% 39,
  within 5% 54 (48%), within 10% 84, within 20% 106, median 5.3%.
- Market leads seen on the way (not built): black-frame flats come out -17% against their own asks in new buildings
  of every era (116 listings): RENOVATION_USD_M2["black"] -600 looks too deep; business class in 2013-2019 white or
  black frames -26%. Few test flats are frames, so a test run would barely show it.
- Without the AI appraiser (same flats, step taken out): within 5% 45 vs 51, median 6.9% vs 5.6%.
- AI only (11 Dec, night; scratch ai_only.py): each test flat's facts, cleaned description and up to 8 photos, "what
  would a Georgian bank value it at", no comparables. 113 flats: within 5% 6 (5%), within 10% 22, median miss 19.4%,
  all 19% low (it thinks ~$1,220/m2 where the banks say ~$1,515: its price knowledge is out of date). With that
  lowness removed by one constant: within 5% 43, median 6.6% (our method 54, 5.3%). As an extra signal in the blend
  (level learned on half the flats, scored on the other): -2 to +2 within 5%, i.e. nothing. Not used.
- Holdout, at the user's request (11 Dec, 22:02; run 2026-12-11_2202_holdout), current system vs AI only (correction
  /0.806 learned on the 113 test flats): ours within 5% 2/8, within 10% 6/8, within 20% 7/8, median miss 7.7%; AI
  only 1/8, 2/8, 4/8, 21.8%.
  Earlier holdout runs: 1919 median 10.4%, 2056 7.9%. AI-only texts checked: no price, bank figure, money or bank
  words in any of the 113 texts.
- Size window of the comparables (AREA_RANGE), tried 11 Dec night (scratch area_window.py): +-10/15/20/30%.
  Market (2,000 crawl listings vs their own asks): within 5% 28/27/28/28%, median 9.9/9.6/9.6/9.8% (no difference;
  the size factor already corrects $/m2 for size). Test flats (replay with the AI's saved figure blended back):
  within 5% 50/50/50/54 of 113. Narrower is not better: kept at +-30%.

## Full runs, 11 Dec 2026, 23:13 and 23:31 (all of the night's changes together)
Description wins, first floors cut once, 2013-2019 x1.03, and the size window. Same 112 flats:
| run | within 3% | within 5% | within 10% | within 20% | median | lean |
| 1827 (start of night) | 31 | 48 (43%) | 79 | 106 | 5.7% | -1.9% |
| 2313, +-35% | 33 | 54 (48%) | 81 | 105 | 5.4% | -0.2% |
| 2331, +-30% | 37 | 51 (46%) | 80 | 105 | 5.7% | -0.3% |
+-35% KEPT (AREA_RANGE 0.35, live search widened to match). Failures: 2313 apt_117 (Gemini 504 timeout), 2331 apt_033
(no comparables at +-30%; priced at +-35%). Speed: 9.3 min for a full run with the search cache warm (18.2 min cold).
Google sign-in (ADC in <folder of GOOGLE_APPLICATION_CREDENTIALS in .env>) expired once tonight: run 2310 failed on all 115; re-login with
`CLOUDSDK_CONFIG=<folder of GOOGLE_APPLICATION_CREDENTIALS in .env> gcloud auth application-default login`.
Open: estimate() crashes (statistics.StatisticsError) when every comparable is an outlier (e.g. 2 far apart).

## 12 Dec 2026: poor-quality new buildings (apt_077) and apt_056's Lisi description

**Poor-build photo check: built, switched off** (`photos.subject_build_quality`, `scripts/blind_test.py` POOR_BUILD,
`tools.estimate_price(poor_build=True)` prices the flat from old Soviet-block comparables). The user: a badly built
new building can sell at Soviet "Chekhuri" prices, and only the building photos can tell.
- Pricing works: apt_077 priced as a Soviet block, offline, goes +44.4% -> -6.7% (only 5 old comparables in Bagebi).
- Detection does not: 3 checks on its 25 photos (own + reposts) said "not shown". Once told that balcony shots
  along a wall show the flat's own facade, they said "ordinary": its own wall is finished plaster with a uniform
  railing. The block with every balcony enclosed differently stands across a gap in both photos (05, 10), and the
  AI cannot tell whether it is the same complex.
- On the 88 new-building test flats the first prompt flagged 3: apt_052 (+0.6%, offline as Soviet +3.9 -> +5.0),
  apt_055 (+4.2%, -1.1 -> -8.0), apt_113 (-11.1%, -9.3 -> -11.1). None was too high, so no full run.
- Open: what tells the user apt_077's building is the bad type. Without a cue the photos show, it stays off.

**Description reader v2** (`listing_facts.py`, VERSION 2): "at the (main) entrance to X" places the flat in X, and
Lisi = "lisi lake". apt_056's text says both "near Lisi Lake Park" and "at the main entrance to Lisi", and the old
reader treated it as only "near", so the agreed "description wins" rule never moved it out of Vake in any run.
Re-read on 111 test descriptions: only apt_056 changes. Offline, Vake +18.8% -> Lisi Lake -16.1%. It is a
business-class building that the bank put between the two neighbourhoods: Lisi Lake white frames ask $1,630/m²,
Vake $2,740/m², bank $1,898/m². Not yet in a full run.

**apt_101 and apt_054 look like one flat entered twice**: 19 Kutateladze St, floor 15/17, 3 rooms with a walk-in
wardrobe, bank $169k on both (95 vs 90 m²; asks $175k and $159k). Both come out about 20% high in run 2313.
- Checked by eye (12 Dec): the AI's descriptions of the flagged buildings were right. apt_055: stained plaster and
  a makeshift tarp-covered top floor. apt_052: bare patchy plaster and mismatched balconies. But apt_055's bank
  figure is still at new-building level, so a bad look does not always mean a Soviet price.
- The user's cue for apt_077: the block opposite has mismatched colours and balconies, and the flat's own wall looks
  the same (same plaster, pipes, barred windows). Scratch test scratchpad/cue_test.py adds it to the prompt. It
  has not run yet: the Google sign-in expired (RefreshError). Re-login, then rerun it on the 88 new-building flats.
- **Pricing rule replaced (the user, 12 Dec): between Soviet and proper new buildings**, and this type was built mostly
  2000-2012, almost all before 2016. `tools.poor_build_factor`: halfway (in logs) to the same flat priced from old
  buildings, never above x1, applied after the appraiser's blend. Run 2313's errors with it: apt_077 +45.5% -> +16.8%,
  apt_055 +4.2% -> +0.5%, apt_052 unchanged (+0.6%), apt_113 -11.1% -> -12.3%. The dates and the "same-looking block
  opposite" cue are now in photos.BUILD_PROMPT. Still off (POOR_BUILD) until cue_test.py shows which flats it flags.

**Full run 2026-12-12_1635 (POOR_BUILD on, description reader v2), 115 of 115 priced.** Same 114 flats as run 2313:

| Run | ≤3% | ≤5% | ≤10% | ≤20% | median | lean |
|---|---|---|---|---|---|---|
| 2313 | 33 | 54 | 81 | 106 | 5.7% | +0.3% |
| 1635 | 35 | 51 | 83 | 106 | 5.7% | -0.1% |

- The photo check flagged 8: apt_026, 052, 055, 071, 074, 089, 107, 113 (not apt_077). Same run with and without
  the cut: within 5% 4 -> 5, within 10% 6 -> 7, mean miss 6.0% -> 3.8%. apt_055 got worse (-0.7 -> -6.1).
- apt_056 moved to Lisi Lake: +24.1% -> -17.0%.
- The 105 untouched flats went 50 -> 46 within 5% (48 of 104 in run 2331). Not the updates: no correction changed, no
  pricing input changed except total_floors on 2 flats; the live comparables moved. 7 fell out (4 of them to
  5.4-6.2%), 3 came in. Average price move 1.3%, the same as between 2313 and 2331 (1.4%).
- Run-to-run noise of about +-4 flats within 5% is larger than most single changes: judge a change on the same run
  with and without it.
- The poor-build and era/class checks run only in scripts/blind_test.py; web.py and agent.py do not call them.
- **Each building check on and off, run 1635, all 115 flats** (offline re-price ratio applied to the live result):
  all on 35 / 52 / 84 within 3 / 5 / 10%, median 5.6%; without bad-building 34 / 51 / 83; without class 29 / 48 / 82;
  without age 32 / 49 / 83; without all three 29 / 44 / 79, median 6.4%. Age and class were judged on 89 flats (8
  unclear), the bad-building check ran on 89 (8 flagged, 6 prices changed).
- Goal check: 52 of 115 (45%) within 5%; 95% is 110 flats. First full run 10 Dec 1424: 42 of 114 (37%).

**What the misses are made of (run 1635, 13 Dec; asking prices used for diagnosis only).** 102 of the 115 bank figures
are what the seller's ad says the bank valued it at, 10 more come from the ad in other ways, 3 from the user. The
seller's own asking price is within 5% of the bank figure on 57 of 115 flats, ours on 52. Of our 63 misses, on 22 our
figure is within 5% of the asking price. We hold one real appraisal report (livo.ge, 2024).

## 13 Dec 2026: detailed listings only, again (the user), run 2026-12-13_0020

The 25 flats with 5+ filled details (`listing_details.py --min 5`): 7 / 12 / 18 / 24 within 3 / 5 / 10 / 20%, median 6.8%.
The other 90 flats in run 1635: 29 / 41 / 65 / 83, median 5.5%. **Detailed listings no longer do better** (48% against 46%
within 5%). Of the 25, the 10 with a long description (265+ characters, the median): 3 / 10 within 5%, 8 / 10 within 10%.
- The "details filled predicts the hit rate" pattern above is gone. Run 1331 -> run 1635, within 5%: 0-1 details 23% ->
  43%, 2-4 details 42% -> 45%, 5+ details 60% -> 44%. Do not build on it (confidence problem, owner questions).
- Since run 1415 (15 of 25): apt_048 and apt_065 left 5% when the economy class cut came in, apt_044 when the second
  first-floor cut was removed, apt_012 drifted +1.3% -> +7.0%; apt_107 came in (+17.1% -> 0.0%).

**The user's notes on the four biggest misses among the detailed flats (13 Dec), each checked; nothing built:**
- apt_038: behind the Russian embassy, on a dead end off Chavchavadze, not on the avenue itself (the user, from the
  photos). It got the avenue's street factor x1.058; without it +20.0% -> +13.4%. Other ads at No. 75 ask about
  $2,460-2,700/m2, the same as the avenue (median $2,692, old flats 25-60 m2), so the address data cannot show it.
- apt_077: our photo check said "modern", high confidence; the user says it is not so good. Offline (run 1635) as standard
  +47.8% -> +41.6%, as standard plus the bad-building cut +12.6%, as old_livable plus the cut +6.3%.
- Khrushchev blocks, market: 2,058 old flats with a known series (market_eras.json + the crawl), each against its
  neighbourhood, condition and +-35% size: Khrushchev -4.4% (129; 95% -6.7 to -1.7), lowest of the big block series;
  Saburtalo -10% (37), Digomi -2% (21). Czech +2.0%, Moscow +1.7%, City -2.5%, Italian yard -5.6%. On the 5 Khrushchev
  test flats x0.956 is worse: mean miss 3.7% -> 6.1% (apt_024 +12.3 -> +7.4, the other four move away). Not built.
- Taste: an AI check of each flat's photos (scratchpad taste.py) called apt_077 and apt_076 tasteless. But the 41
  tasteless test flats lean -1.5%, the 15 tasteful 0.0%, so ugly flats are not overpriced. Pricing "modern but
  tasteless" as standard (14 flats): within 5% 6 -> 3. Not built. apt_076 is already priced as standard, and under the bank.

**apt_101 removed from the test (the user, 13 Dec): the same flat as apt_054** (identical photos, 19 Kutateladze St, floor
15/17, bank $169k). apt_054 stays: newer ad, full description, house number. `bank_figures.REMOVED`; the full test is now
114 flats. Two more doubles confirmed from the photos, still in the test until the user decides: apt_072 = apt_114
(Temqa, 104 m2, bank $105k on both) and apt_010 = apt_018 (Brtskinvale St, 66 m2, bank $81k and $82k).

**apt_114 and apt_018 removed too (the user, 13 Dec): the full test is now 112 flats.** Run 1635 on those 112: 35 / 51 / 82 /
105 within 3 / 5 / 10 / 20%, median 5.5%.

**"Renovated but tasteless" as a renovation level (the user's idea, 13 Dec): tried, not built.** Added to photos.LEVELS in a
scratch copy (tasteless_level.py), the 89 finished flats re-rated twice: 13 tasteless both times (6 were modern, 7
standard), 2 only once (apt_059, apt_077). Offline on run 1635, within 5 / 10% of the 112 by the level's price against
modern: now 51 / 82; $0 49 / 83; -50 49 / 84; -75 47 / 84; -100 48 / 83; -150 46 / 83; -200 45 / 80; -250 46 / 78. The
13 already lean -3.4% against the bank, so a cut moves most of them away. The AI appraiser's reaction is not simulated.

**The 0.94 bank multiplier, rechecked on the 17 full runs (13 Dec; recounted, nothing changed yet, the user decides):**
mean flats within 5 / 10%: x0.94 46.0 / 75.9, x0.95 46.6 / 74.4, x0.96 47.9 / 74.8. x0.96 has more within 5% in 15 of 17
runs; on run 1635 51 -> 56, mean miss 7.4 -> 7.7%. Without a multiplier 42 within 5%, worse in every run.

**A bigger cut for first floors in old buildings (the user, 13 Dec, from apt_095: ours $178k, TBC $140k, ask $180k).** Today:
normal -2%, dark -9%, low quality -11%, Italian yard -13%. Offline on run 1635, 7 such flats, all 112 within 5 / 10%:
now 51 / 82; 5% more on all 49 / 84; 10% more 49 / 82; 20% more 48 / 80; at least 6% in total 51 / 82 (apt_095 +27.1 ->
+21.9, apt_050 -0.8 -> -4.8); at least 10% 50 / 82. On runs 2313 and 2331 the 6% minimum costs one flat each. Not built.

**Built (the user, 13 Dec): a first floor in a Soviet block gets its own cut, at least -10%** (`SOVIET_FIRST_FLOOR`, old
building of 5+ floors; a deeper cut by kind stays; Italian-yard houses are not in it). The seven "old first floors" above
mixed three Soviet blocks (apt_095, apt_044, apt_109) with four old houses (apt_008, apt_050, apt_066, apt_067), which is
why a cut looked useless. Market (scratch soviet_first.py): Soviet first floors -5.5% against middle floors (399; 95%
-7.4 to -3.2), Saburtalo -9.3%, Vake -10.3%, renovated -8.8%, about 0 in Gldani, Varketili, Temqa, Didube. Offline on
the last 4 full runs: within 5% unchanged in all four, within 10% +1 in one, within 20% +1 in three, mean miss lower in
all four (1635: 7.41 -> 7.31). Live run 2026-12-13_0146: apt_095 +27.1 -> +16.4, apt_044 +12.1, apt_109 +0.9. Tuned on
three flats: watch the next Soviet first floors, above all in Gldani and Varketili.
- Keeping low old houses and blocks apart among the comparables (like with like): within 5% 48 -> 47, 53 -> 52, 51 -> 50,
  51 -> 51 on the four runs. Not built: the Soviet flats' comparables hold few low houses already.
- apt_050 is listed as project type Italian, but the photos gave "normal". Priced as an Italian yard it goes -0.8 -> -11.9.
- apt_044: the research found 29.45 m2 of its 93.59 m2 is basement; we price all of it as living space. To check.

**Basement space counted for less than living space (the user, 13 Dec): measured and tried, not built.** 284 crawl ads that give
a basement's size, read by the AI (scratch basement.py): a basement m2 is worth about 45% of a living m2 (97 usable; 95% 25 to 65%).
Only apt_044 clearly counts one in its m2 (64.14 living + 29.45 basement). Priced as 64 m2 plus the basement at 45-50% it stays
about where it is, as a 64 m2 flat's $/m2 is higher ($2,087 against $1,730 at 94 m2). apt_040's 7 m2 comes on top of its 35 m2.

**Run-down Italian yards (from apt_008, the user, 13 Dec): built later the same day, see the fixes for the 12.** First floors in an Italian yard
with 2+ low-quality signs ask -18.8% (31; 95% -26 to -12), with 0-1 signs -2.2% (25); all get -13% now. apt_008 has 2 signs:
x0.81 instead of x0.87 gives +15.0 -> +7.1%. apt_066 (2 signs) is priced as a half-basement, so it would not change.
Street factor on/off, last 4 full runs, within 5%: 48/43, 53/44, 51/47, 51/46: it stays.

**Built (the user, 13 Dec): an attic flat gets its own discount, x0.85 of a middle floor** (`ATTIC_FACTOR`), in place of the
top floor's x0.97, the no-lift x0.95 and the earlier x0.92 on top of them. Market (scratch attic.py; 486 ads that mention an
attic, read by the AI): finished attics -15.4% (51; 95% -22 to -11), old -16.1%, new -14.9% (10 only), 80+ m2 -18%; other top
floors -4%. Unfinished attics -58% (9, too few to use). The test has two attics: apt_120 (was -10.8% in all) and apt_103 (no
lift, already -15.2%). Offline, last 4 full runs: within 5% unchanged, within 20% +1 in each. Deeper cuts fit apt_120 but lose apt_103.

**New-building first floors at -23/-24% (dark, small windows), questioned by the user 13 Dec; left as is.** An ordinary new first floor
gets -8%. About half of the small-window sample is really basement-like (high-set windows, "-1 floor" in the text): -40% (15);
the other 13 ask -23%, and dark ones without such signs -21% (34). No test flat gets these two cuts today.

**An extra discount for large flats (the user, 13 Dec, from apt_120): tried, not built.** Size is already priced (-8.9% per doubling of
m2 in new buildings, -15% in old); apt_120's comparables are large themselves (median 105 m2), so it moves only about -1%. The
30 test flats of 100+ m2 do not lean: new 0.0% (24: 11 above, 11 below), old -0.2% (3 / 3). An extra cut on 100+ m2, all 112 within 5% (run 1635):
now 51, -3% 51, -5% 47, -10% 37; on runs 1932 / 2313 / 2331 -3% gives 45 / 51 / 51 against 48 / 53 / 51. From 110 or 130 m2 up: no steady gain.

**A gliding discount per extra m2 on top of the size curve (the user, 13 Dec): tried, not built.** Offline, mean of the last 4 full runs,
within 5 / 10%: now 50.8 / 79.2. Per m2 above 80: -0.05% 51.0 / 79.2, -0.1% 47.2 / 77.0, -0.2% 39.2 / 72.5; above 100: 51.0 / 79.5,
51.2 / 78.5, 47.0 / 75.0; above 60: 48.5, 38.5, 31.2 within 5%. At -0.1% above 80 (run 1635), 17 of 52 flats get closer, 34 further away.
Both ways around 80 m2 at 0.05% (smaller flats up, larger down): 54.0 / 79.0, but within 3% falls 35 -> 31 on run 1635 and it is the
best of 26 variants tried on the same flats: not trusted.

**Full run 2026-12-13_0215 (112 flats, after the Soviet first-floor cut and the attic discount):** within 3 / 5 / 10 / 20%: 36 / 55 / 83 /
108, median 5.35%, mean 7.13% (run 1635 on the same 112: 35 / 51 / 82 / 105, 5.55%, 7.41%). The same run with the two changes taken
out: 36 / 55 / 83 / 106, mean 7.29%. So the changes gave +2 within 20% (apt_095 +27.1 -> +16.4, apt_120 +23.9 -> +18.3) and none
within 5%; the +4 within 5% are flats near the line (in: apt_010, 025, 055, 096, 105; out: apt_023) as live listings and AI
answers moved. x0.96 instead of x0.94 on this run: 39 / 58 / 81 / 105, mean 7.47%.

**Three rules from the misses above 20% (the user, 13 Dec 2026): built.** Live: apt_034 -22.7 -> -8.5%, apt_033 +22.1 -> +12.9%,
apt_104 -21.1 -> -9.6%. Run 0215 with these three flats replaced: within 3 / 5 / 10 / 20% 36 / 55 / 83 / 108 -> 36 / 55 / 85 / 111,
mean 7.13 -> 6.82%. Each rule changes one test flat only, so the test cannot prove them; no full run since. Left at 20% or more:
apt_077 (+46.6) and apt_038 (+20.0, the user: unsolvable, leave it).
- Nearly finished counts as finished (photos.PROMPT, as the comparables' prompt already said). The 18 unfinished flats rated again:
  only apt_034 changed (in_progress -> modern, every time); apt_010 stays in progress.
- Duplex in a Soviet block (old, 5+ floors) x0.92 (estimate.DUPLEX_FACTOR): market -8.4% (67; 95% -17 to -1). New-building
  duplexes ask -10.8% (104; -16 to -7), but apt_005 goes +7.8 -> -4.1 and apt_112 -6.8 -> -17.1: not built.
- Luxury top floor (estimate.is_luxury_top): whole floor or own lift, top floor, new business/premium building -> premium class,
  no top-floor cut. The user's rule; the market does not show it: penthouses of 150+ m2 ask -14% per m2 (62), only 13 ads say
  "whole floor" or "own lift". apt_104's value is Livo's, not a bank's.
- Layout facts (duplex, whole floor, own lift) are read from the description into data/layout_facts.json.
- scripts/blind_test.py --only without --all waits for Enter after each flat: use --all --only in the background.

**Why the 25 flats are 10-20% off (the user, 13 Dec 2026; run 0215 + the three fixed flats).** One fact changed at a time, offline:
- Something about the flat we missed (12): apt_110 three rooms have small high windows, the photo check said "large" (low quality:
  +16.7 -> -3.6); apt_022 complex factor x1.08 rests on 4 ads of ONE designer flat (without it +11.5 -> +3.2); apt_092 36 of its
  97 m2 is a terrace (a terrace m2 at half: +11.0 -> -7.1, at 70% about 0); apt_093 Dirsi's own asks, $1,266/m2 on 31 finished flats
  (+18.8 -> +11.6); apt_041 no interior photo, priced as newly renovated (white frame -2.2, standard +8.5); apt_006 bare concrete
  ceilings (black frame +2.7); apt_024 enlarged by an extension (market -6 to -7.5%: about +5); apt_008 run-down yard (-19%: about +6);
  apt_033 duplex, 4 comparables; apt_056 the ad says premium class, we used business (-17.0 -> -7.9); apt_108 economy class looks
  wrong (comfort -16.9 -> -10.7; 13-storey neighbours on the street ask $1,953-2,033, we used $1,768); apt_113 a parking space and
  two storage rooms not counted (not tested).
- Renovation grade doubtful from the photos (5): as standard apt_054 +11.2, apt_118 +9.2, apt_090 +5.9; as old_livable apt_106 +9.1;
  as premium apt_031 -11.4. The general "tasteless = standard" rule already failed on all flats.
- Bank and seller far apart, we are near the seller or in between (6): apt_068, 120, 095, 070 (bank low), apt_076, 021 (bank high).
- No clear reason (2): apt_044, apt_017.

**Fixes for the 12 "something we missed" flats (the user, 13 Dec 2026): five general rules built.** Offline on the last 4 full runs, mean
within 5 / 10%: before 51.8 / 80.2, all five 55.5 / 83.5, mean miss 7.53 -> 7.25% (better in each run). Live (runs 0345, and 0242 / 0250
/ 0251 for apt_033, 034, 104) put into run 0215: within 3 / 5 / 10 / 20% 36 / 55 / 83 / 108 -> 37 / 58 / 89 / 111, median 4.9%, mean 6.48%.
- Windows room by room on new first floors (photos.assess_windows, estimate.mostly_small_windows): apt_110 +16.7 -> -2.5.
- Run-down Italian yard, 2+ low-quality signs, x0.81 (was 0.87): apt_008 +14.3 -> +6.4.
- Extension on a Soviet block x0.92 (market -8.1%, 106 ads): apt_024 +13.1 -> +4.1.
- Terrace: outdoor m2 above 20% of the area count 30% (market, 281 ads): apt_092 +11.0 -> -2.0; apt_116 +0.9 -> -3.4.
- One flat posted several times counts once in its complex: apt_022 +11.5 -> +5.2, apt_013 -9.8 -> -16.1 (the same error had helped it).
Each rule moves one or two test flats, so the gain is mostly on the flats that showed the mistake: check it on new flats.
Tried, not built: a cheap complex's own level (apt_093 -> +10, but apt_094, same complex, +1 -> -6); wider sizes when under 15
comparables (apt_033 no better, apt_073 worse); no inside photos = standard (apt_041 +12.4 -> +8.5: one flat, and 2 ads to measure on);
"premium class" in the ad (business class in the photos: +31% of 22 ads, 95% -4 to +37). Wrong earlier today: apt_006's bare ceilings
(7 other white frames have them and are priced fine), apt_113's parking and storage (new buildings: +1.6% and -2.6%, i.e. nothing),
apt_056 (the test copy drops the "premium-class" sentence, as it holds the price). apt_108: no general fix, economy flats do not lean.

**Renovation grades redefined (the user, 13 Dec: "basic" = cheap or tasteless, even if new): measured, not built.** Strict prompt, 3 votes:
24 of 44 modern flats become basic (apt_054, 118, 090, 077, 093, 120, 017...), apt_106 too; apt_031 stays modern. Market, 571 ads graded the
same way (data/photo_grades_market.json), against "newly renovated" comparables: new buildings modern +$72/m2 (163), basic -$76 (224),
old livable -$218 (22), premium +$360 (9); old buildings +180 / -84 / -260. So buyers pay about 7.5% less for basic. The bank figures
do not follow: within 5% falls from 51.8 to 38-51 at every value tried, also with x0.93-0.96 (where today's grades give 50-54.5). Fits a sale price, not the bank's.

**Holdout run on 50 flats (the user's go, 13 Dec 2026, run 2026-12-13_0359_holdout): clearly worse than the 112.** Only totals were read, at
the user's agreement; no miss was looked at and nothing may be changed from it. apt_121-apt_170: 37 solid, 13 weak (`holdout_weak`).
| | flats | within 3 / 5 / 10 / 20% | median | mean |
|---|---|---|---|---|
| the 112 (0215 + re-priced flats) | 112 | 33 / 52 / 79 / 99% | 4.9 | 6.5 |
| holdout, solid | 37 | 24 / 35 / 59 / 84% | 8.6 | 11.7 |
| of them never priced before (apt_129+) | 29 | 17 / 28 / 55 / 83% | 9.1 | 11.6 |
| holdout, weak | 12 (apt_165 got no price) | 42 / 50 / 58 / 75% | 5.8 | 12.3 |
Solid, 95% range: within 5% 22-51%, within 10% 43-76%. So the 112 overstate the accuracy on a new flat: their misses were checked one by one
and rules built from them. Quote 35% / 59% as the expected accuracy, not 52% / 79%. A new rule needs market evidence, not only the 112.

**Older versions priced on the 50 holdout flats (the user, 13 Dec 2026: "maybe we overengineered it"): the work up to 11 Dec night helped new flats,
everything since did not.** Four versions were rebuilt by replaying the recorded edits (pricing code and test script end up identical to today's) and run live on
the same 50; totals only, no miss looked at. Code and results: data/version_test/ (runv.py runs one).
| version | the 112: within 5 / 10% | 37 solid new flats: within 5 / 10 / 20% | median | mean |
|---|---|---|---|---|
| v1, 10 Dec 14:24 (no streets, complexes, building class) | 38 / 62 | 22 / 43 / 76 | 10.6 | 13.9 |
| v2, 11 Dec 07:11 (+ streets, complexes, first-floor kinds) | 41 / 69 | 27 / 43 / 81 | 10.5 | 13.0 |
| v3, 11 Dec 23:13 (+ class, research, description facts, AI appraiser, reposts) | 48 / 71 | 35 / 59 / 81 | 8.4 | 11.7 |
| v4, 13 Dec 02:15 (+ attic, Soviet first floor) | 49 / 74 | 35 / 65 / 81 | 8.4 | 12.1 |
| now (+ 8 rules of 13 Dec) | 52 / 79 | 35 / 59 / 84 | 8.6 | 11.7 |
Mean miss on the 37, now minus v1 -2.2 points (95% -4.8 to +0.3), now minus v3 0.0 (-1.6 to +1.3). The 13 Dec rules concern few flats (3 duplexes,
1 extension, 2 big terraces, 2 low-quality first floors of the 50), so this neither proves nor disproves each one. Stop adding special cases.
All 50 (solid and weak; apt_165 priced after fixing the crash on a missing neighbourhood in blind_test.py), flats within 3/5/10/20%: v1 4/12/21/38, median 10.7, mean 14.2; v2 8/14/21/40, median 10.8, mean 13.6; v3 10/17/27/40, median 8.5, mean 12.6; v4 11/17/29/40, median 8.5, mean 12.8; now 14/19/29/41, median 8.5, mean 12.0.
The user wants all 50 in the comparison tables, not only the 37.

### How valuation is really done, against our program (13 Dec 2026, research only, no code changed)

reviews/valuation_practice.md: the comparison table with sources. In short: the same method, evidence (asking prices)
and bargaining cut as Georgian practice. The break is the National Bank's limit on adjustments (15% each, 25% in all,
35% if justified): only 41% of our comparables fit it, mostly because of renovation. Three offline tests (the limit,
weight by closeness, fresher ads; 15 versions) run the same day: none lowered the mean miss on the 112 (6.5%; bank limit
7.1%, only the 5 closest 8.6%), nor on two earlier runs, nor on 3,000 market ads. Not built: do not retest.
The same 15 versions on the 50 (asked for by the user, totals only): mean miss 12.0% today, best version 11.9%, only the
5 closest 14.4%; no version better than luck. Scripts in data/version_test/three_tests.

### A limit on stacked luxury increases: tested, NOT built (13 Dec 2026, asked for by the user)

Increases that can stack: complex (x1.15 asks or more), building class (business x1.036, premium x1.15), premium renovation.
Scripts: data/version_test/luxury_limit.
- **The 112:** only one flat, apt_063, has all of them (+49%) and it misses by 0.8%. Limits make it worse: -13.0% (limit 1.25),
  -7.9% (1.35), -3.4% (no class increase in a complex).
- **Market ads in complexes that get the increase, class known from photos (27 ads, 14 complexes; whole complex premium
  counted, since these are asks):** all increases: lean -7.6%, mean miss 13.9%; without the class increase: -12.6%, 18.0%.
  Luxury flats already come out too cheap, so a limit goes the wrong way.

### RULE (the user, 13 Dec 2026): the set-aside flats only measure

Never study them one by one, never change the program because of them, and never keep notes about what they show: only totals. Findings
made on them that day were deleted at the user's word, and the fix and the ideas that came from them were dropped: do not bring them back.
Ideas must come from the 112, market ads or outside research.

### Waiting: the user fills in the 112 (13 Dec 2026)

Same page, now for the 112 (`scripts/hand_facts.py`, launch.json "fill-in"); answers in data/hand_facts_112.json. The first 36 = our 23
misses over 10% mixed evenly with 13 good ones. New buttons: exact spot, light and windows, view, room
layout, each worse / usual / better than the neighbourhood.
When they are in: (1) price with our facts and theirs on one frozen market (scripts/hand_facts_test.py), (2) see which answers explain our misses better than shuffled answers or one flat change of the price would,
(3) turn those into general rules, checked on market ads where possible, (4) keep what makes the 112 better, then one full run of
112 + 50. Needs the Google sign-in. Nothing from the 50 may be used.

#### First 21 of the 112 checked (13 Dec 2026, no AI appraiser; data/version_test/hand_facts/signal.py)

The typed facts explain misses here: mean 12.5 -> 9.7%, within 5/10/20% 4/8/19 -> 8/13/19 of 21. Larger misses (13) 17.1 -> 12.5, the
8 good ones 5.1 -> 5.2. Against shuffled answers: renovation 0.9%, building quality 3.3%, age 0.2% by chance (not corrected for trying six
answers). Where the user rates the renovation lower than our photos (9 flats) we price 11.1% too high, elsewhere 3.9% too low: the lead
to follow is the photo check calling ordinary renovations "modern". Spot: better -13.7 (3 flats), usual +7.7, worse +8.4, 12% by chance:
needs more answers. Light, view, layout: nothing so far.
apt_056: "Modern" taken back to white frame (the ad says green frame). Its Lisi location, apt_120's attic and apt_104's penthouse were
already priced that way. User asked to go on to 36, quickest fields first.

#### "Rate renovations like the user" tested on all 112: NOT built (13 Dec 2026, data/version_test/learned_112/strict.py)

The strict re-reading saved earlier (data/photo_grades_subjects.json) agrees with the user on 9 of 14 flats, ours on 5. With it, 24 flats go from
modern to ordinary. No AI appraiser, one frozen market, within 5/10/20% and mean miss: today 50/78/97, 7.04; ordinary at -50 $/m2
50/78/98, 6.88; at -100 52/75/98, 6.81; every level re-read 51/75/98, 6.84. Nothing beyond noise, within 10% falls.
**The signal in the first 21 came from how the page picks flats:** it starts with our larger misses, 16 of 23 of them priced too high, so any
answer that lowers a price looked right. Of the 24 flats, the 5 the user had filled in lean +21.5%, the 19 others +0.4%: there is nothing to
correct, and lowering those 19 makes them worse (7.0 -> 7.3). The chance test in signal.py cannot see this. Any rule from these forms
must be checked on flats that were not picked for their miss.

### All 60 set-aside flats run live (the user's go, 13 Dec 2026, run 2026-12-13_1646_holdout). Program unchanged. Totals only, no miss looked at

| | flats | within 3 / 5 / 10 / 20% | median | mean |
|---|---|---|---|---|
| all 60 | 60 | 22 / 32 / 58 / 82% | 7.9 | 12.1 |
| the 50 now | 50 | 26 / 36 / 60 / 82% | 7.8 | 11.9 |
| the 50 at 03:59 | 50 | 28 / 38 / 58 / 82% | 8.5 | 12.0 |
| 10 new (apt_171-180) | 10 | 0 / 10 / 50 / 80% | 9.7 | 13.0 |
| the 112 | 112 | 33 / 52 / 79 / 99% | 4.9 | 6.5 |
Same flat in both runs: median change 0.8 points, never over 5. Five of the 10 new ones are weak (`holdout_weak`): mean 17.3 against 8.7.

### Suggestions from the appraisal research (13 Dec 2026, asked for by the user). Nothing built yet

RULE (the user, 13 Dec 2026): test ideas on the 112, not on the 31,000 myhome.ge ads.
Where the 112 miss (data/version_test/ideas_112/where.py; the ask is used only to diagnose):
- "modern" renovation, 45 flats: 40% within 5%, mean miss 7.8, against 5.6 for the other 67 (4% chance of luck). All 45 carry one label.
- (WRONG READING, see "The shared mistake in the 17": the 5% taken off the asking price made this pattern.)
- Of the 54 misses over 5%: in 17 the bank is near the seller's price and only we are far off (mean 13.7; 14 of 17 too high; 12 of
  17 "modern"); in 10 we are near the seller and the bank is far from both; 17 in between; 10 all apart.
- If those 17 became as accurate as the other 95: 61 / 86 / 100% within 5 / 10 / 20% (today 52 / 79 / 99). That is the most this group can give.
- The 17: [apt_077](https://www.myhome.ge/en/pr/25241541/) +46.6, [apt_038](https://www.myhome.ge/udzravi-qoneba/iyideba-1-otaxiani-dzveli-ashenebuli-bina-vakeshi-26851909/) +20.0, [apt_093](https://www.myhome.ge/en/pr/26369133/) +18.8, [apt_031](https://www.myhome.ge/udzravi-qoneba/iyideba-4-otaxiani-axali-ashenebuli-bina-dighmis-masivshi-26867291/) -18.4, [apt_106](https://www.myhome.ge/en/pr/26714679/) +16.3, [apt_118](https://www.myhome.ge/en/pr/26713897/) +16.3, [apt_090](https://www.myhome.ge/en/pr/26866716/) +13.4, [apt_033](https://www.myhome.ge/udzravi-qoneba/iyideba-5-otaxiani-dzveli-ashenebuli-bina-temqaze-26862461/) +12.9, [apt_017](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-vazisubanshi-26939404/) +11.0, [apt_070](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-axali-ashenebuli-bina-muxianshi-26691065/) +10.7, [apt_039](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-axali-ashenebuli-bina-did-dighomshi-26853250/) +8.9, [apt_042](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-nutsubidzis-ferdobze-26759778/) +8.5, [apt_069](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-axali-ashenebuli-bina-chughuretshi-26358622/) -7.3, [apt_012](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-didubeshi-26156351/) +7.0, [apt_075](https://www.myhome.ge/en/pr/24875227/) -6.5, [apt_098](https://www.myhome.ge/en/pr/26572056/) +5.6, [apt_022](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-vashlijvarshi-26083148/) +5.2.
Suggested, in order:
1. Compare the renovation side by side with the comparables' photos, same room with same room (better / same / worse), instead of one label.
   Study (arxiv 1707.05489, table 2): photos judged by comparison took the typical miss from 8.0% to 5.8% (1,000 US houses). JERER 2023
   (10.1108/JERER-11-2022-0036): pairwise-judged bathrooms, only a small gain. Our earlier photo tries failed: strict labels, "tasteless" label, AI
   appraiser with 3 small photos per flat. None judged room against room.
2. (Dropped: more bank appraisal reports. The user, 13 Dec 2026: we do not have them and will not have them. NEVER suggest or ask for them.)
3. The registry extract from the owner (13 GEL): the bank's appraiser works from the registered area (order 84/04, art. 4). Cannot be tested on the 112
   without extracts.
Tried the same day, no gain, do not retest: a model learned from 21,154 ads (data/version_test/ideas_112/learn.py), alone 39 / 62 / 90%; mixed in at 15%
54 / 81 / 98%, at 25% 47 / 79 / 98%; ad text adds nothing. More signs of confidence (agreement of methods, spread): they do not separate good from bad
quotes (agree.py). High confidence today: 30 flats, 53% within 5%, 90% within 10%. Streets with few ads (32 flats) miss 6.6 against 6.4: more ads would not help.

#### Suggestion 1 tested on the 112: NOT built (13 Dec 2026, data/version_test/room_by_room)

Gemini Flash saw each finished flat's photos next to up to 10 comparables' (same room with same room, blind to which is ours, to prices and
labels): 84 flats, 834 pairs, 13 min, 14M input tokens. The answers are steady (asked the other way round: 33 of 40 the same, none opposite) and
real (one step better = +5.9% of the asking price), but they do not bring us nearer to the bank. Rule written before the run:
| | within 5 / 10 / 20% | median | mean |
|---|---|---|---|
| today | 52 / 79 / 99% | 4.9 | 6.48 |
| side by side | 50 / 79 / 98% | 5.0 | 6.63 |
| a quarter of its move | 53 / 79 / 98% | 4.9 | 6.47 |
The 45 "modern" flats: mean 7.79 -> 7.74. Kitchen and bathroom only, furniture, clear photos only, big moves only, priced straight from the 10
compared flats: none better (more.py). The 17 flats only we miss: 13.8 -> 12.8 on the 16 compared. So the renovation label is not why we miss:
do not retest photo judging. Next ideas must use only what we have.

### Appraised the way a Livo appraiser does it: the 112 and the 50 (asked for by the user, 13 Dec 2026). Not built

data/version_test/livo_style (appraise.py, score.py, totals.txt). The AI sees the flat's photos and the 12 nearest ads with photos, rejects bad ads, keeps 3,
adjusts each (at most 15% each, 30% in all), weighs them; -5% bargaining. Instructions written on six of the 112 and not tuned. The 50: totals only.
| within 5 / 10 / 20%, median, mean | 112 (111 priced) | 50 |
|---|---|---|
| program today | 51 / 79 / 99%, 4.9, 6.5 | 36 / 60 / 82%, 7.8, 11.9 |
| Livo-style | 26 / 57 / 89%, 7.8, 10.1 | 32 / 62 / 88%, 8.0, 11.3 |
Reading: an untuned method scores about the same on both groups, so the 50 are not much harder; our lead on the 112 (mean -3.6, 95% -5.2 to -2.1) is gone on
the 50 (+0.6, -3.3 to +4.4). Most likely our rules fit the 112 more than they fit new flats. The 112 score overstates us. Mixing the two must NOT be chosen from the
50; on the 112 a 25% mix is worse (mean 6.8).

### Which pricing rules rest on only a few flats (asked for by the user, 13 Dec 2026): reviews/rule_check.md. Nothing changed

26 rules switched off one by one on the 112. 19 of them move 8 flats or fewer, 37 flats in all; those 37 miss by 4.8% on average, the other 75 by 7.3%.
Without all 19: 43 / 67 / 94% within 5 / 10 / 20%, mean 8.7. Most of the 19 are measured on market ads; 10 are not, or only weakly. Only one does not
help the 112: the extra x0.95 for a top floor without a lift (6 flats, closer on 2, farther on 4; never measured). Left in: a difference of one flat.

#### The ten weakly backed rules taken out and run live on both groups (the user, 13 Dec 2026): WORSE, the rules stay

GitHub branches: `current-version` (the program as it is, notes, test scripts) and `without-weak-rules` (the ten out; not merged). Runs of that branch:
2026-12-13_1842_holdout (the 50) and 2026-12-13_1849 (the 112): do NOT take them for runs of the current program. Same saved market as before. The 50: totals only.
| within 5 / 10 / 20%, median, mean | the 50 | the 112 |
|---|---|---|
| current | 36 / 60 / 82%, 7.8, 11.9 | 52 / 79 / 99%, 4.9, 6.5 |
| without the ten | 28 / 58 / 82%, 8.8, 12.7 | 45 / 73 / 97%, 5.6, 7.5 |
Flats the ten touch: 9 of the 50, mean miss 8.6 -> 12.3 without them; 21 of the 112, 4.3 -> 9.8. The other flats do not move (12.6 -> 12.8, 7.0 -> 7.0). So the
rare rules hold on flats they were not made from; they are not why the 50 miss more. (data/version_test/rule_check/branch.py)

### The shared mistake in the 17: there is none (asked for by the user, 13 Dec 2026). Nothing built

data/version_test/shared_17 (the 112 only; the ask only to diagnose). **The pattern was made by my yardstick:** where.py took 5% off the asking price, but the
median bank figure here EQUALS the asking price. Without the 5%: 18 flats, 7 too high and 11 too low, 8 "modern" (the 112: 45 of 112). Only 6 of the old 17 are in it.
And "the bank is near the seller" says nothing about us: true for 59% of the misses and 66% of the good ones. Do not use that split again.
- 55 facts known before pricing (ad age, size, floor, rooms, baths, year, class, photos, street, spread and kind of its ads, words in the text): none goes
  with too high / too low, or with the size of the miss, more than luck gives after 55 tries (screen.py).
- All our corrections together: no link with the miss (+0.00); made 10% or 20% weaker or stronger, all worse (last.py).
- Ads in the same building (same street, floors, type; 3+ ads, 53 flats), re-tested on today's prices: 52/79/99 -> 43/74/97%, mean 6.5 -> 7.3. Third time no (building.py).
- Where we and the Livo-style appraisal disagree we do not miss more; mixing it in at 10-30%: mean 6.46-6.86 (livo_flag.py).
- For scale: our price is within 5/10/20% of the bank on 52/79/99% (mean 6.5), the seller's own asking price on 48/77/95% (mean 6.7).
The fair 18: [apt_005](https://www.myhome.ge/udzravi-qoneba/iyideba-5-otaxiani-axali-ashenebuli-bina-did-dighomshi-26823123/), [apt_019](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-varketilshi-26939389/), [apt_023](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-axali-ashenebuli-bina-ortachalashi-26892941/), [apt_033](https://www.myhome.ge/udzravi-qoneba/iyideba-5-otaxiani-dzveli-ashenebuli-bina-temqaze-26862461/), [apt_034](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-didubeshi-26861806/), [apt_048](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-did-dighomshi-26927265/), [apt_045](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-axali-ashenebuli-bina-saburtaloze-26927825/), [apt_054](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-saburtaloze-26384859/), [apt_065](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-did-dighomshi-26818621/), [apt_069](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-axali-ashenebuli-bina-chughuretshi-26358622/), [apt_084](https://www.myhome.ge/en/pr/26886842/), [apt_093](https://www.myhome.ge/en/pr/26369133/), [apt_090](https://www.myhome.ge/en/pr/26866716/), [apt_102](https://www.myhome.ge/en/pr/25507164/), [apt_104](https://www.myhome.ge/en/pr/25837780/), [apt_108](https://www.myhome.ge/en/pr/26810364/), [apt_106](https://www.myhome.ge/en/pr/26714679/), [apt_118](https://www.myhome.ge/en/pr/26713897/).

### What three other AIs (Gemini, ChatGPT, Opus) said about the 16 too-high flats, checked on all 112 (13 Dec 2026). Nothing built

data/too_high_16.json is the file they saw (only the 16). data/version_test/three_ais: checklist.py (Gemini looks at all 112 blind, 1.4M tokens), test.py (24 patterns), fix.py, two_ais.py.
- **Real but small: the finish behind "modern".** Of the 45 "modern" flats the blind look calls 4 cheap (we are +11.1% off), 18 ordinary (+3.5), 23 good (-0.9). Priced one
  level down (-$100/m2), cheap/ordinary AND something unfinished (11 flats): 52/79/99 -> 54/80/99%, mean 6.48 -> 6.24, closer 8, farther 3. All 22 cheap/ordinary: 51/79/99, 6.33.
  The combination was picked after seeing the results: check it on a second blind reading before building.
- **True, one flat:** [apt_044](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-saburtaloze-26627126/) has 29.45 m2 of basement in its 93.59 m2, priced as living space. Two others mention one: apt_066 (priced as a half-basement, 0% off) and apt_113 (10 m2 of storage, already -11%).
- Not true of the program: the renovation level comes from our photo check, not the seller's tag (only [apt_041](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-vakeshi-26656681/) of the 16 fell back on the tag); [apt_106](https://www.myhome.ge/en/pr/26714679/) was priced from Vashlijvari
  and [apt_006](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-lisze-26210765/) from Nutsubidze plateau; "comfort" adds nothing (x1.00); attic x0.85, duplex x0.92, first floors and the -6% off asking prices are already in.
- As common or nearly in the flats we price well, no gain when corrected: surroundings, mass housing, wear, missing photos, agents, big flats, few ads, edited photos.

**Two AIs together (two_ais.py, the 111 flats both priced).** The program's appraiser (text) 37/68/95%, mean 8.3; the Livo-style one (photos) 26/57/89%, 10.1; the middle of the two
41/72/95%, 7.7; a judge who ALWAYS picks the better of the two 51/81/98%, 6.1; the program today 51/79/99%, 6.5. Both are too high on 13 of the 16.

### A second AI as photo inspector, tested on the 112 (asked for by the user, 13 Dec 2026): the inspector PASSES, the discussion FAILS. The inspector is IN THE PROGRAM (next section)

data/version_test/inspector (inspector.py holds the rules, fixed before the run; score.py; live_*.jsonl). Gemini Pro (gemini-3.1-pro-preview) saw only the photos of each of the 112,
no price, text or label: 110 calls, 1.4M tokens, 5 min. Flats within 5 / 10 / 20%:
| | all 112 | mean miss | labels changed |
|---|---|---|---|
| today | 58 / 89 / 111 | 6.48 | |
| **A. we say modern, the inspector sees a cheap or ordinary finish AND something unfinished -> standard** | 62 / 90 / 111 | 6.12 | 11: 9 closer, 2 farther |
| B. inspector and our AI discuss each differing label | 56 / 87 / 111 | 6.64 | 12 discussed, 6 changed: 1 closer, 5 farther |
A without apt_077: 6.12 -> 5.75; 3,000 random sets of 11 modern flats never did as well. Full program live on the 11, old label against new: 0 / 7 / 11 -> 5 / 7 / 11, mean 10.8 -> 6.7,
9 closer, 2 farther. The 11: [apt_005](https://www.myhome.ge/udzravi-qoneba/iyideba-5-otaxiani-axali-ashenebuli-bina-did-dighomshi-26823123/), [apt_034](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-didubeshi-26861806/), [apt_042](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-nutsubidzis-ferdobze-26759778/), [apt_044](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-saburtaloze-26627126/), [apt_062](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-gldanshi-26856441/), [apt_070](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-axali-ashenebuli-bina-muxianshi-26691065/), [apt_080](https://www.myhome.ge/en/pr/26683115/), [apt_093](https://www.myhome.ge/en/pr/26369133/), [apt_098](https://www.myhome.ge/en/pr/26572056/), [apt_118](https://www.myhome.ge/en/pr/26713897/), [apt_120](https://www.myhome.ge/en/pr/23794481/).
Weak points: the pattern was first seen on these same 112; the two looks (three_ais/checklist.py by Flash, this one by Pro) both name 5 of their 11, so one look is not steady: take
several looks and a majority. The level alone does not work (the inspector's own level on 12 flats: 4 closer, 8 farther): only finish + unfinished does.

### The photo inspector is in the program (the user's go, 13 Dec 2026, evening)

photos.subject_finish (3 looks by gemini-3.1-pro-preview, photos only) + photos.inspected_level: a flat our photo check calls **modern** is priced as standard when at least 2 looks see a
cheap/ordinary finish AND something unfinished. Only modern flats are looked at. Used in scripts/blind_test.py (INSPECT_FINISH; answers kept in data/photo_finish_subjects.json) and in
tools.read_listing; not in the web form, where the person picks the level. The program before it: data/version_test/inspector/src_before. 84 tests pass.
Full runs: 2026-12-13_1948 (the 112, **the current program's run**) and 2026-12-13_1958_holdout (the 50, the user's go; totals only). Flats within 5 / 10 / 20%, mean miss:
| | the 112 | mean | the 50 | mean |
|---|---|---|---|---|
| before (saved runs) | 58 / 89 / 111 | 6.48 | 18 / 30 / 41 | 11.89 |
| **now** | **62 / 91 / 111** (55/81/99%) | **6.27** | **19 / 33 / 41** (38/66/82%) | **11.29** |
| the inspector's own part | 60 / 92 / 111 -> 62 / 91 / 111 | 6.45 -> 6.27 | 18 / 30 / 41 -> 19 / 32 / 41 | 11.89 -> 11.53 |
It lowered 8 of the 45 modern flats of the 112 (5 closer, 3 farther) and 3 of the 25 of the 50 (3 closer). Own part on the 112: the 8 flats priced again with it off (control.py); on the 50:
the saved run with only the lowered flats replaced. The rest is run-to-run drift. Smaller than the one-look trial (mean 6.12): 6 of the trial's 11 flats were not confirmed by the three looks.
**Google's spending limit (Vertex project) was hit during the last control run, 20:05-20:07:** "Spend cap breached" on 7 calls for flats; minutes later Google answered again. The two full runs were complete before that, with no failed call.

### The 20 flats missed by 10-20% after the inspector, and more patterns tried (asked for by the user, 13 Dec 2026, night). Nothing built

data/version_test/misses_10_20 (run 2026-12-13_1948, the 112 only): 11 too high, 9 too low; plus apt_077 +46.6%. Over 10% now 21 (24 before the inspector).
What the groups have more of (too high / too low / the other 91): building from 2020 or later 1 of 11 / 6 of 9 / 30; old (Soviet) building 4 / 0 / 20; new building whose age the photos do not
show 3 / 0 / 6; up to 22 m2 per room 0 / 4 / 20; fewer than 15 similar ads 3 / 1 / 2. Each corrected fairly (fitted without the flat itself), none improves the 112 (62 / 91 / 111, 6.27):
- building age, +-1 to 4%: 59 / 90 / 111, 6.41; random groups do as well 24% of the time (age.py, newness.py). m2 per room: 55 / 90 / 110, 6.32 (rooms.py; link -0.17 today, but +-0 on older runs).
- 3,132 single facts and pairs of facts: the strongest link is 3.69, luck alone gives 3.52 typically and 4.22 one time in 20 (pairs.py).
- Do neighbours miss alike (same neighbourhood, street, renovation, the 3-20 most similar flats)? No, correcting by them is worse (near.py).
- Renovation steps as a share of the area's price instead of fixed dollars: worse (old_reno.py). Repeated ads of one flat among the similar ads: 9%, counting once changes nothing (dup.py).
- Which bank: TBC 4.5 points above Bank of Georgia (15 and 19 flats, 11% by luck); the two ads that name both have TBC 2-3% higher. Correcting by bank: no gain (banks.py).
- If the misses were plain scatter, 16 flats would be over 10% and 3 over 15%; real 21 and 10. So the ten over 15% (apt_077, 038, 068, 120, 106, 095 high; 031, 108, 013, 056 low) have causes of their own, not one shared cause.

**data/too_high_12.json** (the user, 13 Dec 2026, night): the 12 flats still 10%+ too high after the inspector, in exactly the form of data/too_high_16.json (same visual descriptions, new prices and AI
evaluation; made by data/version_test/misses_10_20/make_json.py, which rebuilds the older file field for field). Holds bank values: never publish. apt_118, 006, 044 and 017 left the list.
Traced one by one (wrong.py): on apt_077, 038 and 068 no similar ad, adjusted, is as low as the bank; apt_038: its closest ads are near the bank, the AI took them (+7.5%), the middle of all 20 did not (+25%);
apt_033: 4 ads, none over 150 m2 for a 220 m2 flat; apt_041: no inside photos.
Finished flats priced from unfinished ads (frames.py): not the cause. Adjusted frames come out 1.0% above finished ads; only finished ads: within 5% 62 -> 53-58, mean 6.27 -> 6.57-6.64; a smaller or
larger add-on (+-50 to 150 $/m2): mean 6.41-7.35. Do not retest.

### Three AI reports (Gemini, ChatGPT, Opus) on data/too_high_12.json, checked and tested on the 112 (asked for by the user, 13 Dec 2026, night). Nothing built

data/version_test/three_reports (claims.py, fixes.py, closer.py; run 2026-12-13_1948, prices before rounding: 58 / 90 / 110, mean 6.29; the 12 too high 17.5, the 91 good ones 4.1, the 9 too low 13.7).
- **"The fixed 75/25 blend holds back an AI that is right" (all three): true on the 12, false on the 112.** Where the AI is 10%+ below our rules (20 flats) it is nearer the bank on 4, the rules on 16; 5%+ below
  (42): 11 against 31. AI weight 0 / 15 / 20 / 25 / 30 / 35 / 50 / 75 / 100%: mean 6.82 / 6.43 / 6.32 / **6.29** / 6.30 / 6.35 / 6.66 / 7.47 / 8.60. More AI only when it is lower, when they disagree, when the finish is
  cheap or dated, or on low confidence: all worse (6.61-7.22).
- **"Asking prices need a bigger cut" (all three):** -6% is already taken after the AI. -8 / -10 / -12 / -15%: mean 6.61 / 7.46 / 8.58 / 10.72. On the 112 the middle seller asks exactly the bank's figure; 7 ask 12%+ more.
- "The AI cuts only 2-4% for an attic, a first floor, a duplex": the file does not show that its ads already carry our own adjustments (attic x0.85, floor, size, renovation) and the AI adds to them. Another -5 / -10%: first floors
  6.50 / 6.98, attic or duplex 6.26 / 6.32 (6 flats), over 140 m2 6.43 / 6.67.
- Low confidence -3 / -5 / -10%: 6.52 / 6.86 / 8.09; the lower quarter of the ads: 7.45. Edited photos -5%: 6.42 (those 5 flats come out too LOW). Building not identified -5%: 6.46.
- Not true: the rules use the seller's renovation tag, the old address of apt_106 or the old area of apt_070 (all corrected before pricing); repeated ads are not merged (they are).
- Weak lead: under 15 similar ads (6 flats) we are +7.3% too high; -5% gives 6.15, but with the cut found fairly it is 6.36: too few flats.

**data/all_112_flats.json** (the user, 13 Dec 2026, night: "give other AIs all 112 and let them figure out"): all 112 with room-by-room photo descriptions written blind by one AI (Gemini Flash, 112 calls), every cut we
make (the listed factors rebuild 7,410 adjusted ads exactly), prices, the AI's evaluation and instructions (look for patterns in the 75 "find" flats, check on the 37 "check" flats; what was already tested). Made by
data/version_test/all_112_file (describe.py, build.py). Holds bank values: never publish. The seller's price is left out. When reports come back: check their claims, then test each rule on the 112.
Two flats have a valuation paper among their photos (apt_002, apt_004); the bank's figure is nowhere in what our photo checks or the AI appraiser wrote, for any of the 112.

**Two AI reports on data/all_112_flats.json checked (13 Dec 2026, night; data/version_test/two_reports_112: claims.py, luck.py, lead.py, repeat.py, where.py).** Nothing goes into the program.
- *ChatGPT:* numbers right; no rule to add (class unclear, old renovated, low confidence, low level +2.25%: it rejected all four itself). Its "look at the single ads" idea: every ad, cut and weight is already
  saved. On the 21 big misses the bank's figure lies in the outer quarter of the flat's own adjusted ads on 18 (outside all of them on 5); on the good ones in the middle half on 77 of 91. Our cuts move the ads as
  much on good flats (10%) as on the misses (11% / 15%), so no single step stands out.
- *Opus:* one rule (lived-in -1.5%, few old-condition ads +1.5%, ad over 450 characters +1.5%): 6.27 -> 6.02, within 5% 62 -> 66; reproduced exactly. It does not hold:
  (a) the same search on shuffled misses finds a gain of 0.25 in 15% / 50% / 80% / 100% of tries with 20 / 50 / 100 / 300 ideas; rules found on 4/5 of the flats gain -0.04 on the other 1/5;
  (b) "lived-in" is chance wording: two more looks by the same AI repeat it on 20 and 22 of 31 flats; alone 6.20 -> 6.27 / 6.26, with 2 of 3 looks agreeing 6.28 (today 6.27);
  (c) with the size found on other flats: few old ads 6.26, long ad 6.20, all three 6.26. An ad's length is not a fact about the flat, and an owner who uploads a flat has no ad.
- For any new idea from an AI: shuffle test and a second photo reading first. Don't retest these three signals on the same 112.

- Also checked: averaging the AI appraiser's level over the last 2 / 3 / 4 full runs: mean miss 6.32 / 6.27 / 6.27 against 6.27, within 5% 61 / 63 / 61 against 62. No gain, and no better with a bigger AI weight.

**The real neighbourhood instead of the official one (the user's idea, 13 Dec 2026, night; data/version_test/real_place). Tested on the 112, no gain, nothing in the program.**
The user: official borders are often wrong (apt_106, Marshal Gelovani 2 "Saburtalo", stands by Vashlijvari). True: on 85 streets (4,355 ads) the ads' own texts mostly name another neighbourhood (Permtserta:
filed Nutsubidze plateau, sellers say Lisi). Made: words.py (what sellers call each street, mentions.json), judge.py (Gemini Pro names the real neighbourhood of 1,065 streets from the name, the open map, the streets
around and the sellers' words: 137 moved, 5,217 ads; real.json), flats.py (each of the 112 on its own by house number and ad text, two looks agree on 109), OpenStreetMap house numbers (44,307). No map pins used.
All versions offline with the same code (scripts/replay.py ads, street table rebuilt, saved AI level 25%), mean miss, within 5/10/20%:
- official as priced today 6.24, 61/89/111; streets re-filed (high / medium sure) 6.47 / 6.48, 57/87 and 56/86; flats placed one by one 6.39, 59/88; both together 6.45 / 6.46, 56/88 and 55/87;
- 34 flats near a border, ads of both neighbourhoods 6.79 (apt_106 +15 -> +33, apt_077 +47 -> +60); ads from all streets within 0.5 / 0.8 / 1.2 / 1.8 km (87 flats) 8.9 to 10.7 against 6.9.
Why: only 4 of the 112 stand elsewhere than where we price them (apt_003, 043, 092, 103) and those were already within 4%; 4 others were already corrected from the ad text (apt_006, 056, 096, 100) and apt_106 is
priced in Vashlijvari since 11 Dec (+61 -> about +17). Of the 21 big misses none is clearly in the wrong neighbourhood (apt_120: one look says Vedzisi, the other Saburtalo). The street factor already catches part of a wrong filing.

**View, light and main rooms without a window (the user's idea, same night; data/version_test/view_light, two looks by Gemini Flash, only what both agree on). No gain, nothing in the program.** Today 6.27:
open or outstanding view (45 flats) +2/+3/+5% 6.23/6.23/6.31, size found on other flats 6.40; outstanding only (10) worse at any plus; very light (26) 6.29/6.35/6.52; large windows (67) +2% 6.21, found fairly 6.31;
dark (3 flats, too few) -3% 6.19, -5% 6.17; bedroom or living room without a window (9) -2/-3/-5% 6.32/6.34/6.43 (we price them 2.4% too LOW, so a minus makes it worse).
- Then the user: drop the street adjustment and use the real neighbourhood instead? (nostreet.py, the 112, offline, AI level as saved) No. Mean miss at street weight 0 / 25 / 50 (today) / 75 / 100%:
  official 6.77 / 6.49 / 6.24 / 6.27 / 6.46; flat where it really stands 6.98 / 6.67 / 6.39 / 6.39 / 6.54; flats and ads re-filed 6.89 / 6.62 / 6.45 / 6.45 / 6.61. Within 5%: 61 today, 51-53 without the street.
  The street adjustment is worth about 0.5 points in every version, and 50% is still the best weight.

**Why the 12 are too high, flat by flat (the user asked, 13 Dec 2026, night; data/version_test/real_place/why_high.py).** One renovation step lower: apt_090 +6.1, 070 +5.8, 093 +4.6, 033 -3.3, 068 +9.2, 041 +9.0 (within 10%);
054 +10.9, 095 +11.1, 106 +11.7, 120 +14.4, 038 +14.8, 077 +42.0 (not). Under 25 similar ads: 5 of the 12 (033, 038, 068, 095, 120) against 7 of the 91 good ones. apt_077, 038, 068: the bank is under every similar ad.
apt_041 has one photo, from outside.

**An AI evaluator for every finished flat (the user's idea, 13 Dec 2026, night; data/version_test/evaluator: evaluate.py with the rules fixed before the run, score.py, place.py, look_1..4.json). A LEAD, not in the program: waiting for the user's word.**
Gemini Pro sees the photos, our level and our reasons, lists weak and strong signs, then says too generous / right / too strict and where the flat stands within its level (weak end, middle, strong end). 92 finished flats, 4 looks.
- Whole levels fail: it calls 80+ of 92 "right"; both looks agree on 5 raises and 0 cuts (1 closer, 4 farther, 6.27 -> 6.42). It does not see the flats we overprice as overrated.
- **Place within the level, half a level down or up: looks 1+2 6.27 -> 6.08 (13 closer, 6 farther; 61/93/111); repeated on looks 3+4 alone 6.20 (10 closer, 7 farther; 59/91/111; random as good 8%);
  when 3 or 4 of the 4 looks agree (written before looks 3+4 came in) 6.07, 16 flats: 12 closer, 4 farther, 61/92/111, random as good 0.8%, size found on other flats 6.10.** Within 5% does not rise (62 -> 61).
  Steadier on the strong end (8 raised: 7 closer, 1 farther) than on the weak (8 lowered: 5 closer, 3 farther).
- The level readings already saved (inspector, checklist, strict grades) as a panel: no gain (24 lowered, 12 closer, 12 farther).
Building it: 4 looks per new flat by Gemini Pro, about 50,000 tokens more a flat; then a full run on the 112 decides (no gain = out).
- **The same question inside our ORIGINAL photo check (the user: "can't we just add this into the original evaluation, not add a corrector?"; original.py, score_original.py): does NOT help, not built.** Gemini Flash, the
  program's prompt and 12 photos plus weak/strong signs and the place in the level, 4 looks on the 112. One look, our level kept: 6.34 / 6.56 / 6.36 / 6.46 against 6.27; 3 of 4 looks agreeing 6.50 (16 closer, 21 farther).
  Level and place both from the new look, as it would run: 6.57 / 6.62 / 6.47 / 6.50; the longer question also changes the level itself on 12-15 of 92 flats (level alone 6.36-6.56). Flash puts 48-58 of 92 flats at an
  end of their level, the Pro evaluator with 3 of 4 looks only 16 (Flash says the same on 11-13 of those 16). The Pro evaluator with fewer looks: one look 6.17 / 6.18 / 6.19 / 6.28, 2 of 3 looks 6.00-6.15.
  Open, for the user to decide: ask it inside the second photo check we already have (the inspector, Pro, 3 looks, now only for modern flats) for every finished flat, then a full run on the 112.

### The level-place check with Flash Lite is in the program (the user's go, 13 Dec 2026, night)

photos.subject_place (gemini-3.5-flash-lite, MEDIUM thinking, 4 looks): a finished flat that 3 of 4 looks put at the weak or strong end of its renovation level, none at the other end, is priced half a step that way
(estimate.subject_renovation, Subject.renovation_place, tool parameter renovation_place). Used in scripts/blind_test.py (LEVEL_PLACE; answers in data/photo_place_subjects.json) and tools.read_listing; not in the web form.
The program before it: data/version_test/evaluator/before. Scripts: lite.py, score_lite.py, lite_repeat.py, compare.py, control.py, own_part.py, totals_50.py. 86 tests pass.
Offline on the 112 (6.27, 62/91/111 without it): looks 1-4 6.13, 63/91/111, 5 moved, 5 closer; looks 5-8 6.13, 63/91/111, 7 moved, 6 closer; any 4 of the 8 looks better than without in 70 of 70 mixes. One look alone is not enough (6.15-6.34).
Full runs, within 5 / 10 / 20% and mean miss (the 50: on the user's order, totals only):
| | the 112 | mean | the 50 | mean |
|---|---|---|---|---|
| before (2026-12-13_1948, _1958_holdout) | 62 / 91 / 111 | 6.27 | 19 / 33 / 41 | 11.29 |
| **now (2026-12-13_2345, _2357_holdout)** | 56 / 89 / 111 | 6.32 | 20 / 31 / 41 | 11.77 |
| the check's own part, same run without -> with it | 56 / 89 / 111 -> 56 / 89 / 111 | 6.43 -> 6.32 | 18 / 32 / 41 -> 20 / 31 / 41 | 11.76 -> 11.77 |
The check moved 5 of the 112 (4 closer, 1 farther). Kept for its own gain on the 112; small.
**Run-to-run swing:** the 107 flats it did not touch went 60 -> 54 within 5% with the same ads (106 of 107 the same list): the AI appraiser's answer differs a little each time, and flats just inside 5% fall out. So one run's "within 5%" is
good to about 6 flats, and 62 was partly a lucky run: judge a change by its own part (the changed flats priced with and without it), not by two runs' totals. apt_109 flips between 0.0 and about -9 because the built-on extension
is read from the research's text, which differs per run (extension True / False / True in the last three).
**No action needed, only if web search ever comes back:** research.web_search (switched off since 11 Dec 2026 at the user's word) asks for low thinking with model_copy(update={"thinking_level": "low"}), which the installed
langchain_google_genai ignores (the field is reasoning_effort). It costs nothing today because nothing calls it. Right way: get_model(thinking="low").

### Full test of all 63 locked flats (the user's order, 14 Dec 2026, 00:20). Totals only; nothing changed or chosen because of it

Run 2026-12-14_0020_holdout, current program (with the level-place check). Within 5 / 10 / 20%:
| | flats | within 5 / 10 / 20% | mean | median |
|---|---|---|---|---|
| **all locked** | 63 | 26 / 39 / 51 (41 / 62 / 81%) | 11.89 | 7.60 |
| the same 50 as before | 50 | 20 / 31 / 41 (40 / 62 / 82%) | 11.65 | 7.65 |
| the 13 added since | 13 | 6 / 8 / 10 (46 / 62 / 77%) | 12.82 | 7.30 |
| the 112 (2026-12-13_2345) | 112 | 56 / 89 / 111 (50 / 79 / 99%) | 6.32 | 5.05 |
With 63 flats "within 5%" is good to about +-12 points (30-54%). The 50 gave the same counts as three quarters of an hour earlier (20 / 31 / 41).

### Steps built too closely around the 112 (asked for by the user, 14 Dec 2026): reviews/overfit_check.md. Nothing changed, waiting for the user's word

The 112 only. 11 steps were made from one or two named flats; 7 of them move no other flat, 3 move one other each and make it worse, only the poor-build check helps others (5 of 5). Each flat priced without the steps made
from it: 56/89/111 -> 51/82/105, mean 6.32 -> 7.61: the more honest score of the 112. The broad settings all sit at their best value on the 112 (tuned on 4/5: 6.07 there, 7.13 on the fifth left out).
On the 92 flats no step was made from, only the street level is a sure gain by itself (+0.97 without it); class, poor build and the AI appraiser help together (+1.11 without them and the rest).
Suggested cut (simpler.py, version B): luxury top floor, no balcony, top floor without lift out; Soviet first floor -5.5% and new-building duplex -11% as the ads say; photo inspector and level place out.
All 112 57/89/110 6.26 -> 59/86/108 6.68; the 92 others 47/76/91 5.93 -> 50/76/91 6.01: no loss there.

#### The seven steps taken out and run live on the 63 locked flats (the user's order, 14 Dec 2026, 00:43): WORSE, the steps stay

Local branch `without-7-steps` (commit 0b25981, not pushed; worktree data/version_test/simpler_branch; run folder data/version_test/simpler_run with its own blind_results: do NOT take its run for one of the current program).
Same 63 flats, half an hour after 2026-12-14_0020_holdout. Totals only (data/version_test/overfit/totals_branch.py):
| within 5 / 10 / 20%, mean, median | the 63 | the 112 (repriced from saved ads, not a live run) |
|---|---|---|
| current | 26 / 39 / 51 (41/62/81%), 11.89, 7.60 | 57 / 89 / 110, 6.26 |
| without the seven | 21 / 36 / 50 (33/57/79%), 12.90, 8.30 | 59 / 86 / 108, 6.68 |
Mean miss +1.00 (95% +0.23 to +1.83). The 17 flats the seven can change: 13.4 -> 16.3 (5 closer, 12 farther); the other 46: 11.3 -> 11.6 (normal swing).
Second time (after the ten rules of 13 Dec) that taking rare steps out made flats they were not made from worse. "Moves only its own flat in the 112" does NOT mean a step is overfitted: the 112 hold too few such flats to show it.
Do not look for which of the seven did it on the locked flats. The overfit advice in reviews/overfit_check.md section 5 is withdrawn.

### What is unusual about the flats we miss (asked for by the user, 14 Dec 2026): reviews/unusual_flats.md. No gain, nothing added

**The 112 only; the user: "strictly ignore the 63 flats data and only make list from 112 apartments". Scripts in data/version_test/unusual load flats through only112.py, which stops at any later key.**
Gemini Pro named what is unusual on each of the 112 (2 looks, no prices, not told which are missed), grouped into 44 types, 14 with a rule.
- The 23 missed by over 10% do not have more of it: 61% have a type with no rule, the other 89 79%.
- 64 possible rules, size learned on the other flats of the type: best +0.126 on the mean, shuffled misses give 0.119 (45% of shuffles do at least as well): chance.
- The balance of pluses and minuses as one rule: look 1 -0.19 with the miss, look 2 -0.08; left-one-out 6.32 -> 6.38. No gain.
- What does differ: few similar ads. Under 25 ads 6 of 14 are missed, with more 17 of 98.
So "unusual flats we have no rule for" is NOT why we miss on the 112. Do not repeat this search.

#### Borrowing ads from other neighbourhoods for flats with few similar ads (the user's yes, 14 Dec 2026; data/version_test/borrow): no gain, nothing added

The 112 only, laid on the live run 2026-12-13_2345 (56/89/111, 6.32). Under 25 usable ads (12 flats when repriced from the saved ads): filled up to 25 with ads of the 5 neighbourhoods closest in price level, each moved to the flat's own level (its own ad and reposts left out). Fixed before any result was seen.
- **Main version: 55/89/110, 6.45 (+0.12, 95% -0.08 to +0.35); its 12 flats 9.3 -> 10.4, 3 closer, 7 farther.** All 14 other versions (10 closest, same district, whole city; up to 15/40/60/100 ads; every flat) are worse too: 6.39 to 6.96.
- More sizes from the flat's own neighbourhood (within 50% / 70% instead of 35%) for the same flats: 6.47 / 6.54.
- Why: the borrowed price is within about 5% of the one from the flat's own few ads, and where it differs it points away from the bank (right direction on 3 of 12). So few ads are NOT what causes these misses; the few ads say the same as many. Do not try again with other radii, districts or sizes.
- Found on the way, FIXED the same day on the user's word (all ads are used, confidence low, `ads_far_apart` in the result; the poor-building check still skips such old flats; 87 tests pass, 0 of the 112 prices changed; not committed): estimate() crashed ("no median for empty data") when every ad is over 35% from the middle, e.g. only two ads at $1,000 and $2,400 per m2. None of the 112 hits it.
