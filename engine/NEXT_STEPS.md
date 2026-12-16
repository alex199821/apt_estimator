# Next steps

## THREE LISTS since 15 Dec 2026 (first two, "one learning list and one locked list"; then the user split off the tuned flats: "lets separate those 112 apartments into overlearning or smthn like this list")
- **Learning 74** (new_NNN not locked: 45 older ones without new_059, + 29 from the batch of 15 Dec; never tuned on, judge ideas here), **tuned 112** (apt_001-apt_120 outside the locked list, `tuned: true`; the program was tuned on them, so they flatter it; shown apart) and **locked 133** (`holdout: true`). 9 more are set aside (repeats, outside Tbilisi, ad gone, no link; new_082 = apt_093); new_059 removed by the user 15 Dec.
- `blind_test.py --all` = learning, `--tuned` = tuned (results *_tuned.jsonl), `--holdout` = locked. Results files from before 15 Dec without a suffix mix learning and tuned flats. Backup before the split: data/version_test/two_lists/before_tuned.
- All in data/bank_valuations.json and data/apartments_blind.json (the blind file never says which list). Go by the marks, NOT by the key (some new_NNN are locked).
- data/new_66 and data/new_15 are only the old working folders now. Before the merge: data/version_test/two_lists/before. Page: data/flat_lists.html (flat_lists.py in data/version_test/categories).
- Last saved results, before the categories and the 45 m2 stop: learning 63/108/137 of 143, mean 7.46; locked 36/66/96 of 115, mean 11.79. A full learning run is now 158 flats, about $7.
- Below, "the 112", "new visible", "new hidden", "the 63/67/81 locked" are the old names.

## Holdout: 63 flats, apt_121-apt_183; apt_181-apt_183 NOT run (14 Dec 2026)

apt_121-apt_180 were run on 13 Dec 2026 (run 2026-12-13_1646_holdout), totals only.
Never change the program because of any of the 63.

Search of 13-14 Dec (midnight), at the user's word: apt_181, apt_182 (solid) and apt_183 (weak: renovation unfinished). The
holdout is now 44 solid and 19 weak. Everything else new on ss.ge and myhome.ge was a repost. Two ads reuse apt_015's text
with its valuation for other flats (my 27003762 / ss 37660700, ss 37660609): reject.
When adding a myhome.ge flat, run `scripts/fetch_page_details.py ID` before building the dataset: without it rooms, bedrooms,
building type and heating stay empty. apt_176, apt_178 and apt_179 had that gap until 14 Dec, so the 16:46 run priced them without
those facts.

Third search (13 Dec, afternoon), at the user's word: 10 more flats, apt_171-apt_180. Solid: apt_171-apt_175. Weaker
(`holdout_weak`): apt_176-apt_180. That made 42 solid and 18 weak.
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
| apt_077 Bagebi 115 m² 6/8 | +42% | A 2000s building (gas meter and pipes on the facade, Soviet blocks next door, renovation ~2013) labelled "new"; the 8-floor flats on Tskneti Hwy are brand-new complexes (Archi, Tskneti Hwy 65) asking ~$2,650/m². Older buildings there ask $1,340 (6 floors). | Building era from exterior photos (scripts/photo_era.py: 2000–2012 −9%) for the subject AND the comparables |
| apt_038 Vake 37 m² old 6/8 | +20% | Dated 1990s renovation. Comparables with a new renovation ask ~$2,850/m², dated ones ~$2,420 (one in its own building, Chavchavadze 75 at $2,287); we take off only a flat $200/m² for the renovation gap, which at Vake prices is ~$430. | Renovation gap as a share of the price level, not fixed $/m²: measure on the crawl |
| apt_026 Saburtalo 250 m² 3/10 | +18% | Very large, 2000s building and renovation; comparables 175–325 m² spread $1,160–2,280, many frames. | Era (as apt_077); few true peers at this size |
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
  against the bank's figure, as in the blind run; Vake, Abashidze, 70 m², 4/9, old, standard: $189,000, low.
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
- apt_083 −19%: the bank's figure is above the asking prices of the same 74.7 m² ground-floor flats in Archi
  Alley ($83,000–88,000), so market data cannot reach it.
- **apt_077 +42%, no cause found.** Bagebi, Tskneti highway, 115 m², 6/8, "new building", renovated. Newly built
  8-floor buildings on that road ask $2,300–2,900/m² renovated (Tskneti Hwy 65: $2,650–2,900); its own seller asks
  $1,696, the bank lower. Most likely an older building than its "new" label: gas pipes and a meter on the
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
apt_059's repost 26981205 states a Bank of Georgia valuation above its ask; the answer key has a lower figure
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

apt_042 (+20.5%), why: our level $1,971/m² comes from 94 comparables, 58 of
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
51 m² (not 53) at Pirtskhalava St 39, valued by TBC and BoG; apt_013 really 56 m², "urgent", Retro Dadiani (complex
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
Vake $2,740/m², the bank far lower. Not yet in a full run.

**apt_101 and apt_054 look like one flat entered twice**: 19 Kutateladze St, floor 15/17, 3 rooms with a walk-in
wardrobe, the same bank figure on both (95 vs 90 m²). Both come out about 20% high in run 2313.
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
15/17, same bank figure). apt_054 stays: newer ad, full description, house number. `bank_figures.REMOVED`; the full test is now
114 flats. Two more doubles confirmed from the photos, still in the test until the user decides: apt_072 = apt_114
(Temqa, 104 m2, the same bank figure on both) and apt_010 = apt_018 (Brtskinvale St, 66 m2, bank figures 1% apart).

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

**A bigger cut for first floors in old buildings (the user, 13 Dec, from apt_095: ours far above TBC's figure).** Today:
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
The seller asks 17-33% over the bank on 068, 095, 120 (diagnosis only), but under the bank on 054 and 041. apt_041 has one photo, from outside.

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
- Found on the way, FIXED the same day on the user's word (all ads are used, confidence low, `ads_far_apart` in the result; the poor-building check still skips such old flats; 87 tests pass, 0 of the 112 prices changed; on GitHub, branch current-version, bea38ed): estimate() crashed ("no median for empty data") when every ad is over 35% from the middle, e.g. only two ads at $1,000 and $2,400 per m2. None of the 112 hits it.

**On GitHub since 14 Dec 2026:** branch `current-version` (bea38ed) = this folder's program, tests and reviews. Its NEXT_STEPS.md is a cleaned copy (no lines with locked flats or bank values): never push this file as it is. `main` there is older; `without-7-steps` is on this Mac only.

#### No AI in the price, a script picks the similar ads by yes/no rules (the user's idea, 14 Dec 2026; data/version_test/script_only): no gain, nothing added

The 112 only, repriced from the saved ads. Today 57/89/110, 6.26. AI appraiser (25%) off: 60/87/111, 6.56. Script picks (same street, same-class street, renovation class, size within 15%, height within 2 floors, floor kind, building class): the 1 / 3 / 5 / 8 / 12 / 20 / 30 most similar ads 13.47 / 9.52 / 7.85 / 7.69 / 7.34 / 7.21 / 6.89;
only ads with at least 3 to 6 yes (loosened when under 3, 5 or 8 ads) 6.83 to 8.46. The fewer ads, the worse: single ads' asks are too noisy. The AI deciding alone: 8.63.

#### The user's two ideas, 14 Dec 2026: run it 3 times and average; a second AI with more data corrects the price. Neither helps, nothing added

**1. Average of repeated full runs (data/version_test/three_times; every photo check asked again; the 63 on the user's order, totals only; stopped after two runs).** On the 62 priced in both: saved run 26/39/50, 11.81; run 1 19/35/52, 12.19; run 2 21/36/48, 12.23; their average 20/34/50, 12.13: -0.08 against one run (95% -0.23 to 0.00), a third could add about -0.03.
The price changes by 0.9% typically (32 of 62 within 1%, 9 over 5%); both runs miss on the same side on 58 of 62, and 24 of the 27 big misses come back. The misses are not chance.
So with fresh photo checks the 63 score 31-34% within 5%; the 41% of 2026-12-14_0020_holdout was on the lucky side.

**2. A second AI (Gemini Pro) corrects the final price (data/version_test/second_ai; not in the program; delete the folder to undo).** It saw photos, text, all our working, 12 closest ads, street prices and the 12 most similar of the other 174 flats with the bank's value (the 63's values used as examples on the user's word).
| within 5/10/20%, mean | the 112 | the 63 |
|---|---|---|
| today | 56/89/111, 6.33 | 26/39/51, 11.89 |
| mean of 2 looks | 38/65/108, 8.85 | 22/36/52, 11.50 (95% of the change -2.3 to +1.3) |
| half of it | 45/85/110, 7.09 | 30/37/54, 10.98 |
The two looks agree with each other (+0.77) but not with the bank (+0.16): it moves 87 of the 112, 66 down, the right way 48% of the time. The best share on the 112 is 0. The similar flats' gaps without an AI: 6.76, half 6.48. Do not pick "half" from the 63.
With the third look (the fixed main version, mean of 3): the 112 36/67/107, 8.83 (+2.51, 95% +1.25 to +3.74; shuffled corrections do as well 24% of the time); the 63 20/37/51, 11.51 (-0.39, 95% -2.25 to +1.41). FAILS the rule fixed before the run. Share found on the other flats: 0. Not added. 525 calls, 6.4M tokens in, 1.2M out.

#### Steadier renovation level, 14 Dec 2026: asked 3 times, and yes/no questions. Neither helps

**Nothing was broken** between the 41% run and the two fresh runs (data/version_test/broke): old and new code give the same price on all 175; a normal live run on the 112 (2026-12-14_0208) gives 58/89/111, 6.29, against 56/89/111, 6.32.

**1. The level asked 3 times, majority, and an in-between price when the looks differ** (photos.LEVEL_VOTES = 3, photos.subject_level, split_votes, Subject.renovation_votes; REMOVED from the program the same day at the user's word, no gain; its code is kept in data/version_test/level_3x/with_3_times).
**2. 24 yes/no questions, 3 looks, a script sets the level** (local branch `yes-no-photos`, photo_checks.py, commit 11e7261, not pushed; run folder data/version_test/yesno_run; scripts and answers in data/version_test/yesno).
The 63 on the user's order, totals only, the 62 priced in all runs; every other photo answer is the saved one:
| within 5/10/20%, mean | |
|---|---|
| the 41% run | 26/39/50, 11.81 |
| level asked 3 times | 23/38/49, 12.31 (+0.51, 95% -0.17 to +1.20) |
| yes/no questions | 22/35/48, 12.76 (+0.95, 95% +0.11 to +1.88) |
| fresh runs 1, 2 (every photo check asked again) | 19/35/52, 12.19; 21/36/48, 12.23 |
The level was NOT the shaky part, as was thought: the 3 looks agree on 61 of 63; from run to run the single look differs on about 4 of 63 and 4 of the 112.
Yes/no on the 112 (offline): 6.22 with cut-offs picked on the same flats, 6.52 picked on other flats, today 6.26. One look against another changes the level on 9-12 of the 112: less steady than the direct question. The test of the level asked 3 times was stopped on the 112 (look 1 complete, look 2 on 60).
Traps: the package is installed from the main folder, so a branch's copy needs PYTHONPATH=<copy>/src (else the main program is tested); b.RESULTS must lie inside the run folder's own parent; a run whose level differs from the saved one overwrites data/photo_place_subjects.json, so point SUBJECT_PLACES and SUBJECT_FINISH elsewhere.
Both the 3-times check and its code are out of the main program (14 Dec 2026): src, scripts and tests equal GitHub's `current-version` again (bank_figures.py apart), 87 tests pass, 0 of 175 prices changed.
**Are the bank figures of the 112 themselves inexact? (data/version_test/bank_figures_112/look.py) Not the cause.** Rounding could move them 0.6% typically; 103 of 112 quotes name a bank, the 9 that do not are missed no more (5.6 against 6.4).

### The 63 again, and old ads with a bank valuation (the user's idea, 14 Dec 2026, night)

**The 63 again with the program as on GitHub** (data/version_test/again_63, saved photo answers, totals only): 26/40/51, mean 11.90 (the 41% run: 26/39/51, 11.89). Typical price change 0.0%, 47 within 1%, 2 over 5%.

**Ads of January-June 2026 (data/version_test/old_ads). A LEAD: ss.ge still serves its own EXPIRED ads.** Waiting for the user's word on the big read.
- https://home.ss.ge/ka/udzravi-qoneba/<number> opens by number alone (data in __NEXT_DATA__, pageProps.applicationData): description, address, floor, m2, rooms, state, photos, orderDate, endDate, status "Expired". The price is hidden. robots.txt forbids only /user.
- Numbers: 34.0M = 17 Dec 2025, 34.5M = 13 Feb, 35.0M = 30 Mar, 35.5M = about end of June: some 1.4M numbers. 200 random ones: 165 open, 35 Tbilisi flats for sale (17.5%).
- Yield (known.py): 1,317 numbers known from the archives to be flats for sale, 853 open, 670 in Tbilisi; a bank valuation with a figure in 3-4 (about 0.5%), 2 of the 7 mentions may be flats we have. Speed 2.5 a second at 3 readers, about 20 KB each.
- myhome.ge: expired ads are gone (24 of 24 empty). Google's cache no longer exists. Wayback Machine: about 1,500 ss.ge flats for sale and 2,234 myhome pages, 7 a minute: too slow, not worth it. Common Crawl's index was down (504).
- Growth: Geostat's price index for new dwellings in Tbilisi +1.8% (Q1), +0.9% (Q2), +1.5% (Q3 2026, 5.9% on the year). Not rents: those FELL about 3%. Check lari or dollars before using it.
**The word filter (the user's idea, 14 Dec 2026): works, but only on LIVE ads.** ss.ge: https://home.ss.ge/ka/udzravi-qoneba/l/bina/iyideba?cityIdList=95&searchString=<word>; myhome.ge: the `q` parameter. Expired ads are never in the search (showDeleted is ignored), so January-June
can only be read by ad number. Read whole on 14 Dec (data/version_test/old_ads: collect.py, slices.py, strict.py): flats whose bank figure is stated ss.ge 119 (99 ours), myhome.ge 76 (70 ours); new on both together 20, of which 7 are unlike any flat we have and 13 may be ours under slightly other facts
(check by hand rules before adding). The site's count (751) includes repeats: 320 different ads. Nothing added yet.
**Can the ss.ge numbers of flats for sale be told beforehand? (the user's question, 14 Dec 2026) No, but each can be checked faster.** 3,874 known numbers: no pattern in the remainders by 2-100; right beside a Tbilisi flat for sale 25 of 160 are ones too (16%), at random 48 of 300 (16%).
ss.ge's published ad lists stop at number 27.7M; its search by applicationIds returns nothing. Quicker (old_ads/title.py): the title ("იყიდება 3 ოთახიანი ბინა ...") comes in the first 1-2 KB, so a page is read whole only for a flat for sale: 4.5 KB a number instead of 20, 5 a second instead of 2.5 with 3 readers.
100,000 numbers: about 5.5 hours. Trap: read a streamed page with ONE iterator, a second one fails exactly on the flats for sale.
**The most we could gather from ss.ge (14 Dec 2026, old_ads/howfar.py, 60 numbers a band; estimates).** Expired ads open back to about number 27.7M (late 2023); 24-25M are gone. 34.1M = January 2026, 37.66M = today: 3.5M numbers for 2026, about 17-18% Tbilisi flats for sale, 0.45% of those state the bank's figure (3 of 670 expired;
about 450 of 98,700 live ads: the same), about 3.7 ads a flat on the live site. So January-June: about 1,050 ads, 250 flats (200-350), 3 days at 5 a second; all of 2026: about 2,700 ads, 500-700 flats, 8 days; 2025 about as many again. By random numbers over all of 2026: 5.5 hours about 50 flats, 24 hours about 150.
**The word filter for finding bank valuations (14 Dec 2026, data/version_test/old_ads/finder.py; words.py, finder_check.py, lost.py, noise.py).** Words taken from the ads of the 112 and, at the user's word, of the 63 (words and counts only, for finding ads, never for pricing).
wide() keeps 172 of our 175 ads (110 of 112, 62 of 63); the other 3 say nothing of a valuation in their saved text. clear() gives the figure on 150, wrong on none (before: 87 of 112). On 84,489 ordinary ads wide() keeps 0.82% (695), clear() 0.47%.
On ads it was not built from, 5 looked at: 3 right, 1 the seller's own guess ("I am valuing it at $1100"), 1 two years old. So EVERY kept ad must be read by the AI before it counts: who valued it, the figure, dollars or lari, when. About 700 texts a night.
**The reading script: scripts/read_old_ads.py (14 Dec 2026), with the word filter in scripts/bank_words.py.** Start or go on: `.venv/bin/python scripts/read_old_ads.py --hours 8`; how far: `--status`; stop: Ctrl+C. No AI, no cost.
Reads ss.ge ad numbers 34.10M-37.66M (all of 2026) in one fixed random order. Saves every 2 s to data/old_ads/ads.sqlite (git-ignored): every number read, every Tbilisi flat for sale whole (text, photo links, facts; no sellers' names or phones), so a better word filter can be run again without reading again. Second copy every 30 min; found.csv lists the ads that speak of a bank valuation; log.txt.
SPEED, corrected: the one-minute test of 18.6 a second does not hold. ss.ge answered "429, too many" after 70 s at ~11 a second. Limit now 7 a second (6.4 in practice, 5 min without a refusal); each refusal lowers it to 70% and that is remembered. So 8 hours = ~184,000 numbers = roughly 90 usable flats (65-120), all of 2026 = about 6 days.
Tests (tests/test_read_old_ads.py, 16) run it against a false ss.ge that refuses, breaks, hides ads, loses the internet, is killed. They found two real faults, both fixed: paused readers froze the run at the end; piled-up doubtful numbers looked like a block at a restart.
Read so far: 2,890 numbers, 530 Tbilisi flats for sale, 4 speak of a bank valuation. NOT yet done: the AI's check of each kept ad, the check against our 175 flats (count only for the locked ones), pricing.
**Pages that are empty though the ad exists (14 Dec 2026).** ss.ge has spells of a few minutes in which some real ads show as "no such ad": 17% of numbers are truly empty, in a spell up to 30%; 16 of 75 saved as empty were there when asked again (empties.py, empties2.py). Not our speed: same 6.4 a second, 05:10 bad, 05:16-05:18 normal with extra checks on top. No mark on the page tells them apart.
So no slowing down. The script keeps such numbers as "empty" and asks them once more at a later start, after all new numbers (a new number gives more than a second look); empty twice = "gone". Cost until then: roughly 5-8% of the flats, put off, not lost. The run started at 05:07 has the old code in memory; that is fine, its empties are saved the same way.
**First night of reading old ads (14 Dec 2026, 05:07-12:57): 140,446 numbers, 26,127 Tbilisi flats for sale, 332 ads speak of a bank valuation, 164 with a clear figure = 128 different flats: 42 ours already, 5 thrown out after reading, 81 NEW** (data/version_test/old_ads/count3.py; 38 of the 81 read one by one, 43 share size and floor with one of ours by chance and were only counted). The AI check (read_found.py) has not run: the Google sign-in expired (`gcloud auth application-default login`, the user's to do).
Sellers repost: 18 of the 81 were seen more than once, and new flats per quarter of the run fell 26, 24, 17, 14. So all of 2026 holds fewer than the 500-700 said before; at least ~210 by the repeats, how many more is not known.
The script slowed itself to 1.4 a second by treating ss.ge's weak spells as refusals for speed: fixed, a weak spell is waited out and leaves the speed alone.
### START HERE (14 Dec 2026, 13:20): checking the old ads with a bank valuation
1. The user signs in: `gcloud auth application-default login` (expired in the night; without it no AI call works).
2. `.venv/bin/python data/version_test/old_ads/read_found.py`: the AI (gemini-3.8-flash) reads each of the ~332 ads that speak of a valuation: who valued it, figure, currency, when; takes out repeats and flats that are ours (locked ones too: counted only). Answers in data/old_ads/checked.jsonl (nothing is asked twice), result in data/old_ads/new_flats.json. Tried with made-up answers: works, 42 ours, 86 new before the AI's check (5 of them bad by hand). Flats marked like_one_of_ours must not be shown.
3. Report the number of good new flats. Then ASK before pricing (about $0.16-0.19 a flat the first time, ~$15; the Google spending limit is the user's).
4. Priced blind first, as new unseen flats; then learning from 25, 50, 75 of them, each time measured on flats not learned from: does more data help? Older valuations need a price correction (Geostat new dwellings, Tbilisi: +1.8% Q1, +0.9% Q2, +1.5% Q3 2026; check lari or dollars first).
The reading can go on at the same time: scripts/read_old_ads.py --hours 8 (fixed version, not restarted yet).

### The old ads checked by the AI (14 Dec 2026, 13:45): 70 good new flats. Waiting for the user's yes to price them (about $11-13)
- The sign-in that counts is the one in the folder of GOOGLE_APPLICATION_CREDENTIALS in .env: `CLOUDSDK_CONFIG=<that folder> gcloud auth application-default login`. The plain command signs in elsewhere and every AI call still fails.
- read_found.py: 338 ads read, 174 with a usable figure = 134 different flats: 45 ours, 89 new.
- check_new.py (second look; hidden flats as totals only) on the 89: 70 GOOD, 2 are ours after all, 1 cannot be told, 5 counted twice, 11 not usable (6 size not sure, 2 asking price repeated, 1 valued as bare walls, 1 single room, 1 only "70,000+"). The 44 unhidden ones were also read by hand; two the AI had thrown out were put back.
- List with the verdict in `check`: data/old_ads/new_flats_checked.json (git-ignored; m2_checked is the corrected size). Use only check == 'GOOD'. Posted Q1 24, Q2 26, Q3 15, Q4 3 (before the two put back).
- 75 to learn from is not reachable with 70: learn from 25, 50 and about 60 in turns, or wait for more. The reader runs on (since 13:23): both scripts can be run again, only new ads are asked.

### The current program on the 66 new flats and the 67 locked ones (the user's order, 14 Dec 2026, 14:30). Nothing changed because of it
- **Locked list now 67**: 4 drawn at random from the 70 good new flats (apt_184-187, HOLDOUT in bank_figures.py); never list or name them. **The other 66 are kept apart in data/new_66** (keys new_001-066, own answers, photos, results), not in the 112.
- Run again: `data/new_66/run.py new` / `run.py locked` (totals only), then `data/new_66/compare.py`. Copies of the files before the change: data/new_66/backup.
- Within 5 / 10 / 20%, all priced blind:
| | flats | as stated | mean | value brought to Dec in dollars | mean |
|---|---|---|---|---|---|
| **new** | 66 | 17/36/56 (26/55/85%) | 13.29 | 22/38/57 (33/58/86%) | 11.28 |
| **locked** | 67 | 25/39/54 (37/58/81%) | 11.70 | 24/40/54 (36/60/81%) | 11.55 |
| locked, the 63 as before | 63 | 23/37/50 (37/59/79%) | 11.93 | | |
- So the locked score is confirmed on flats never seen: about a third within 5%, not the 52% of the 112. With 66 flats a share is good to about +-12 points.
- Price correction: Geostat's index is in LARI (checked), and the dollar fell from 2.70 to 2.59 lari, so in dollars Q1 -> Dec is about +6-7%, not +2.4%. Q4's index is not out (taken as 0). It takes the lean of the new flats from +8.5 to +3.7. Use it when learning from them.
- New flats, corrected, before the retry of one flat: new buildings 39/70/93%, old buildings 16/26/68% (19 flats only).
- Phoenix recorded about $14 (a few large traces were dropped, so a little more in truth). One flat failed at first (two threads writing data/building_names.json at once) and was run again.
- NEXT: learn from 25, 50 and about 60 of the 66 in turns, measured on the flats left out (waiting for the user's word).

## Misses of the 66 new flats, and the fixes tried (14 Dec 2026)

Memory rule added: announce every test run (what, which flats, cost) and wait for a yes. Hidden flats: totals only.
Within 5/10/20%, mean miss, against the bank value brought to December, all 66:

| | all 66 | 34 hidden |
|---|---|---|
| before | 22/38/57, 11.28 | 10/19/30, 11.03 |
| street fix only | 21/37/57, 11.26 | 9/18/30, 11.06 |
| new version as run (with the street fix) | 23/37/57, 10.76 | 10/19/30, 10.68 |
| new version, attic rule corrected, street fix taken out (WORKED OUT from saved results, not run) | 24/40/59, 10.22 | 11/20/30, 10.66 |

- **Street names written another way: removed.** It finds the street for 28 of the 37 flats without one, but prices get no
  better (28 flats: 8/14/24 -> 7/13/24, mean 12.61 -> 12.56). Flats without a street were harder for other reasons. The
  code is kept in data/new_66/street_fix_removed.patch.
- **New version, only in data/new_66/next (the program in src/ is unchanged):** facts.py decides each fact from the photos
  when 2 of 3 looks agree (3 of 3 for the building's age), then the description, then the tags: attic, half-basement,
  duplex, balcony, building age; renovation from the text or tag when the photos show no interior. Plus the "simple
  low-rise house" tag, x0.77 (16 Bendukidze ads only, 95% -41 to -14%).
- The attic rule was corrected AFTER seeing new_009, and the tag's wording came after seeing new_002 and new_044, so the visible
  flats flatter it. Few flats are touched: attic 1, simple house 2, text renovation 1, building age 2.
- Photo test (shape.py): photos call apt_067 and apt_110 half-basements, and we are already within 3% of the bank on both:
  the x0.82 cut would hurt them.
- Still open: new_059 (+56%, no cause found), new_062 (+34%, lower level partly below street, not caught by 2 of 3).
- NEXT: the full run on the 112 with data/new_66/next, only on the user's yes. No gain there: it comes out. Gain: move it to src/ and
  give tools.read_listing (the product) the same order of sources.

**The new version on the 67 locked flats (the user asked, 14 Dec 2026; totals only): no gain.** As stated: 25/39/54, mean 11.70 ->
24/39/55, 11.91. To December: 24/40/54, 11.55 -> 23/41/55, 11.86. Change in miss +0.31 (95% -0.10 to +0.87); better by more
than 1 point 6, worse 10, same 51. The rules touch few flats: attic 2, duplex 2, building age 1, text renovation 1, simple
house 0 (so the tag is untested here), half-basement 0. With the 34 hidden new flats (-0.35) that is about nothing on 101
unseen flats. Not moved to src/; stays in data/new_66/next. Not run on the 112. Runner: data/new_66/run_next.py locked,
totals: data/new_66/compare_locked.py. (While fixing the runner, one locked flat's district, size and floor were printed
from an old log; no value; not used.)

## What the failures have in common, all three sets (14 Dec 2026; saved results, current program)

Scripts: data/new_66/all_sets.py, patterns.py, patterns2.py. Bank values brought to December. Hidden and locked flats: group totals only.
- The 112 hide the problem: 1 miss over 20% there, 22 of the 133 flats the program was never tuned on (mean 6.4% against 11.4%).
- On the 133, warning signs = old building (16.0% against 9.8%), ads disagree (15.9/9.4), 40 comparables or fewer (16.4/9.6), over 100 m2
  (15.3/10.4). None of them: 68 flats, mean 7.8%, 4 over 20%. Two or more: 43 flats, mean 16.1%, 13 over 20%. Buildings of up to 5
  floors 18.7/9.8 (24). Each also shows separately in the visible new and the hidden+locked groups, except over 100 m2
  (hidden+locked only). The signs overlap and were picked after looking, so the sizes are rough.
- Best kinds: new building, 46-70 m2: 38 flats, 6.6%, none over 20%. The confidence label works: high 5.7% (24), others 12.7%.
- Misses go both ways (over 20%: 16 too high, 6 too low), so one more factor cannot fix them.
- Similar flats (same neighbourhood, old/new, size within 35%) do NOT miss alike: link 0.05 (94 flats, p 0.59); correcting a
  flat by its similar ones' misses: 10.44 -> 10.43. So learning from 25/50/60 of the new flats by correcting misses has little to learn.

### Would better ads have fixed the failures? No (14 Dec 2026, the user's yes; saved results; data/new_66/ads_check.py)

Where the ad level that would have given the bank's value sits among the ads each flat was compared with (our other steps kept):
- 133 never-tuned flats: of the 22 missed by over 20%, 16 need a level outside the middle 90% of their ads and 10 one below or above EVERY
  ad. Of the 78 within 10%: 1 and 1. No choice of ads reaches the bank's value there.
- Visible: new_059 0 of 73 ads as low, new_002 0 of 28, apt_077 0 of 63. new_062 2 of 39 within 5%, new_056 3 of 50, new_052 2 of 22.
- Ads in buildings of similar height sit within 2% of all the ads in 9 of the 11 visible failures that have 4 or more (new_059 -9%,
  apt_077 -11%), so matching by height gives nothing, as in the earlier tests. Not retested.
- Low value looks real, not a low bank: new_062 was offered at 156,000, under the bank's 174,000 (ours 240,000). Hidden+locked over 20%:
  asking prices 0% from the bank and 16% under ours (13 known), but sellers who quote a bank value often price by it.
- So the cause is facts of the flat or building the ad leaves out (attic, below street, small simple house, needs full renovation).

### Owner facts on the 32 visible new flats (the user's yes, 14 Dec 2026; data/new_66/owner_test.py, owner_fix.py, owner_rules.md, owner_facts.json)

Claude filled in what an owner would tick, from photos and ad text, by rules written first, but having already seen the bank values. Same
frozen ads for both, 2 AI appraiser answers averaged, value brought to December:

| | within 5/10/20% | mean miss | lean |
|---|---|---|---|
| our facts | 12/20/27 | 11.47 | +7.7 |
| owner facts, the form as it is today | 12/23/29 | 9.39 | +5.7 |
| + "simple low-rise house" x0.77 (2 flats, not on the form) | 12/23/30 | 8.49 | +3.9 |

Form facts against ours -2.08 (95% -4.25 to -0.31); better by more than 1 point 7, worse 2. The 20 flats already within 10%: 4.32 -> 4.52.
Attic and half-basement (2 flats) 28.0 -> 9.5; renovation (8 flats) 16.3 -> 12.5. Within 5% does not move. Agrees with the 21 of the 112 the user filled in
themself (12.5 -> 9.7). Still unexplained: new_059 (+49). The program and the form are unchanged.

### new_059 explained: compared with the wrong neighbourhood (14 Dec 2026, the user asked for the logic)

CORRECTS the notes above ("no cause found", "no choice of ads reaches the bank's value"): that check only looked at the ads already picked.
- ss.ge files Guramishvili Ave 196 under Nadzaladevi; myhome files No. 196 under Sanzona (urban 11). We searched only Nadzaladevi (10), so none
  of the ads by Sarajishvili metro was used. At No. 196 a renovated 90 m2 flat asks 125,000 (1,389/m2); 7 renovated ads right by the
  metro ask 1,427 in the middle. We used 1,835 after adjusting. From those ads: about 105,000-113,000, not 136,000; bank 86,600.
- The AI appraiser gave 45% weight to ad 27008179 as "the same 14-storey building"; its address is No. 35-41 (or 69), so that is wrong.
- General lead: for a flat from ss.ge take the neighbourhood myhome uses for that street and number. Not checked yet how many others it hits.

### Wrong-neighbourhood check (14 Dec 2026; data/new_66/hood_check.py, saved ads only, free)

Does myhome file the flat's street/number under the neighbourhood we searched? Visible new flats: 1 real mismatch of 32 (new_059, Guramishvili
196: ss.ge Nadzaladevi, myhome Sanzona). 27 agree; new_024 (a second Bochorishvili street in Gldani), new_031 and new_064 (spelling) are fine by hand;
new_002 and new_043 could not be checked by street. Hidden: 27 of 34 agree, 4 flagged by name only, not looked at. The 112: 89 agree, 14 flagged; most
are myhome ads or same-named streets, so no repeated error seen. Offline, without the AI appraiser, new_059 from Sanzona: 143,000 -> 127,000
(+65 -> +47%), and 119,000 (+37%) as old_livable. So a neighbourhood lookup helps one flat somewhat (about 16,000) and is not a general gain.

## Which changes really helped (14 Dec 2026, asked for by the user; data/new_66/what_helped.py, what_helped2.py; saved results, no pricing)

History on the 112 (same bank figures): 9 Dec 10.8 mean, 33% within 5 -> 11 Dec 06:37 8.8, 41% -> AI appraiser + building class 7.8, 41% -> description wins, floors, era 7.9, 48% -> 13 Dec 7.1, 49% -> photo inspector on 6.3, 50-55%.
Built up part by part (one constant per step, taken from the 112), mean miss on the 112 | on the 66 nothing was tuned on:
city average 21.0 | 20.3; similar ads as asked 13.6 | 14.6; + size and renovation 9.7 | 11.6; + rare facts 8.0 | 12.4; + class, era 7.2 | 12.3; + street 6.8 | 12.4; + AI appraiser 6.4 | 11.4.
Each part alone, gain on the 66: renovation level +3.8 (95% +1.5 to +6.2), AI appraiser +1.1 (+0.5 to +1.7), photos' level against the seller's tag +1.4 (-0.1 to +3.2), owner's facts 2.1 (32 flats);
street, complex, class/era/poor build, rare floor facts: 0 (no one sure). On the locked 50/63 taking the rare rules out did make it worse, so they stay.
Remaining miss of the 66: 9 flats over 20% carry 47% of it; old buildings 20 flats, mean 17.8 against 8.4 in new ones. High confidence 11 flats 4.6.

### Unusual flats priced from their discount in other areas (the user's idea, 14 Dec 2026; data/new_66/combos.py; saved ads, no pricing)

The single discounts (attic, half-basement, duplex in Soviet blocks) already work this way: city-wide, against ordinary flats of the same area. Asks against those, by words in the text:
attic old -20% (31 ads), duplex old -11% (181), duplex new -12% (186), half-basement old -23% (53), duplex + half-basement old -22% (13), duplex + attic only 4 ads (2 of them not really one): too few to measure as a kind.
Multiplying our single discounts for duplex + half-basement gives -25%, the ads say -22%: so for rare mixes multiply the single ones. By district the discount cannot be told apart (8-20 ads each).
Gap found: an old building under 5 floors gets NO duplex discount (duplex_factor wants 5+ floors). Different from the failed "borrow" test, which moved ordinary ads and not discounts.
**Low-rise duplex x0.92 tested (the user's yes, 14 Dec 2026; data/new_66/lowrise_duplex.py; saved results, free): NOT built.** Moves 4 flats, 2 closer, 2 farther. The 112 51/88/111, 6.45 -> 50/88/111, 6.50; the 66 22/38/57, 11.28 -> 22/39/57, 11.08; both -0.04 (95% -0.24 to +0.14). Look again only when there are more such flats.

### One questionnaire, answered by the AI first and the owner after (the user's idea, 14 Dec 2026). Built, NOT used in the price, NOT run yet

src/apartment_estimator/questions.py (tests/test_questions.py, 10; all 114 pass): 10 questions as plain data for the form (rooms below street, condition, missing or damaged, sloped
ceilings, kind of house, levels, first floor, extension, lift, balcony). answer_by_ai: 3 looks at photos + blind text, 2 must agree, else the question is left for the owner (to_ask).
merge: the owner's answer wins; to_facts: as estimate_price arguments. The AI may add a flaw, never take one back. Kitchen and bathroom both missing = in_progress, two other things = one level
down, one thing = nothing; fixed before any run. Simple house is recorded, not priced. Condition and first floor come from the existing photo checks. The web form does not use it yet.
Test ready, waiting for the user's yes: data/new_66/ai_answers.py new (66 flats, 198 AI looks, then only changed flats priced twice both ways; roughly $5), then `112` if it helps. It goes in only with a gain.
What to expect: attic, basement and simple house from photos were already tried (the "next" version: the 66 -0.5, the locked no gain); new here are "missing or damaged" and leaving open questions to the owner.

**RUN on the 66 (the user's yes, 14 Dec 2026; data/new_66/ai_answers.py new, ai_answers_check.py; answers and prices in ai_answers_new*.json). Not in the program.**
| within 5/10/20, mean | our facts | the AI's answers | change |
|---|---|---|---|
| visible 32 (10 changed) | 12/19/27, 11.43 | 13/23/29, 9.51 | -1.91 (95% -4.00 to -0.48), 5 closer, 0 farther |
| hidden 34 (5 changed) | 10/19/30, 11.21 | 9/19/29, 11.34 | +0.13 (95% -0.82 to +0.95), 1 closer, 3 farther |
| all 66 | 22/38/57, 11.32 | 22/42/58, 10.46 | -0.86 (95% -2.05 to +0.02) |
The whole gain is on the visible flats, whose misses the questions were written from; on the hidden ones none. So NOT proven. Within 5% does not move.
The AI, seeing no bank value, found new_062's lower level (+36 -> +8), new_052's attic (+22 -> +12), new_059's missing kitchen and floor (+57 -> +49), new_012 unfinished (+15 -> +7).
Doubtful: new_009 "extension" is a floor added on top, not a built-on room (+10 -> +2 is luck). Not asked of the AI: condition when no photo shows the inside (new_056, the ad says "needs full renovation", still +33).
Next: the 112, only on the user's yes.

**RUN on the 112 (the user's yes, 14 Dec 2026; ai_answers.py 112, questions unchanged): WORSE, the AI's answers do not go into the price.** 51/88/111, 6.58 -> 49/85/110, 6.88
(+0.30, 95% +0.04 to +0.64); 17 changed, 0 closer, 4 farther. All 178 together -0.13, all of it on the visible new flats.
The four worse are exactly the ones whose condition was lowered for missing or damaged things: apt_002 -4 -> -14, apt_035 -14 -> -21, apt_048 -8 -> -17, apt_100 +3 -> -13. The photo check had counted it already,
so it was cut twice. The rule is taken out of questions.py. Do not try it again. Attic, basement, duplex: nothing new found on the 112 (apt_110 half-basement, no change).
questions.py stays for the form only: the AI's answers as a first guess, the owner confirms. 59 of 245 flats are old buildings (24%; market 26%), 37 of them open to learn from.

### Are the misses mostly the non-standard flats? No (the user's question, 14 Dec 2026; data/new_66/standard_or_not.py; saved results; the 112 and the 66)

| all 178 | flats | within 5/10/20% | mean | share of all miss |
|---|---|---|---|---|
| attic, half-basement, duplex, extension, small or old house | 26 | 38/54/85 | 11.05 | 20% |
| only first floor, unfinished or over 130 m2 | 47 | 45/83/98 | 6.56 | 21% |
| fully standard | 105 | 40/70/95 | 8.30 | 59% |
Attics and half-basements alone: 9 flats, 8% of all miss. On the 66 the non-standard ones are much worse (10 flats, 20.1), on the 112 better (16, 5.4). Even priced perfectly, all 26 would lift within 5% only from 41% to 50%.
The questionnaire (questions.py and its tests) is OUT of the program and will not go into the form (the user, 14 Dec 2026: "dont add it"); kept in data/new_66/questionnaire.

## Second batch of old ads split: 14 locked, 16 for learning (the user's order, 14 Dec 2026, evening)

- 33 new flats came in after the first batch's check (13:33-19:45), read by hand, NOT by the AI: 3 not usable (a year-old "more than" figure; two
  renovated flats valued as bare frames), 30 good: 21 new buildings, 9 old. Photos not looked at.
- Split at random, old and new shared equally (data/new_15/add.py, draw.json): first 15 and 15; then, at the user's word, 2 of the 3
  weak flats went to learning and 1 good new-building flat to locked (picked at random, data/new_15/swap.py). Now: **14 locked, apt_188-201 (4 old, 1 weak), so the
  locked list is 81**; **16 to learn from, data/new_15 (the folder kept its name), keys new_067-082** (5 old; weak: new_078 registered as 51 m2 but valued as 60,
  new_079 no bank named), kept apart like data/new_66. Never name the locked ones.
- Caution: all 30 ads, figures included, were read before the draw, so these 14 were seen once; nothing in the program was changed because of them.
- Not priced. Copies of the files before the change: data/new_15/backup. Sololaki and Vashlijvari added to KA_NAMES in build_bank_dataset.py.
- scripts/share_old_ads.py (pack / merge) can split the reading with a second computer in Georgia: ss.ge blocks addresses outside Georgia.
- The reader runs on January-July only since 18:51 (`--first 34100000 --last 36300000 --hours 14`): ads from August on gave 8 of the 91 good ads.

### The 22 visible standard flats missed by over 10%, one by one (the user's yes, 14 Dec 2026; data/new_66/misses.py; saved data only, no AI, no pricing)

No mistake repeats. 14 too high, 8 too low. Facts, chosen ads and the AI appraiser's reasons read for all 22, photos looked at again for the seven biggest after new_059.
- One wrong neighbourhood (new_059, known). One wrong reading, new: new_056 says "needs full renovation" in text and tag, its 2 photos show only the street, and the
  program priced it as old but livable (condition "old"). Read right it is roughly +33 -> +23 to +26 (arithmetic, not a run). It is the only one of the 178 (needs renovation + no inside photos): not built.
- Unfinished finish goes both ways: new_012 (no kitchen or bathroom fittings) +16, apt_034 -14, apt_035 -12. No rule possible.
- apt_068 and apt_038 look shabbier than "old but livable" (stains, mould, bare worn floor), but the level below takes off only about 10% and 5%.
- Ads that need repair ask 12% (180/m2) under dated ones in old buildings (1,525 ads, same area and size); the program uses 200: right.
- In 14 of the 18 with an asking price the seller is on the bank's side of our price (sellers who quote a bank value often price by it). Diagnosis only, never an input.
- Old buildings lean high on the 66 (20 flats, +7.4) and not on the 112 (24, +1.2) (numbers by renovation level: old_livable +11.2 / +3.2, standard +13.9 / +1.0). Whether that is real can be seen on the 5 old flats among the 16 of data/new_15, not priced yet.

### new_056 (Tsintsadze) taken out of the new flats (the user's word, 14 Dec 2026): the 66 are now 65 (31 visible + 34 hidden)

No photo shows the inside, so its condition cannot be judged. Out of data/new_66/bank_valuations.json and apartments_blind.json, kept in data/new_66/removed.json; copies from before in
data/new_66/backup/before_new_056_removed; common.py drops it from the saved results. Program unchanged. Notes above this one still count it.
New base: 22/38/57 of 65, mean 10.94 (with it 22/38/57 of 66, 11.28); visible 12/19/27 of 31, 10.84. The 112 and the 65: 73/126/168 of 177, mean 8.10. The drop in the mean is the removal, NOT a gain:
compare any later run with these numbers. Old buildings among the 65: 19, mean 17.0, lean +6.1.

### "Finished flats are marked unfinished" and "more levels?" (the user, 14 Dec 2026; saved results, photos looked at, arithmetic only, nothing priced)

**Marked unfinished: the user is right.** The inspector (photos.subject_finish) turns a modern flat into standard (-100/m2) for a cheap or ordinary finish + "something unfinished", and "unfinished" is as little as a missing skirting board,
one wire or a gap for the fridge. 14 of the 177 are lowered (10 visible). apt_030, 034, 035, 042, new_008 are plainly finished by eye (042 and new_008 furnished); this overrules the user's rule "nearly finished counts
as finished" (apt_034 was made modern by it, then put back to standard). new_012: floors, walls, doors done, but its photos show no toilet, sink or kitchen.
The AI appraiser is told the same reason and cuts again for it (read in apt_034, 035, 093, new_012; similar words in 12 of the 14): counted twice.
If they were modern (+100/m2 x 0.94, AI part not redone): all 14 worse, the 112 (8) 6.8 -> 8.8, new (6) 10.0 -> 12.9. Split by the finish votes:
- 4 with 2+ "cheap" votes: lowering is right (6.6 -> 13.5).
- 10 "ordinary": within 10% 5 -> 8, within 5% 3 -> 3, mean 8.8 -> 9.5; the 112 (5) 6.9 -> 6.1, new (5) 10.6 -> 12.8, mostly new_012 (+16 -> +22).
Proposed, NOT run: only a cheap finish lowers the level, and the AI appraiser is told the flat is finished. Reprice those 10 (3 hidden, totals only) both ways. Waiting for the user's yes.

**More levels: no sign they help.** apt_068 is old_livable, middle of the level in 4 of 4 looks. Half steps exist already (subject_place), but the AI said "middle" for nearly every look at the 15 visible old_livable flats.
Splitting them by the damage the AI saw (walls, floors, bathroom): damaged 5 flats, +18 +8 -1 -4 -8, lean +3; undamaged 10, lean +1. So worse condition does not go with being priced too high; a "worst livable" level would help apt_068
(+18 -> +12 at half a step, +6 at a full one) and hurt apt_002 and apt_048 (seen in the 112 run above).

### Finished flats are graded as finished: IN THE PROGRAM (the user's decision, 14 Dec 2026; data/version_test/as_is)

The user: "its better to rate apartment as is and fix other things that cause errors". Grade what is there, also when a wrong grade happens to price better. Not committed, not pushed (src differs from current-version).
Changed: photos.low_cost_finish / inspected_level (a modern flat drops to standard only when 2 of 3 inspector looks call the finish CHEAP; missing kitchen, sanitary ware, skirting or wires do not count; read from the saved votes),
LOW_COST_REASON (the AI appraiser no longer gets the list of missing things, so it does not cut a second time), one line in PLACE_PROMPT, blind_test.py, tools.py, tests (105 pass). Before: as_is/before.
Repriced the 18 flats it touches, old and new way, same ads, 2 AI answers each (run.py, score.py; rest keep their saved price). within 5/10/20, mean:
| | old grading | new grading |
|---|---|---|
| the 112 | 51/88/111, 6.52 | 52/89/111, 6.42 |
| the new 65 | 22/38/57, 10.91 | 22/38/56, 11.07 |
| all 177 | 73/126/168, 8.13 | 74/127/167, 8.13 |
A, 10 flats standard -> modern: 9.00 -> 9.61 (5 closer, 5 farther). B, 4 cheap but complete, modern -> standard: 4.95 -> 3.25. C, 4 cheap, only the reason text changed: 8.33 -> 8.09. So no gain and no loss; kept because the grade is right.
**New base for later tests: 74/127/167 of 177, 8.13 (data/new_66/now.py loads it).**
What the wrong grade was hiding: apt_042 +1 -> +11 is registered as commercial (known, never priced: the only such flat, nothing to measure from); new_012 +15 -> +23: in its complex renovated flats ask 1,967/m2 (17), frames and
unfinished ones 1,361-1,475 (19), and the bank's figure is 1,413 (1,500 in December): the bank valued it like an unfinished flat, perhaps before the renovation (a guess).

## Grade review by eye, 14 Dec 2026 (free; nothing changed, nothing repriced)
All 143 visible flats graded by Claude from photo sheets, before looking at grades, prices or misses (not fully blind: some grades were known from earlier work). The 34 hidden flats and apt_121+ were not looked at.
- Same grade as the program: 123. Next grade, borderline: 12. Different: 8, of which 5 have no inside photos (their grade comes from the ad).
- After a closer look at the large photos, 10 grades look wrong (`data/version_test/grade_review/wrong_grades.json`, waiting for the user's decision):
  - Too high, 2010s renovation graded modern, should be standard: apt_075, apt_077, new_009, new_020, apt_036, new_025 (last two close calls).
  - Too low, new renovation lowered to standard: apt_098, new_021 (cheap-finish check), apt_022 (damp on one wall).
  - Too low, no inside photos: apt_074 (ad form says renovated, graded "old").
- Right after the closer look: new_002 (in progress, unfinished bedrooms), apt_067, apt_090, new_031 (new but cheap = standard), apt_007, apt_056, new_046, apt_065, apt_103, apt_105, apt_016.
- No frame flat or needs-repair flat is graded wrong.
- If the user agrees: fix the cause with a general rule (how old a "modern" renovation may be; what counts as cheap), not flat by flat. Say cost and flats first.

### The user's decisions, and the idea of two questions instead of one grade (14 Dec 2026)
- **Agreed by the user: apt_075, apt_077, new_009, new_020, apt_036, new_025 are standard "at very best", not modern. apt_022 stays standard.** Not answered: apt_098, new_021, apt_074. To be fixed by a general rule, not yet in the program.
- The user asks for clearer categories: new but ugly, older but beautiful and livable; maybe not for price, but to make the AI's choice easier.
- Saved inspector answers (one look, the 112; data/version_test/grade_review/two_questions.py, free): the question "how old is the renovation" is already asked and never used. Flats judged modern by eye: 38 of 41 "under 3 years"; standard: 29 of 34 older. The 5 exceptions are the new-but-cheap/ugly ones (apt_022, 090, 093, 117, 118). apt_075, apt_077, apt_036 all came out older than 3 years.
- Proposed: ask age (new / 2010s / older) and quality (high-end / good / plain / cheap or ugly) apart, plus damage; the program looks the category up. Waiting for the user.
- Price: ugly or tasteless as a price step failed against the bank three times (13 Dec), so start the new categories at today's standard price.
- **The user, 14 Dec: no timeline / renovation age in the categories at all.** The age-and-quality table above is dropped. New suggestion, waiting for the user: three visible questions (does it look modern? is it well made and good-looking? is anything worn or damaged?) -> designer, modern, modern-looking but cheap/ugly/damaged, classic beautiful, ordinary, tired, needs full renovation.
- **The user's own 6 categories (14 Dec, "still not good but"):** 1 needs full renovation / unlivable; 2 tired and worn (extremely needed, not urgent); 3 made years ago, would need renovation (low quality or bad taste); 4 made years ago, but design / quality make it livable; 5 new, standard materials; 6 new, designer / premium. This replaces Claude's 7. Suggested polish, waiting for the user: one question, "what would a buyer do after moving in?"; "looks fresh" instead of years; a fresh flat that is cheap, ugly or damaged goes to 4 (apt_022).
- **Categories as they stand (14 Dec, after the user's designer flat with old parquet, a 6): no ages anywhere.** 0 structural damage -550; 1 unlivable -350; 2 tired and worn -200; 3 poor quality or bad taste -150 (guess); 4 decent but plain -100; 5 good and attractive, modern or classic 0; 6 wow: one design idea through the whole flat, or expensive materials +150 (least sure, only 2 flats). Judge what stays after the sale; old is no minus by itself. Structural damage added on the user's word. Photo test on the 117 visible finished flats + the user's flat (7 photos, not the 7th): proposed, not yet approved.

### The user's categories 0-6 tested, 14 Dec 2026 (user's go; data/version_test/categories: grade.py, compare.py, price.py). Nothing in the program changed
Photos only, Gemini Flash Lite medium, 3 looks, middle one counts; 117 visible finished flats + the user's flat (354 answers, 4.35M tokens in, 0.35M out, none failed). All 3 looks agree on 79 of 118, 2+ apart on 7.
- Counts: 6: 4, 5: 42 (with the user's flat), 4: 52, 3: 13, 2: 7, 1 and 0: none.
- The user's decisions met: apt_075, apt_036, new_025, apt_022 (all 4). Not met: apt_077, new_009, new_020 came out 5, the user's designer flat 5 instead of 6.
- Faults of the wording: 7 old_livable flats became 4 (apt_033, 038, 073, 078, 109, new_019, new_046), as "somewhat dated" was allowed in 4; the 3 needs-full-renovation flats became 2, category 1 is never used; cheap or plain modern-looking flats get 5.
- Price, saved results (within 5/10/20%, mean miss, the 117): today 50/87/112, 7.59; new categories with today's gaps 47/82/110, 8.17; with the user's wider gaps (+300/+150/0/-100/-200/-300/-450) 48/81/110, 8.48. Today's grades with only the gaps widened: 8.34 against 7.73 (no half steps). All 143 visible: 7.46 -> 7.94 -> 8.19. Today's gaps were tuned on the 112; the 27 newer flats say the same (10.49 -> 11.25 -> 11.30).
- Best single gaps on these flats: 5 about +75 (flat 50-100), 3 about -50 (13 flats, at -100 they come out 5% low), 2 about -200, 6 does not matter (4 flats).
- Suggested next: reword 1, 3, 4, 5 and grade again (about $1-2); keep today's gaps until the grades are right.

### Stricter wording for the categories, same 118 flats (the user's go, 14 Dec 2026; strict.py, answers_strict.json). Nothing in the program changed
- All 8 of the user's decisions now met (the six and apt_022 = 4, the user's designer flat = 6). Careful: the list of "dated" signs and the wow text were written knowing these flats, so that is no proof; new flats would be.
- All 3 looks agree on 83 of 118, 2+ apart on 2 (before 79 and 7). Counts: 6: 2 (with the user's flat), 5: 27, 4: 54, 3: 33, 2: 0, 1: 2. The fault now: category 2 is empty, 3 swallowed all worn and all old flats (14 of 15 old livable, 18 of 46 standard, new_043).
- Price, the 117: today 50/87/112, 7.59; strict with today's gaps 48/83/109, 8.04; with the user's gaps 51/79/111, 8.19 (before the rewording 8.17 and 8.48). Prices found on other flats: new categories 8.48, today's grades 8.10.
- Best prices on these flats: 5 about +75, 4 about +25, 3 about -75: the bank's steps are small.

### The user's second list with smaller steps (the user's go, 14 Dec 2026; final.py, answers_final.json). Nothing in the program changed
0 structural damage, 1 unlivable, 2 old but livable, 3 renovated but economy / bad taste / faults, 4 standard, 5 good quality, 6 wow. Prices fixed before the run: -450, -250, -100, -50, 0, +75, +150.
- The steadiest wording so far: all 3 looks agree on 103 of 134 (118 flats + the 16 learning flats, photos only, not priced). 8 of 8 user decisions met (they shaped the wording). 2 now has real old flats.
- Price, the 117: 49/84/109, 7.97 against today's 50/87/112, 7.59; worse by 0.37, 95% range -0.27 to +1.05, so no proven difference. The 27 newer flats: 10.44 against 10.49. With the wide steps 8.06.
- Most of the gap is three flats (apt_043, apt_066, new_043: need full renovation, graded 2 instead of 1). Second: some modern flats held at 4 by one small sign (apt_013, 015, 084, 112). new_065 (loud colours) went to 4.
- 16 unseen: one 6 (new_074), no 5, eleven 4, two 3 (new_070, 078), one 2 (new_075), new_077 is a white frame and got 1 (frames must be sorted out first). By Claude's eye: new_071 should be 5, new_081 perhaps 3.
- With those three at 1 the result would be 52/86/109, 7.69 (a what-if, not a test).
- new_082 is apt_093 again: same photos, street, floor 19/26 and bank value (80 against 90 m2). To be taken out of the 16 when the user agrees.

### Wording of 1 and 5 fixed (the user's go, 14 Dec 2026; final2.py, answers_final2.json). Nothing in the program changed
1 = two or more of walls/ceilings, floors, kitchen, bathroom decayed. 5 = one small dated sign no longer counts, two do. Same prices as final.py.
- apt_043 and apt_066 now 1; new_043 still 2 (3 of 3 looks). 5: 21 -> 32 flats (29 of 51 "modern"); new_071 and new_079 now 5, new_065 and new_046 now 3. All 8 user decisions still met.
- Less steady: all 3 looks agree on 86 of 134 (before 103), 2+ apart on 3.
- Price, the 117: 47/87/109, 7.86 (before 49/84/109, 7.97; today 50/87/112, 7.59). Worse than today by 0.26, 95% range -0.29 to +0.83: no proven difference. The 112 part 6.99 against 6.72, the 27 newer 10.75 against 10.49.
- new_043 looked at again by Claude: filthy kitchen, ruined parquet, grimy ceilings = a 1; the AI's 2 is wrong. No bathroom photo.
- The mean of the three looks (in-between prices) instead of the middle one: 51/87/109, 7.85. Free, and it softens the lower agreement.
- All these checks regrade only the flat being priced; the comparison ads keep today's grades.

### The user's categories on the 81 locked flats (the user's order, 14 Dec 2026; data/version_test/categories/locked). Totals only; nothing in the program, wording or prices changed because of it
All 81 priced fresh with the current program (results_locked_cats), then the categories (final2.py wording, small steps, mean of three looks: fixed before, RULES.md) swapped in. Ads keep today's grades. Within 5/10/20%, mean miss, bank value brought to December:
| | flats | today's program | the user's categories | change, 95% range |
|---|---|---|---|---|
| the first 67 | 67 | 22/40/55, 11.55 | 24/38/56, 11.50 | -0.05 (-0.85 to +0.75) |
| the 14 later ones | 14 | 3/7/11, 15.02 | 7/8/11, 14.65 | -0.37 (-2.17 to +1.44) |
| **all locked** | 81 | 25/47/66, 12.15 | 31/46/67, 12.05 | -0.10 (-0.81 to +0.65) |
| visible | 143 | 63/108/137, 7.46 | 64/108/134, 7.67 | +0.21 |
| everything | 224 | 88/155/203, 9.16 | 95/154/201, 9.26 | +0.10 (-0.30 to +0.51) |
- Locked as stated (no December correction): 24/43/66, 13.08 -> 27/44/65, 12.77. The user's wider prices: 27/47/66, 12.50.
- Reading: more direct hits, same average; level with today, no proven gain. The 34 hidden new flats were not graded.
- One flat failed at first and was retried: all threads save building_names.json through one shared .tmp file, so two saves at once can collide. Small bug in the program, not fixed yet.

### Why old buildings miss (the user's question, 15 Dec 2026; data/version_test/categories/old_buildings.py; saved results, no locked flat)
- Tuned 112: old 16/22/25 of 25, 5.38 (new 6.71). Never tuned, the 31 visible: old 2/4/9 of 11, 12.85; hidden 7 old (totals): 24.78. So the good score on the 112 comes from tuning on them.
- Old flats get half the ads (median 40 against 80), asking prices spread wider (middle half 19.7% against 16.0%), confidence low for 29 of 36.
- Under 45 m2: 6 old flats, 5 too high, mean +11.8. Over 110 m2: 7 flats, mean miss 13.4, both ways. 45-110 m2: 4.6 (23, but 20 of them tuned; hidden ones of this size 22).
- The ads are matched as "old", whatever the house (Khrushchev, Stalin, panel, yard house): the ad rarely says. Build year unknown for all but one.

### The ads graded with the user's categories too (the user: "lets try that", Flash Lite only, 15 Dec 2026; data/version_test/categories/ads). Nothing in the program changed
2,072 ads the site calls new / old renovation, behind the 117 visible finished flats. Flash Lite, low thinking, one look, 8 photos on 2 sheets: 7.18M in, 0.35M out, about $3.0, 23 min, none failed.
- Within 5/10/20%, mean: today 50/87/112, 7.59; categories on the flat only 51/87/109, 7.85; **flat + ads 54/86/110, 7.70**. Flat + ads against flat only: -0.16 (95% range -0.44 to +0.15); against today +0.11 (-0.46 to +0.71). No proven gain, as on 10 Dec with the old grades.
- The categories do show in asking prices: ads labelled "newly renovated" ask, against the middle, -82 $/m2 in 4, +69 in 5, +268 in 6 (586 / 580 / 61 ads). So the grades are real; the bank follows them less than sellers do.
- Site label against photos: of 1,266 "new" ads 586 are standard (4) and 39 are 1-3; of 806 "old" ads 102 are 5-6.
- In a live quote it would add about 37 ads = 5-6 cents and half a minute.

### Small flats: does the price per m2 stop rising? (the user's idea, 15 Dec 2026; data/version_test/categories/small_flats.py; saved results, free). Not in the program
- 11 visible flats under 45 m2: 8 too high, 2/5/10, mean 11.15, lean +7.4. 45-55 m2: 8/12/14 of 14, 4.84, lean -0.1: so it starts at about 45.
- Stop the size curve at S (a smaller flat gets the $/m2 of an S m2 one): S=45 -> under 45: 1/8/11, 8.96, lean +1.8; all 143: 63/108/137, 7.46 -> 62/111/138, 7.29. S from 40 to 60 gives 7.26-7.31, so S is not fitted to one number. 3 hidden small flats: no change (28.3).
- Premium small flats cost more (Airbnb): cannot be tested on the bank, only 1 small visible flat is good (5) and none a 6. Sellers: good over standard +13% at 40-50 m2, +11% at 50-90: about the same; under 40 m2 too few ads.

### The same with the ads graded, on the 81 locked flats (the user's order, 15 Dec 2026; locked/score_ads.py). Totals only; nothing changed because of it
742 more ads graded (Flash Lite, $1.07, none failed), 730 were already done. Within 5/10/20%, mean:
| | today | categories, flat only | flat + ads |
|---|---|---|---|
| first 67 | 22/40/55, 11.55 | 24/38/56, 11.50 | 22/37/56, 11.71 |
| all 81 | 25/47/66, 12.15 | 31/46/67, 12.05 | 29/44/67, 12.24 |
| visible 143 | 63/108/137, 7.46 | 64/108/134, 7.67 | 67/107/135, 7.55 |
| everything 224 | 88/155/203, 9.16 | 95/154/201, 9.26 | 96/151/202, 9.24 |
- Grading the ads: no gain (81 locked: +0.19 against flat only, 95% -0.14 to +0.54; all 224: -0.01). The small gain on the 117 did not repeat. Closed: do not build it in.

### 5 = +100 and 6 = +200 instead of +75 and +150 (the user's question, 15 Dec 2026; categories/steps_5_6.py; saved results, 143 visible, flat only)
64/108/134, 7.67 -> 63/108/134, 7.61 (-0.07, 95% -0.16 to +0.03); the 42 flats with a 5 or 6 look: 6.95, lean -1.4 -> 6.73, lean -0.4. Together with the stop at 45 m2: 62/110/136, 7.47 (today 63/108/137, 7.46). Only 2 flats are a 6. Agrees with the asking prices (5 over 4 about 150, 6 over 5 about 200). Suggested: use +100 / +200.

### BUILT INTO THE PROGRAM (the user: "Yes, build it", 15 Dec 2026). Not committed. Originals: data/version_test/categories/before_build
1. **The user's renovation categories 0-6, for the flat being priced only** (photos.subject_category, CATEGORIES, CATEGORY_PROMPT = the tested text word for word; 3 Flash Lite looks, the mean of their prices). Steps against
   standard: wow +200, good +100, economy -50, old -100, unlivable -250, structural -450 (estimate.CATEGORY_USD_M2). Frames and works in progress keep their level. They replace the place in the level (4 calls -> 3); when the
   looks fail, the old way. Off: estimate.USE_CATEGORIES = False. The form offers the categories too.
2. **The price per m2 stops rising under 45 m2** (estimate.SMALL_FLAT_M2). Off: 0.
3. Saving bug fixed: every save has its own temporary file (building_names.py, photos.LevelCache).
- Test flats' grades: data/photo_categories_subjects.json (112), data/new_66/answers/ (new, locked). The AI appraiser's brief now gives the category instead of the level: NOT measured, only a full run shows it.
- Checked: 109 tests; 26 flats through the built program without the AI appraiser, change against the prediction 0.2% on average, 1.6% at most (check_build.py). Full run on the 112 not done (about $5).

### House type of old buildings (the user's order, 15 Dec 2026): TEXT > TAG > PHOTOS, photos only when text and tag are both silent. Being prepared, nothing in the program yet
- data/version_test/categories/house_types.py (learning flats only): 41 old flats: text names it on 10, tag on 12, neither on 19. "Non-standard" (the site's default, also on most new flats) counts as no tag.
- The user picks the type of those 19 from the photos: data/house_types/index.html (house_types_page.py; server "house-types", port 8771, that folder only). Their answers are the examples to teach and test the photo reading on.
- Already known, do not measure again: by type the ASKING $/m2 differs little (measure_eras.py, 10 Dec: yard -4.7%, Khrushchev -3.0, City -1.6, Czech +2.2, Moscow +1.1, Kavlashvili +1.3, non-standard +1.5; "historic" / "high ceilings" +10-11%, 21 ads each; Saburtalo Khrushchev -9, late blocks there +9). A -4.4% Khrushchev factor made the 5 test flats worse (13 Dec), not built.
- The type is called "Pre-1921 house" (the user, 15 Dec), never "yard house"; tags Italian and Tbilisi yard belong to it.
- Not tried: taking same-type ads first. I told the user on 15 Dec there was no record of a direct try; corrected.

### FULL RUN of the new version on the 158 learning flats (15 Dec 2026; data/version_test/categories/run_158.py + .jsonl). Within 5/10/20%, mean; bank value brought to December
- All 158: 68/113/151, 7.87 (as stated 67/111/147, 8.37). The same 143 as before: 63/108/137, 7.46 -> 62/103/137, 7.86: change +0.40 (95% -0.21 to +1.01): NO GAIN, perhaps slightly worse. The 112: 6.42 -> 6.97; the 31: 11.23 -> 11.06. The 15 never priced: 6/10/14, 7.96.
- Under 45 m2 better: 11.15 -> 9.21 (11 flats). Predicted 7.47 from saved results, so about 0.4 is the appraiser's new brief and run-to-run noise: not separated yet.
- Weak: old buildings 9.39 (16 of 41 over 10%) against new 7.33; over 120 m2 11.67 (9 of 19); category 3: 11.34, lean +7.1 (10 of 21); old City-type 4 of 4 over 10%, +13.7; Avlabari 3 of 4, -10.5 (both tiny groups).
- Finished flats without a category: apt_041 (one photo, of the outside) and apt_074. apt_055, 083, 102 are white frames (condition "white").

### House types tested with the user's written guide (15 Dec 2026; data/version_test/house_types). NO GAIN, nothing built in. Do not repeat
- Photos (Flash Lite, medium, guide.md = the user's guide): 130 houses with a type known from tag or text: exact 42%, right group 65%; the same question WITHOUT photos (height, size, area only) 40% / 59%. So the photos add almost nothing. Good only at pre-1921 (18 of 18, but 17 without photos). Khrushchev 4 of 19, Czech 1 of 14, Lviv 0 of 12. "sure" 73% (26). Tags are the sellers' and can be wrong. Cost $1.59 with the 19 unknown flats.
- Price, 41 old learning flats, saved ads (same_type.py): today 15/25/37, 9.39; drop ads of another type 15/25/37, 9.97 (+0.59, 95% +0.08 to +1.12); same type only 12/24/37, 10.07 (+0.68, +0.21 to +1.23); market gap per type 14/24/38, 9.84. Also worse on the flats whose type text or tag gives. Reason: only 477 of 1,041 ads have a known type, median 4 same-type ads a flat.
- A hint only: the 4 flats whose text or tag says City are all 10-17% too high (apt_038, new_070, 075, 076). Too few for a rule.

### House type from the user's rules, no photos (floors, lift, street, neighbourhood; 15 Dec 2026; data/version_test/house_types/rules.py, rule_price.py, rule_factor.py). Types good, prices not better; nothing built in
- On 1,217 different tagged old flats: right type group 79% by the user's rules, 79% with a table per neighbourhood and height. 11+ floors = Kavlashvili / Tukhareli 90%; 9-10 floors late panel 86%; 8 floors City 86%; 1-3 72%; 4-5 only 54% (Khrushchev, City, Leningrad mixed); 6-7 14% (28 flats). Our known flats 18 of 22 (photos + guide: 13 of 22). Stalin has no tag on the site: cannot be checked.
- Same-type ads a flat: median 8 (4 before). Price, 41 old learning flats: today 15/25/37, 9.39; same type with 15+ ads 9.73; with 8+ ads 17/23/34, 10.70 (+1.31, 95% +0.08 to +2.61); half way 10.01. Worse each time.
- By type now: City 5 flats lean +11.6, late panel 7 flats +7.5, Khrushchev 12 +2.3, pre-1921 8 +2.3, Stalin 4 -1.6. A factor per type learned on the other flats: see rule_factor.py.

### Why the full run came out 7.86 against 7.46 (15 Dec 2026; data/version_test/categories/why_worse.py, appraiser_noise.py). No bug: the AI appraiser's run-to-run swing
- Same 143: ads part alone 8.02 -> 8.13; appraiser alone 8.54 -> 9.30 (within 5%: 56 -> 43). New ads part + OLD appraiser answers: 65/106/137, 7.39, the best of all mixes. It got worse by as much on the 26 flats without a category, where nothing of ours changed (7.56 -> 8.41), so the category in its brief is not the cause. On the 112 the appraiser alone was 8.43 and 8.92 in two runs of the SAME program (14 Dec); now 8.95.
- So judge a change on the ads part, or with the appraiser's old answers kept; one full run cannot show a change under about 0.5. Averaging 3 runs was already tried (14 Dec): no gain.

### House types and the new version on the 115 locked flats (the user's order, 15 Dec 2026; data/version_test/house_types/locked). Saved prices, totals only; nothing changed because of it
- All: 36/66/96, 11.79 -> new version 43/64/95, 11.81 (+0.03, 95% -0.49 to +0.56; the 34 without a saved grade keep their price). Old buildings (26): 4/10/19, 16.13 -> same type only 8/12/19, 16.02 (-0.11, -1.33 to +1.30). New version + house types 42/64/95, 11.89.
- House types stay out: worse on the learning list, no proven gain here. The categories and the stop stay (the user's grades; level on both lists).

### Full paid run of the updated version on the 115 locked flats (the user's order, 15 Dec 2026; data/blind_results/2026-12-15_0342_holdout.jsonl; score: house_types/locked/full_run.py). Totals only; nothing changed because of it
- Before 36/66/96, 11.79 -> updated 41/68/96, 11.67 (-0.12, 95% -0.83 to +0.59) -> with house types 40/70/96, 11.62 (-0.17, -0.87 to +0.51). As stated: 33/64/96, 12.80 -> 37/64/95, 12.25. No proven change.
- New buildings (89) 32/56/77, 10.52 -> 35/58/78, 10.22. Old (26) 4/10/19, 16.13 -> 6/10/18, 16.63; with house types 5/12/18, 16.41.
- 19 of the 115 miss by more than 20% and carry half of the whole miss.

### Faster price fall for big OLD flats (the user's idea, 15 Dec 2026; data/version_test/categories/big_old.py; saved ads, learning list). Not built
- Old 41 today 15/25/37, 9.39 (old over 100 m2: 14 flats, 12.37, lean +5.0). Steeper curve -20/-25/-30% per doubling: 9.58 / 9.71 / 10.28 (worse: the ads are already within +-35% of the size).
- Extra cut above a start, x(start/m2)^k: from 120 m2 k=0.3 14/28/37, 8.59 (-0.79, 95% -2.40 to +0.57); from 100 k=0.2 8.67; from 80 k=0.15 8.81. Best of 9 variants, the interval crosses 0, within 5% does not rise.
- The gain is apt_033 (220 m2, 3 ads) and new_062 (169 m2) alone: without them see the last lines of big_old.py. New buildings over 100 m2 do not lean (-1.1, 25 flats).

### A second AI corrects the price ONLY on unusual flats (the user's idea, 15 Dec 2026; data/version_test/second_ai/unusual_only.py). Its saved answers of 14 Dec, the 112 only. FAILS, nothing built
- Unusual (fixed before): fewer than 15 ads, attic, half-basement, duplex, extension, whole floor, over 120 or under 45 m2: 26 flats 12/19/26, 7.50 -> corrected 9/12/24, 10.06 (+2.56); half of it 8.18. With low confidence too (56): 7.32 -> 9.41; half 7.71. Few ads only (6): 10.95 -> 13.11. Worse every way.
- The AI had everything the idea asks for (our price, how it was made, facts, photos, 12 closest ads, similar solved flats). Do not repeat.

### new_059 removed; extra cut for old flats of 155 m2+ (the user, 15 Dec 2026; saved prices, free)

- new_059 is out of the test (the user: "something is wrong with it"; known cause: ss.ge and myhome file Guramishvili 196 under different
  neighbourhoods). Learning list is now 157. Backup: data/version_test/two_lists/before_059.
- new_002: the "simple low-rise house" x0.77 tag (the user's "favela" idea, 14 Dec) lives only in data/new_66/next; not in the program
  (locked run no gain, but it touched 0 locked flats there, so untested).
- Old flats 155 m2+ (data/version_test/categories/big_old_155.py): only 4 learning flats. Flat -15%: all 157 68/113/151, 7.55 ->
  69/115/151, 7.31; apt_033 +29->+10, new_062 +42->+21, new_075 +14->-3, new_065 -13->-26. Picked after seeing these flats, 4 flats:
  not proof. NOT built. The fair check is the locked list (saved prices), only if the user asks.

## Third batch of old ads split: 18 locked, 29 for learning (the user's order, 15 Dec 2026)

- 58 new flats came in from 19:45 on 14 Dec to the reader's stop at 08:51 on 15 Dec (`--first 34100000 --last 36300000`, ~18% of January-July read).
  Read by hand, NOT by the AI; photos not looked at (data/new_58/add.py, checked.json):
  - 4 repeats: of new_060, apt_054 and new_072 (added to their duplicate_listings; with slightly different figures),
    and one ad twice in the batch (same photos).
  - 7 without a usable bank figure: lari not dollars, the seller's or developer's own value, "others here are estimated at", the asking price,
    a figure from before the renovation.
  - 47 good: 17 old buildings, 30 new.
- Split by building (old / new) and size (under 55 m2 / 55-90 / over 90), at random within each group (draw.json): **18 locked, apt_202-219**
  (7 old, 11 new; 4 small, 9 mid, 5 big; none weak), so **the locked list is 133**; **29 to learn from, new_083-111** in the main files
  (10 old, 19 new; 6 small, 13 mid, 10 big). The 4 weak ones are all in learning: new_090 (three-line ad, may be a whole small house),
  new_100 and new_111 (a big attic that the figure may include), new_106 ("the old bank appraisal").
- This time the draw came before the user saw any ad. Never name the locked ones.
- Elia added to KA_NAMES. Photos saved (new_111: 5 of 6). Not priced. Copies of the files before the change: data/new_58/backup.

### Full run on the 74 learning flats (the user, 15 Dec 2026; data/blind_results/2026-12-15_1415.jsonl, about $3.30)

- All 74: 24/47/68, mean 9.18, lean +3.2. The 45 priced before: 17/31/42, 9.01 -> 16/31/42, 8.96 (-0.05, 95% -0.39 to +0.24): same.
  The 29 new: 8/16/26, 9.53. (The tuned 112 in the last full run: 51/82/109, 6.97.)
- Weak: old buildings 27 flats 11.95 (new 47: 7.59); over 90 m2 10.79; unfinished 8 flats 11.92. Confidence high 11 flats 5.02, others 9.91.
- Lean is too high: 19 of 27 misses over 10% are too high.
- First tries to sign in failed (Google profile gcloud-sasha had expired; .env points there, not ~/.config/gcloud). Fixed by the user.

### Pre-1921 houses: high vs low building quality (the user, 15 Dec 2026; data/version_test/pre1921, about $1.42)

The user: new_090 and new_078 are low-quality pre-1921 houses, new_074 high quality, new_083 low quality but renovated.
- Photo check (grade.py, Flash Lite) grades the BUILDING only: windows, facade, entrance/stairs, yard, damage, shared
  facilities, overall high/low. On ours (3 looks): 090 low, 078 low, 074 high (agree with the user); 083 high (the user: low).
- 880 of 1,000 random likely-pre-1921 market ads graded (120 gone). Asking $/m2 against old ads of the same area,
  renovation and size band, floor taken out (measure.py): high +2.1% (282), low -2.9% (279): a gap of only about 5%.
  Strong signs are premiums: yard good +15.7% (128), facade good +10.1% (152), entrance good +5.7% (118).
  Poor: yard -5.0%, entrance -4.7%, windows -8.6% (28), shared bathroom/kitchen -5.0% (56).
  Ground floors: high +4.3% (83), low -4.5% (105): a high-quality house's ground floor does not ask the -13% Italian-yard cut.
- So the market gap cannot explain new_090 +32% or new_078 +18%. Not built.

### Pre-1921 by BUILD CLASS: ceilings and windows (the user, 15 Dec 2026; data/version_test/pre1921/grade2.py)

The first check (grade.py) judged wear and was wrong (the user: 25726898 tall windows, Sololaki, called low). grade2 judges only
ceiling height, windows and fixed details, "high or low class when it was built". The user checked 50 random ads: about 90% right.
- Ours, 3 looks: new_090 low, new_078 low, new_074 high, new_083 low (all as the user said). Tuned: 002 high, 008 low, 043 high,
  050 high (2 of 3), 061 low (2 of 3), 066 high, 067 unclear, 078 low.
- Market (all 878 graded, about $1.45 for both checks; measure2.py): high +1.5% (447), low -3.1% (293), so about a 4.6% gap; no fixed details -13.7% (65), small windows -8.9% (28). On 400 first: high +1.6%, low -2.5%. Low ceilings -12% (12), small windows -12% (13),
  no fixed details -14.5% (24): only the extremes ask much less.
- The user expects 20%+. On our 12 pre-1921 flats (saved prices; mean miss learning 4 / tuned 8): today 19.0 / 3.3;
  low class -4%: 17.3 / 3.1; -10%: 14.8 / 4.4; -20%: 13.6 / 8.3 (new_090 +32->+5, new_078 +18->-6, but apt_061 +3->-18,
  apt_078 -2->-22, apt_008 +8->-13, new_083 -17->-33). Yard cut only for low class: apt_066 (high, run-down yard) 0 -> +15.
- So no single gap fits: the low-class learning flats want about 20%, the low-class tuned flats about 0. Not built.
- Cut from the area's mix (the user: "70% high, 30% low ... cut from there"; mix_cut.py, free). Renovation and size held:
  all areas high +1.5%, low -3.1%, 60% high -> cut for low -2.7%. Chugureti -5.2%, Sololaki -4.4%, Mtatsminda -4.3%,
  Vera -16.2% (20 low ads), Saburtalo/Didube/Abanotubani/Avlabari about 0. Raw medians (renovation not held) 2,067 vs 1,750 $/m2.
  On our 12: mean miss 8.5 -> 8.2 (low cut only; 3 better, 3 worse) -> 8.4 (+ high premium; 4 better, 5 worse, 2 same). Not built.
- Class cut by renovation (the user: "renovated needs different cut and unrenovated different cut"; class_by_reno.py, free).
  Old centre (Sololaki, Mtatsminda, Chugureti, Vera, Abanotubani), from the mix: low class NOT renovated (myhome old renovation
  or needs repair) -7.3% (76 low ads; low -8.0%, 95% -15 to -2), renovated -2.2% (125). All areas: -3.7% / -0.8%.
  On our 12 (renovated = mean category 4+): mean miss 8.5 -> 7.5, 4 better, 2 worse: new_078 +18->+9, new_090 +32->+22,
  apt_008 +8->+6, apt_061 +3->+2; apt_078 -2->-10, new_083 -17->-18. Best version so far; numbers from the market, not from
  our bank values. Not built yet: needs the class check on every old flat (photos) in the program, then a learning run.
- BUILT 15 Dec 2026 (the user's yes): photos.subject_house_class (3 looks, Flash Lite; old buildings of up to 5 floors),
  estimate.house_class_factor (HOUSE_CLASS_CUT), tools.estimate_price(house_class=...), read_listing gives it, blind_test
  caches it in data/photo_house_class_subjects.json. PRICING.md explains the whole scheme in plain words.
  Full run, 74 learning flats (data/blind_results/2026-12-15_1550.jsonl, about $3.40): 24/47/68, 9.18 -> 23/48/68, 9.05
  (-0.13, 95% -0.76 to +0.43: not proven). Cut on 5: new_078 +18->+6, new_090 +32->+21, new_062 +40->+36, new_083 -17->-18,
  new_046 -5->-11. Old buildings 11.95 -> 11.05. Flats without the cut 8.25 -> 8.38 (run-to-run swing).
- FIXED 15 Dec 2026: the photos alone called new_062 (tagged Khrushchev) and new_046 (5-storey block, Saburtalo) pre-1921;
  the user caught it. Now the ad's words go first (estimate.pre_1921_from_words: a Soviet project in text or tag = no,
  Italian/Tbilisi yard = yes), photos only in the old centre. Re-scored from the 1550 run (no new run): the cut stays on
  new_078, new_090, new_083 only; 74 flats 9.18 -> 9.02, 24/47/68 -> 23/49/68. Not proven (run-to-run swing on the other
  71 flats was 8.64 -> 8.79).
- LOCKED run at the user's word, 15 Dec 2026 (data/blind_results/2026-12-15_1625_holdout.jsonl, 133 flats, about $6),
  totals only: with the house-class cut 48/78/107, mean 11.69; without it 48/78/107, 11.67. The cut touched 3 locked
  flats: 1 better, 2 worse. Keep or remove: the user's call.
- STREETS, 15 Dec 2026 (the user: "WE NEED BIG FIX FOR SS.GE AND MYHOME.GE STREET COMPATIBILITY"): ss.ge flats were priced
  with no street factor when ss.ge's spelling differed from myhome's (43 of 74 learning flats). streets.match compares
  surname (genitive dropped), initial, quarter/microdistrict numbers and lane/slope/street; tools.estimate_price uses it
  (streets.find_street). scripts/ss_streets.py matched all 1,212 ss.ge streets from the saved ss.ge ads into
  data/ss_myhome_streets.json: 87% of ss.ge ads get their myhome street in the same neighbourhood (37% before). The user
  checked 50 random matches: "looks good". Not used yet: streets myhome files under a neighbouring area (5% of ads) or
  only in another district (1%): the user's call. Rough re-score of the 1550 run, learning: 9.02 -> 9.01; no new run yet.
- Full run with the street fix, 74 learning flats (data/blind_results/2026-12-15_1739.jsonl, about $3.40): 24/49/70,
  mean 9.14, against 23/49/68, 9.02 (1550 re-scored with the fixed pre-1921 rule). Change +0.12 (95% -0.48 to +0.71): no
  gain. The 37 flats that newly got a street: 9.85 -> 10.26; the other 37: 8.19 -> 8.02 (run-to-run swing). Helped:
  new_080 +9->0, new_104 +25->+18, new_102 -10->-4, new_090 +21->+17. Hurt: new_073 -1->-6, new_085 0->-4, new_025 0->-4,
  new_014 -11->-14, new_103 +7->+11. Keep or remove: the user's call.
- OLD HOUSE TYPES, sorted with the user (15 Dec 2026; data/version_test/house_types/old_flats_types.json, 51 old flats:
  27 learning, 24 tuned). The user marked Stalin-era: new_064, new_046, new_075, new_105, apt_044, apt_061, apt_036; apt_067
  pre-1921 yard, apt_103 Khrushchev, new_052 unknown ("main benefit of Stalin is high ceilings"). Misses by type, latest
  runs: Stalin 7 flats avg 6-7%, lean +2 (already about right); late panel learning 7 of 8 over 10%, both directions;
  pre-1921 learning 3 of 4 over 10%, both directions. Outer vs central mass Soviet blocks: learning outer +7.1 / central
  +0.1, tuned outer +0.5 / central +9.1: the lists disagree, no case for an outer cut. Nothing built.
- Why outer mass Soviet blocks lean +7.1 (learning) but +0.5 (tuned) (15 Dec 2026): nothing is applied only to tuned flats
  (blind_test treats the lists alike; hand_facts_112.json is not read by pricing). The gap is already in the plain ads
  median (learning +7.7, tuned +0.2) and in the AI appraiser (+5.8 / -3.5); street factors are small on both. Part is the
  general tuned-list edge (whole list lean -1.5 against +2.4: constants were set on the 112). When the bank figure was
  posted shows no pattern. With 10 flats a side, 5 learning flats make the gap (new_043, 070, 019, 095, 107).
- Without the AI appraiser (15 Dec 2026, free re-score: estimate / appraiser factor). Learning run 1739: 24/49/70, 9.14
  -> 24/49/69, 9.38 (+0.24, 95% -0.21 to +0.70). Learning run 1550: 23/48/68, 9.05 -> 19/48/68, 9.90 (+0.85, +0.33 to
  +1.37). Tuned 0208: 6.97 -> 7.11 (+0.14). Worse without it in every run, mostly on old buildings: the appraiser stays.
- Without the AI appraiser, LOCKED list (the user asked, 15 Dec 2026; totals only, free re-score): run 1625 (133):
  48/78/107, 11.69 -> 48/73/109, 12.50 (+0.81, 95% +0.35 to +1.31); run 0342 (115): 11.67 -> 12.49 (+0.82). Old
  buildings lose most (16.4 -> 18.4). Same answer as the learning list: the appraiser stays. Nothing changed.
- WHERE WE FAIL, learning 1739 and tuned 0208 (15 Dec 2026; scratch script fail.py, free). Misses over 10%: learning
  25 of 74, tuned 30 of 112. Traced to the step: learning 11 "ads fine, our corrections pushed it off", 7 "ads already
  off, not fixed", 6 "corrected but not enough"; tuned 15 "corrected but not enough", 9 "pushed off", 5 "already off".
  Old buildings: raw asks lean +6.7 (L) / +6.4 (T) above the bank; our corrections cut the miss on tuned (12.5 -> 7.6) but
  not on learning (12.1 -> 12.9): they fit the tuned list. New buildings: the white/black-frame raise (+20..+66% on about
  half the ads) helps on average (14 -> 8.5 both lists) but flat by flat overshoots or falls short. Old flats needing
  full renovation (cat 2) rank above white frames in the table, so frame ads are raised for them (new_043 +15, new_107
  +13, new_075 +12). Flags comparables_disagree / building_unidentified: 12.3 / 10.7 against 7.4 / 7.9 (learning).
- Lower bank factor for OLD flats (the user's idea, 15 Dec 2026; free re-score, new buildings stay 0.94). Learning 1739:
  0.93 9.02 (-0.12), 0.92 8.93 (-0.21, 95% -0.51 to +0.08), 0.91 8.84, 0.90 8.78 (-0.36, -0.95 to +0.22), 0.88 8.74.
  Learning 1550 the same. Tuned 0208: 0.93 +0.02, 0.92 +0.07, 0.90 +0.22, 0.88 +0.42 (worse). Old-flat lean reaches 0 at
  about 0.91 (learning) and 0.925 (tuned). No proven gain on either list yet; not built, the user decides.
- Same test on the LOCKED list (the user asked, totals only): run 1625 (133, 33 old): 0.92 11.69 -> 11.54 (-0.15, 95%
  -0.33 to +0.03), within 5% 48 -> 52; 0.90 11.46. Run 0342 (115): 0.92 -0.17, 0.90 -0.29. Old-flat lean at 0.92: +1.4
  learning, -0.4 tuned, -0.9 / +1.3 locked. Suggested 0.92 (not 0.90: tuned worse, old flats lean low). User decides.
- BUILT (the user's yes, 15 Dec 2026): estimate.APPRAISAL_FACTOR_OLD = 0.92 for old buildings (appraisal_factor()); new
  stay 0.94. Test test_an_old_building_gets_the_lower_bank_factor. PRICING.md updated. The 8 Dec check flat "sab" (old,
  Nutsubidze plateau) now -7.6% (was -5.6%), outside test_bank_appraisal_within_6_percent; "chu" +3.2 -> +1.0.
- The 8 Dec 3-flat check widened to 8% (the user: "widen the check of course"): test_bank_appraisal_within_8_percent. 114
  tests pass. With 0.92 (re-scored): learning 8.9% (25 over 10%), tuned 7.0%. Still weak: building_unidentified
  (learning 10.1, lean +6.6), comparables disagree (12.1), old 10.6 (15 of 27 over 10%), pre-1921 learning 4 of 4.

## Fourth batch of old ads split: 4 locked, 12 for learning (the user's order, 15 Dec 2026, evening)

- 23 new flats came in from the reader's restart at 14:03 to 21:33 on 15 Dec (reader still running, `--hours 24`). Read by hand, NOT by the AI
  (data/new_batch4/add.py, checked.json):
  - 4 repeats, by text or photos: of new_107, apt_071, apt_093 and new_023 (bank figures a few % apart);
    added to their duplicate_listings.
  - 3 without a usable figure: a 2024 valuation (the word filter misread it), an agency's "market valuation", and an unnamed figure for a
    duplex with an attic of the same size.
  - 16 good: 5 old buildings (all over 90 m2), 11 new.
- Drawn by building and size before the user saw any ad (draw.json): **4 locked, apt_220-223** (1 old, 3 new; 1 small, 1 mid, 2 big), so
  **the locked list is 137**; **12 to learn from, new_112-123** (4 old, 8 new). Weak, in learning: new_112 ("valued at" a figure, no bank named).
- Photos saved. Not priced. Copies of the files before the change: data/new_batch4/backup.
- Bank-to-ads ratio per area (the user's idea, 15 Dec 2026, evening; free, saved runs 1739 / 0208 with 0.92 for old):
  the two lists disagree on which areas the bank values lower (neighbourhoods 6 with 3+ flats on both: correlation
  -0.43; districts 5: +0.24). Ratio learned on one list, applied to the other: worse every time (neighbourhood +0.12 /
  +0.24, district +0.21 / +0.46, neighbourhood x building +0.05 / +0.14). As in the 114-flat leave-one-out test of
  Dec (38-45 within 5% against 43). The gap left after similar ads + street is per flat, not per area. Not built.
- FIX (15 Dec 2026, the user: "there should be 12 more apartments in learning"): new_112-123 had `tuned: true` (data/new_batch4/add.py
  built their entries through build_bank_dataset.py, which marks every apt_001-120 as tuned before they were renamed new_). The mark
  is removed: they are on the learning list. Backup: data/new_batch4/backup/bank_valuations_before_tuned_fix.json. Not priced yet.
- Most common misses, 5-20% (the user, 15 Dec 2026: "ignore biggest misses, focus on most common"; free, runs 1739 / 0208, 0.92 old):
  learning 46 of 74, tuned 60 of 112. They sit in every group at about the same rate (new/old, renovated/frame, size, street or
  not, confidence low or not: 50-78%), so no group rule reaches them. Typical size: 0.5-1.5 renovation steps ($100/m2) from the bank
  (learning 50%, tuned 37%). Corrections moved them toward the bank 22 / away 18 (tuned 37 / 20); AI appraiser helped 18 / hurt 21
  (tuned 25 / 28). Photo looks agreeing: learning 7.9 vs 10.5 when they differ by one, tuned the opposite (7.9 vs 5.4). Tuned misses
  lean low (41 of 60), learning even (24 high, 22 low).
- Run 2026-12-15_2213 (the user's yes, 15 Dec 2026): the 12 new learning flats new_112-123 priced (0.92 old built in). The 12: 6 within
  5%, 0 at 5-10%, 5 at 10-20%, 1 over 20%; mean 10.4, lean +1.0. Whole learning list (74 from run 1739 re-scored at 0.92, plus these
  12) = 86: 29 / 55 / 80 within 5 / 10 / 20%, mean 9.14, lean +1.5. Baseline for the next change on the learning list.
- 10-20% misses -> 5-10% (the user's new priority, 15 Dec 2026). Learning 86: 25 flats at 10-20% (17 high, 8 low). Traced:
  7 had ads within 10% and our renovation step pushed them out (many white/black-frame ads raised to a renovated flat);
  about 7 were pushed low by size/floor corrections (big old flats, small flats, first/top floors); the rest the ads were
  already off. Smaller renovation steps, free re-score (steps.py; old -100..-250, white -250..-450, black -400..-650):
  learning best 9.14 -> 8.91 but tuned 7.04 -> 7.3-7.8, and each one moves about as many flats out of 10% as in.
  One at a time: white -300 learning -0.16 (95% -0.69 to +0.33), tuned +0.52; black -500 0.00; old -150 -0.17 (-0.41 to
  +0.07), tuned +0.10. The lists disagree: no step change. Size exponent was already swept in Dec (no gain).
- 10-20% learning flats read one by one against ad text and photos (15 Dec 2026, free). Possible wrong facts, all waiting for the user:
  - Grades by eye (sheet data/version_test/grade_review/mid_misses/grades_to_check.jpg): new_104 graded 5 partly from staged renders
    (real photos: bare concrete ceilings, tube lights, laminate; 3-4?): +18.4 -> +13.7 at 3; new_123 4 -> 2-3 (old wallpaper, old
    parquet, ad "old renovation"): +17.0 -> +11.8 / +14.6; new_019 4 -> 2-3 (old parquet and doors, plastic ceiling panels): +12.2 ->
    +7.3 / +9.8; new_043 2 -> 1 (grader's own words: peeling ceilings, damaged parquet, dilapidated kitchen; ad "needs renovation"):
    +12.9 -> +3.4.
  - Area: new_119 106.14 m2 = 100.14 living + 6 m2 drying room: +15.1 -> +10.1; new_078 60 m2 in the ad, 51 m2 in the registry (new
    extract pending): +11.2 -> -1.8. But new_014 (147 with extension, 127 in registry) is already -16% at 147: no general rule yet.
  - Garage/parking included: new_065 (-16, "with basement and garage"); on tuned apt_113 -11, apt_096 -9, apt_047 -6.5 too low,
    apt_029 +2.5. Optional ("can be bought") ones are not this. Not priced today.
  - new_061: building under construction, ad says white frame, photos show bare blocks (read as black frame): -11.9.
  - Steps tried and dropped the same day: smaller renovation steps (lists disagree).
- The user asked for the locked test of these fixes (15 Dec 2026). Rules written on learning + tuned text only, then frozen
  (scratch factrules.py): (1) area: use the ad's own smaller living or registry area. On learning it already fails: it also
  catches new_063 ("internal 47 m2" + 16 m2 balcony; the bank counted 63): -4 -> -25%; learning 9.14 -> 9.22. Not taken to the
  locked list. (2) Own garage or parking sold with the flat, +$10,000: learning 1 flat 9.14 -> 9.10, tuned 4 flats 7.04 -> 6.93
  (50/81 -> 51/82). Locked: touches 0 flats in runs 1625 and 0342 (17 locked ads name parking somehow; not looked at), so the
  locked list cannot judge it. Grade fixes: no rule yet; a fair test needs a changed grader and re-grading every list's photos.
- CHECKLIST GRADER (the user's yes, 15 Dec 2026; data/version_test/grader2/grader2.py; not in the program). The AI says per part
  (floors, walls/ceilings, kitchen, bathroom, doors/windows) renovated / old but whole / decayed, plus 3 yes/no questions; code applies
  the user's rules (2+ decayed -> 1, most parts old -> 2, else 4, cheap/bad taste 3, better and <=1 dated sign 5, design idea 6). One
  wording fix after 6 visible flats (decay = damage in more than one spot; renders ignored; structural damage inside the flat only).
  All 291 graded flats re-graded (873 Flash Lite calls, 11.3M tokens in, 1.2M out).
  - Pure checklist: old flats right (by-eye old-but-livable / needs renovation 15 of 15, today 5), but modern flats graded down
    (agree 15 of 42, today 27). Prices (free re-score, AI appraiser held fixed): learning 9.14 -> 8.77, tuned 7.04 -> 7.57, locked
    11.54 -> 11.35 / 11.50 -> 11.34.
  - Mix (the checklist decides old or renovated; when both say renovated, today's grade): by-eye agreement 68 of 88 (today 63), old
    flats 15 of 15, all 4 user-confirmed flats right. Learning 9.14 -> 8.68 (-0.46, 95% -0.85 to -0.13; 29/55 -> 30/57), tuned 7.04
    -> 7.25 (50/81 -> 45/81; lean -1.9 -> -2.6), locked 11.54 -> 11.48 and 11.50 -> 11.50 (totals only). 5 tuned flats called
    standard by eye are old by the checklist (apt_014, apt_040, apt_095, apt_113, apt_115; sheet disputed_5.jpg), the user to judge;
    without them tuned +0.16. Waiting for the user.
- BUILT the grader mix (the user's yes, 15 Dec 2026): photos.USE_CHECKLIST, Checklist, checklist_category, mix_categories;
  subject_category runs today's 3 looks then the checklist's 3 and mixes. data/photo_categories_subjects.json re-saved with the mixed
  grades (backup data/version_test/grader2/photo_categories_subjects_before_mix.json). 117 tests pass. PAID learning run 2258 (86):
  29/55/80 -> 30/58/84, mean 9.14 -> 8.47 (-0.66, 95% -1.24 to -0.18). The 12 flats whose grade changed 13.8 -> 9.4; the other 74
  8.38 -> 8.32 (run-to-run noise). New learning baseline: run 2258. Tuned not run (free re-score said +0.21 there).
- Experiments (scientist round, 15 Dec 2026, free, saved runs): E1 valuation date: every learning and tuned flat is from 2026
  (no older valuations to adjust). E2 too-extreme prices: slope of log(bank/m2) on log(ours/m2) 1.015 learning, 0.998 tuned: no
  shrink needed; distance from the neighbourhood level does not predict the miss (corr -0.06 / -0.07).
- Experiments, continued (free; learning = run 2258, tuned = 0208): E3/E4 which ads count (weighted median): by size, same renovation
  tag, same height class, all three, newest half of ads: none helps both lists (best learning -0.12, tuned +0.27). E5 global knobs:
  AI weight 0 / 0.15 / 0.35 / 0.5 and street factor power 0.5 / 1.5: all within noise on learning, the current values are at or near
  the best (street x1.5: learning -0.03, tuned -0.19, not proven). E6 answer key: every learning figure is "stated". E7 where the
  miss lives: total spread 10.7%; our run-to-run noise 0.6%, ads sampling 2.2%, the rest ~10.5% is the flat itself differing from
  its ads. E8 a ridge model on 20 facts + district learnt on one list, tested on the other: worse every time (learning +0.15..+0.26,
  tuned +0.24..+1.78): the leftover miss is not in the facts we hold. Gains now come from correcting wrong facts (as the grader did)
  and from new information; 86 flats only prove gains of about 0.5 points or more.
- LOCKED confirmation of the grader mix (the user: "Locked only", 15 Dec 2026), run 2311_holdout, totals only. Same 132 flats as run
  1625 (0.92 for old): 52/79/107 -> 46/81/110, mean 11.51 -> 11.45 (-0.06, 95% -0.61 to +0.51), lean +1.0 -> -0.1. The 23 flats whose
  grade changed 10.5 -> 10.6; the other 109 11.72 -> 11.62. All 136 now: 48/84/113, 11.34. No gain on the locked list; the user decides.
- Second LOCKED run with the grader mix (the user: "run it again", 16 Dec 2026), run 0049_holdout, totals only. Same 133 as run 1625:
  52/79/108 -> 49/81/110, 11.54 -> 11.61 (+0.07, 95% -0.47 to +0.61); the 23 changed grades 10.5 -> 10.5. All 136 vs first mix run:
  48/84/113 11.34 -> 51/84/112 11.44; run-to-run spread 1.4% per flat, 8 flats moved over 2%. Confirmed: no gain on the locked list.
- New batch from the old-ads reader (the user, 16 Dec 2026): 46 flats not looked at before (the "118" I first gave was wrong: it counted
  reposts). Checked in data/new_batch5/ (candidates.json, photo_repeats.py by photo hashes, sheet1/2.jpg, checked.json): 13 reposts of
  flats we hold (2 learning, 2 tuned, 9 locked), 4 reposts of each other, 4 with no usable bank figure (2 developer prices, 1 valued
  before renovation, 1 "over ... last year"), 25 usable (7 with notes). Waiting for the user's split between learning and locked.
- ADDED (the user: "13 go to learning 12 to locked", 16 Dec 2026): data/new_batch5/add.py (copy of batch 4's, tuned flag stripped from
  the learning entries). Learning new_124-136 (13, the 4 weaker figures among them), locked 12 drawn by old/new and size (seed
  202612161, draw.json). Lists now: learning 99, tuned 110, locked 149. No other flat changed; 117 tests pass. Backups: data/new_batch5/backup/.
  Not priced yet. Bank-valued neighbours for the 99 learning flats: same street 45 without locked figures, 55 with them.
- BANK-VALUED NEIGHBOURS AS COMPARABLES (the user's idea, 16 Dec 2026; free; data/version_test/bank_neighbours/nb_*.py). Pool: every
  graded bank-valued flat, locked included on the user's word (292, 127 locked); never the flat itself or a repost (same id, or area
  within 2.5 m2 with the same floor, street or a bank figure within 4%). Neighbour bank $/m2 corrected for size, floor and renovation
  grade like ads. Alone it is far worse than ours (same street 13.9 vs 6.6, same area 12.6 vs 7.5 on learning; lean +7%, spread 15-19%).
  Blend, settings chosen on learning (lean x0.946, area weight 0.1): learning 8.47 -> 8.35 (-0.12, 95% -0.32 to +0.07), tuned 7.04 -> 7.18
  (+0.14), locked once with settings frozen 11.48 -> 11.41 (-0.08, 95% -0.32 to +0.16). Same building: 1 flat. Neighbours' misses
  follow a flat's own miss only weakly (corr +0.14 learning, +0.15 tuned; halving by them -0.05). NO GAIN: not built.
- THE USER'S SIMILAR-FLAT METHOD (16 Dec 2026, data/version_test/bank_neighbours/sim_test.py; settings fixed by the user, nothing
  tuned): 1-6 most similar bank-valued flats anywhere in Tbilisi (same type, size +-15%, grade +-1, same floor class; locked in the
  pool, never self or repost), moved to the flat's neighbourhood by the ratio of median ad $/m2 (myhome market file, same type,
  corrected to renovated/70 m2/middle floor; 87 cells with 15+ ads), 40% in the comparables step (est x (0.6+0.4 N/Lb)^0.75).
  Found for 70/86 learning, 85/112 tuned, 118/137 locked. Price from similar flats alone: 10.2 vs ours 7.5 (learning), 11.3 vs 7.0
  (tuned), 15.5 vs 10.7 (locked). Blend: learning 30/58/84 8.47 -> 33/61/84 8.18 (-0.29, 95% -0.90 to +0.28); tuned 7.04 -> 7.62
  (+0.58, 95% +0.06 to +1.15, worse); locked 51/84/113 11.48 -> 47/79/114 11.92 (+0.44, 95% -0.16 to +1.07, worse). NOT BUILT.
- BANK / MARKET GAP BY HOUSE TYPE (the user's question, 16 Dec 2026; all 335 priced flats incl. locked on the user's word, every flat
  scored by a factor learned without it; data/version_test/bank_gap/: gap_table.py, gap_groups.py, gap_level.py, gap_fit.py,
  gap_by_house_type.png). Overall bank / our price before the factor: new 0.948, old 0.943.
  Same direction on all three lists: new economy class 0.985 (58), new built 2000-2012 0.999 (21), old Khrushchev 0.894 (13), new
  class unclear in photos 0.916 (42). Lists disagree: Pre-1921 1.002 (20; 0.98/0.94/1.09), City (8). Price level: an apparent squeeze
  (cheap 0.89, dear 1.03) came only from sorting by the BANK's $/m2; by OUR $/m2 it is flat (slope -0.03 new, -0.09 old). Size,
  floor, district: noise. Own ask (174 flats): bank / ask 1.00; Pre-1921 1.09, business 1.06.
  Factor table (old by series, new by class, small groups pulled to their building's mean, k=10), leave-one-out: all 9.22 -> 9.13
  (-0.10, 95% -0.35 to +0.16); learning 8.47 -> 8.37, tuned 7.04 -> 7.09, locked 11.48 -> 11.27. Not proven. Not built; the user decides.
- REJECTED by the user (16 Dec 2026), do not propose again: bank-valued neighbours (same street or area), the user's similar-flat
  method at 40%, lighter first-floor and small-flat cuts for old houses. The 25 new flats: the user wants them in (being priced).
- FULL PATTERN SEARCH (the user: "do proper investigation", 16 Dec 2026; data/version_test/bank_gap/gap2-4.py, gap2.out). All 335
  priced flats, 17 dimensions (house series, class, era, renovated or not, grade 0-6, ad condition, size, rooms, floor, height, our
  price level, district, bank, seller, site, AI move, street factor). Steady (15+ flats, beyond luck, same side on every list):
  we are too LOW on new economy -4.5%, new 2000-2012 -5.9%, new first floors -8.1%, old renovated -6.3%, Pre-1921 -8.2%, Old Tbilisi
  -7.8%, Isani-Samgori -3.9%, new cheapest quarter -3.5%; too HIGH on new not renovated +5.0%. Each alone, leave-one-out: best -0.22
  (new class); most +0.1 to +0.2 (worse). All at once, learned on two lists, tested on the third: best -0.13, weaker pulling worse.
  Every house type its own factor, no pulling: 9.22 -> 9.33 (worse); pulled by 10 flats: 9.06 (-0.17, 95% -0.42 to +0.08);
  only new economy x0.978 (instead of 0.94): 9.09 (-0.14, 95% -0.30 to +0.03), better on all three lists
  (learning 8.47 -> 8.30, tuned 7.04 -> 6.95, locked 11.48 -> 11.33). Nothing built; the user decides.
- KEPT (the user, 16 Dec 2026): the grader mix stays in the program (photos.USE_CHECKLIST = True).
- The 25 new flats priced (16 Dec 2026, runs 0220 and 0224_holdout): 13 learning 5/7/10, mean 12.46; all learning 99: 35/65/94, 9.00. Locked totals: 12 new 4/5/10, 12.12; all 149: 55/89/123, 11.53. Restore point: tag best-2026-12-16, data copy data/snapshots/2026-12-16_best/ (147 MB, local).
- RAW GROUP CORRECTIONS (the user's order, 16 Dec 2026; data/version_test/bank_gap/raw_fix.py; table from learning 99 + tuned 112,
  locked left out). Corrections: new economy x1.039, new 2000-2012 x1.058, new first floor x1.101, pre-1921 x1.072, Old Tbilisi
  x1.061, new cheapest quarter (under $1,488/m2 before the factor) x1.050 [+ within luck: old renovated x1.036, Isani-Samgori x1.016].
  Stacked (all 9): learning 9.00 -> 8.89 raw / 9.28 fair, tuned 7.04 -> 7.61 / 7.83: WORSE (overlaps add up). 6 rows stacked:
  learning 8.74 / 9.00, tuned 7.53 / 7.71. 6 rows, only the biggest per flat: learning 35/65/94 9.00 -> raw 40/69/94 8.45, fair
  40/68/94 8.60; tuned 50/81/110 7.04 -> raw 49/82/110 6.98, fair 46/81/110 7.15. Not built; locked not checked.
- LOCKED CHECK of the raw group corrections, biggest one per flat (the user asked, 16 Dec 2026; raw_fix_locked.py; corrections
  frozen from learning + tuned; totals only): all 149 locked 55/89/123, 11.53 -> 51/88/123, 11.50 (-0.03, 95% -0.56 to +0.51),
  lean -0.0 -> +2.1. The 57 locked flats it touches: lean -4.8 -> +0.7 (the groups really are priced low), mean miss 9.88 -> 9.79.
  NO accuracy gain on locked: not built.
- EACH CORRECTION ON ITS OWN (the user, 16 Dec 2026; data/version_test/audit: rescore.py re-prices saved runs offline, all
  16,209 ads re-adjusted to the dollar, prices within 0.3% of saved; audit.py, combined.py; learning 99 = runs 2258+0220,
  tuned 0208 apart). Switched off one at a time, learning mean change: Italian yard -0.22 (4 flats, proven), economy -0.22
  (14, not proven), poor build -0.11 (2), duplex -0.07 (1), extension -0.07 (1), normal light -0.06 (3), terrace -0.04 (1),
  studio -0.01 (11): these do not earn their place on learning; every one is WORSE on tuned. Keep (switching off is worse
  on learning): attic +0.19, pre-1921 cut +0.15, 2013-2019 +0.12, business +0.07, bright +0.04, dark +0.01, Soviet cap
  +0.01. No learning flat: run-down yard, own garden, low quality, premium. Facts of every touched flat checked (yards,
  duplex "2 storeys", extension "147 with extension, registry 127", poor build 3/3 votes): all right.
  Together, the 7 without economy: learning 34/67/93 9.00 -> 37/70/93 8.42 (-0.58, 95% -0.97 to -0.25); tuned 49/81/110
  7.10 -> 45/81/110 7.45 (+0.35, -0.01 to +0.76). With economy (8): learning 8.49, tuned 7.59. Nothing changed yet.
- ALL-FLASH-LITE RUN ON LOCKED (the user, 16 Dec 2026; separate copy, every AI step on gemini-3.5-flash-lite, the locked
  flats' saved AI answers redone; results data/version_test/flash_lite/). Totals only. 146 of 149 priced (2 failed because
  the Flash Lite agent never called the pricing tool, 1 network error). Same 146 flats: today 53/86/120, 11.68 -> Flash
  Lite 39/80/119, 13.37 (+1.70, 95% -0.09 to +3.83), lean +0.1 -> +2.5. New buildings 10.32 -> 12.71, old 15.67 -> 15.34.
  Damage: renovation level changed on 28 (13.35 -> 18.99), street the agent found changed on 17 (9.78 -> 15.17), era
  changed on 66 (11.56 -> 13.73), class on 35 (14.31 -> 16.41); grader mix (already Flash Lite) fine. Not adopted.
- GEMINI 4 CARBON ON THE 20 WORST LEARNING FLATS (the user, 16 Dec 2026; data/version_test/carbon). Every AI step on
  gemini-4-carbon ($4 in / $20 out per 1M; 3.8 Flash $0.75/$3.75), all saved AI answers of the 20 redone, against a rerun of
  the same 20 with today's models done the same way. Today 0/0/15, 20.82; rerun 0/1/12, 20.62; Carbon 0/1/11, 19.94.
  Carbon vs rerun -0.68 (95% -2.57 to +1.24): within luck; closer on 8, further on 6. Carbon grades stricter (grade lower
  on 6, level modern -> standard on 4): helps flats priced too high, hurts those priced too low (lean -1.8 -> -2.8). Not adopted.
- REMOVED (the user, 16 Dec 2026): the 8 discounts that made the learning flats less accurate. In the code they are set
  neutral with a note: studio (BEDROOM_FACTOR {}), Italian yard and normal-light first floors (= ordinary first floor 0.93),
  economy class (gone from CLASS_FACTOR), duplex 1.0, extension 1.0, terrace (TERRACE_WEIGHT 1.0), poor build
  (tools.POOR_BUILD_CUT False; blind_test.POOR_BUILD False). 117 tests pass (4 tests changed to match). Re-priced saved runs
  with the new code: learning 34/67/93 9.00 -> 37/70/93 8.49; tuned 49/81/110 7.10 -> 44/81/110 7.59; LOCKED (the user
  asked; totals) 55/89/124 11.48 -> 59/88/125 11.26 (-0.22, 95% -0.78 to +0.38). With economy kept (7 removed): learning
  8.42 (proven), tuned 7.45, locked 11.22. Paid full locked run: waiting for the user's yes. Not committed.
- LOCKED CLOSED (the user, 16 Dec 2026: "dont touch locked out flats any more"): the paid locked run above is cancelled;
  no locked runs, re-scores, totals or lists until the user reopens them. Everything is scored on learning, tuned apart.
- TERRACE FROM 30% (the user, 16 Dec 2026): TERRACE_FREE_SHARE 0.30, TERRACE_WEIGHT 0.15. Re-measured on 95 new-building
  market ads whose text gives the outdoor m2 inside the total (data/version_test/terrace_basement/market_parts.py and
  curves.py): 10-20% -5%, 20-30% -2% (within luck), 30-40% -18%, over 40% -22%; old buildings no drop (19 ads). Best fit
  from 30% is weight 0.15 (the old 20%/0.30 fits a little better). Learning unchanged 8.49 (no learning flat is over 30%);
  tuned 7.59 -> 7.53 (one flat much closer). The old rule (20%, 0.30) would now give learning 8.45 (one flat closer)
  and tuned 7.55: with the other 7 discounts gone, that flat sits higher and the cut helps it.
- BASEMENT RULE (the user, 16 Dec 2026): basement m2 inside the listed area count 0.75 (BASEMENT_WEIGHT,
  estimate.basement_factor). Read by a new Gemini 3.8 Flash reader (description_facts.basement_part, own cache
  data/basement_parts.json, so the saved outdoor readings stay). Market ads stating it are too few (30). Of 22 learning and
  tuned texts naming a basement or storeroom, 2 give living + basement = total (new_091 6 of 80, apt_044 29.45 of 93.59),
  2 very likely (new_136 50 of 115, apt_109 10 of 70); the rest are extra, shared, or give no number. Offline: clear 2 only
  learning 8.49 -> 8.48, tuned 7.53 -> 7.45; with the likely 2 learning 8.33, tuned 7.48. The reader is not yet run
  (needs a yes: ~2 cents for the 22 texts). 118 tests pass. Not committed.
- BASEMENT READER RUN (the user said yes, 16 Dec 2026; 22 learning and tuned texts, ~2 cents): it read new_091 6 m2 and
  apt_044 29.45 m2 and left the other 20 empty (also new_136 and apt_109, whose text does not say the basement is inside).
  So the rule as built: learning 8.49 -> 8.48, tuned 7.53 -> 7.45 (data/version_test/terrace_basement/reader_22.json).
  In a full run the reader also gets the research notes, so it reads each flat once more (a few cents).
- LOCKED CHECK of the two new rules (the user asked, 16 Dec 2026; totals only, nothing changed because of it): terrace
  from 30% moves 1 flat closer: 59/88/125 11.26 -> 59/89/126 11.14. The basement reader read the 13 locked texts that
  name a basement (~1 cent): none counts it inside the listed area, so the basement rule changes no locked flat.
- WHY ORDINARY FLATS MISS (the user, 16 Dec 2026; learning, tuned apart; data/version_test/ordinary). Ordinary = none of:
  first floor, attic, half-basement, duplex, extension, whole floor, terrace over 30%, basement in area, under 35 or over
  150 m2, pre-1921, old house of 1-3 floors. They make ~70% of the misses over 10% (learning 20 of 29, tuned 22 of 30).
  Step by step on the 75 ordinary learning flats: comparables only 26/51/67 8.71 -> + street 30/52/71 8.12 -> + AI
  31/55/72 7.66 (AI alone 7.98); tuned 8.48 -> 7.42 -> 7.31. Every step helps; most of the miss is already in the ads'
  level. The biggest ordinary misses have many ads that agree (spread 10-25%) and the AI agrees with them, so the bank
  differs for something we don't see. No flat was valued twice, so the bank's own variation can't be measured.
  Groups (learning / tuned): top floor 14.3 / 5.5, Isani-Samgori 9.4 / 7.5, 15-30 ads 12.4 (10) / 14.3 (3), renovation
  in progress +30 on 2 learning flats; new buildings lean +4.2 on learning, -0.6 on tuned. Nothing consistent in both lists.
- DETAILED ADS (the user, 16 Dec 2026: the product will ask owners for detailed listings; data/version_test/detailed).
  Detail score = text length, facts covered (17 kinds), fields filled, photos. Most detailed third vs least: learning
  9.80 vs 8.39, tuned 8.21 vs 8.01; within 5% 34% vs 44% (both lists). Ads covering more facts: 7.17 vs 8.56 (95% -3.40
  to +0.62, luck). With today's program, more detail does not make us more precise: it uses few of those facts.
- WHICH AD FACTS DOES THE BANK PAY FOR THAT WE IGNORE? (the user, 16 Dec 2026; data/version_test/detailed/facts.py).
  42 facts read from the ad texts and fields (heating, windows, ceilings, floors, furniture, appliances, papers, view,
  sun, metro, parking, lift, bathrooms, layout, renovation words, Soviet series...); our signed miss with vs without.
  Nothing is beyond luck in both lists. On learning only parquet (4 flats, -7.7%; tuned 1 flat). Closest to a signal:
  "isolated rooms" -3.9 learning (16), -4.1 tuned (15); pooled -3.8 (95% -7.4 to -0.4), but one hit in 42 tries is
  what luck gives. Furniture, appliances, new-renovation words, metro, lift, 2+ bathrooms: -1 to -2%, all luck.
  Many facts are too rare in today's ads to judge (designer renovation, ceilings, windows, year built: 0-4 flats).
  The blind texts carry no owner/agency words. Nothing built.
- CAN WE TELL OVER- FROM UNDER-PRICING BEFORE THE BANK? (the user, 16 Dec 2026; data/version_test/direction). 19 signals
  known at pricing time (AI vs ads, street factor, ads used and spread, old/new, grade, graders disagreeing, size, floor,
  building height, our $/m2, unusual flat, photo confidence, district). None is beyond luck in either list (all |r| <=
  0.19). A small model trained on one list guesses the direction on the other right 37-45% of the time (a coin: 50%), and
  correcting by it makes prices worse (tuned 7.45 -> 8.10-9.40; learning 8.48 -> 8.59-9.04). We are balanced overall
  (too high on 53% of learning, 44% of tuned). Answer: no, not with what we have.
- COST PER FLAT (16 Dec 2026; Phoenix token counts of the 13 new learning flats run at 02:20, priced at Google's paid
  rates read from aistudio.google.com/docs/pricing; data/version_test/cost_per_flat.py). A flat priced for the first
  time, today's program: ~$0.20 now, ~$0.30 from 1 Jan 2027 (3.8 Flash doubles to $1.50/$7.50). ~24 AI calls. Per flat:
  inspector 3.1 Pro $0.068 (only flats graded modern, ~$0.13 each), grader mix Flash Lite $0.038, era & class $0.030,
  research agent $0.024, AI appraiser $0.017, renovation level $0.012, the rest ~$0.010; photos ~75% of it. The poor-build
  photo check ($0.028) is gone with today's removal; the basement reader adds ~$0.001. No Google search in that run
  ($14 per 1,000 after 5,000 free a month).
- INSPECTOR (3.1 Pro) NO LONGER CHANGES PRICES (16 Dec 2026). It lowers a "modern" flat to "standard" when most looks call
  the finish cheap (learning 8 flats, tuned 5). Since the grader mix sets the renovation $ from its own looks, that label
  no longer moves the price: re-priced offline with the 13 put back to modern, learning 8.48 and tuned 7.45, no flat
  moved. Only untested path: the AI appraiser is told the level (25% weight). It costs ~$0.068 per flat (a third). Not
  removed yet: waiting for the user.
- WHY LANGSMITH SHOWED 1-2 CENTS (16 Dec 2026): a rerun of flats priced before reuses their saved photo and text answers
  and pays only for the research agent and AI appraiser: $0.045 per flat (run 2258, 86 flats, Phoenix). A flat priced
  for the first time pays for everything: $0.228 (run 0220, 13 flats). LangSmith traces also left out the calls made in
  threads (the era votes, fixed 11 Dec). A real owner's flat is always first-time: ~$0.20 today, ~$0.13 without the inspector.
- FLASH LITE PER STEP (the user said yes, 16 Dec 2026; learning 99, two fresh runs in scratchpad copies: every 3.8 Flash
  step on Flash Lite, and a 3.8 Flash control; data/version_test/lite_steps/judge.py). Whole runs priced today: control
  9.13, Flash Lite 10.40, saved 3.8 Flash 8.48 (so two 3.8 Flash runs differ by ~0.65 on their own). Each step's Lite
  answer put into the control, against a second 3.8 Flash answer: renovation level, era & class, first-floor kind, house
  class, area parts/basement, layout, street & complex: no difference beyond luck. AI appraiser: +0.20 worse (95% -0.24
  to +0.65), unclear. THE DAMAGE is the research agent's basic facts on a few flats: neighbourhood (new_044 Didi Digomi
  -> Avchala, 100 ads -> 1), old/new (new_002), area (new_118 50 -> 20 m2); its comparables cost +0.80,
  a second 3.8 Flash run's -0.11. So: research agent stays on 3.8 Flash. Cost (Phoenix, partly dropped batches): Lite
  run ~$0.03 a flat for what the control did for ~$0.095. Research on Flash + the rest on Lite: ~$0.08 a flat now
  (without the inspector), ~$0.11 from 1 Jan. The correction: those facts come from the description reader (listing_facts), not the research agent.
- FLASH LITE SWITCH BUILT (the user, 16 Dec 2026): photo checks (renovation level, era & class, first floor, windows) and
  text readers (layout, area parts, basement) on gemini-3.5-flash-lite (model.LITE_MODEL); research agent, AI appraiser
  and the description reader (listing_facts: on Lite it misread new_044's neighbourhood and new_118's area) stay on
  3.8 Flash. 118 tests pass. LOCKED CHECK (the user asked; fresh run of 149 in a scratchpad copy, Lite answers read
  fresh): within 3/5/7.5/10/12.5/15/20%, >20, mean: before 36/59/77/89/102/113/126, 23, 11.14 -> fresh run
  39/61/78/92/105/114/126, 23, 10.69. Only the Lite answers put into the saved runs: 37/59/73/92/103/109/126, 23,
  11.06 (Lite differs on 98 flats). No loss. Committed 16 Dec 2026.
- INSPECTOR REMOVED (the user, 16 Dec 2026): tools.INSPECTOR and blind_test.INSPECT_FINISH False. It changed no price on
  learning or tuned. The locked Flash Lite run above still had it on (mostly its saved verdicts).
- RECTANGLE WINDOWS -5% (the user's strict test, 16 Dec 2026; data/version_test/rect_windows; Flash Lite reads the photos).
  It says yes on almost every flat (learning+tuned 201 of 212, locked 140 of 149), so it works as a flat -5% on nearly
  all. LOCKED (the user asked; fresh Flash Lite run, totals): within 3/5/7.5/10/12.5/15/20%, >20, mean: 39/61/78/92/105/
  114/126, 23, 10.69 -> 34/52/78/94/108/115/126, 23, 10.54; lean +1.0 -> -3.7; closer 63, further 77. Not built.
- BUG HUNT STARTED (the user, 16 Dec 2026, on new_118): the site says floor 2/5; the text says "high 1st floor (the 1st
  floor has no stairs)"; the description reader read floor 1 and the "description wins" rule replaced 2 with 1, so the
  first-floor checks ran and the photo check called it "dark, facing a wall" (x0.77) though the facade photo shows a
  normal street. Description overrides across all lists: neighbourhood 18, area 10, rooms 10, bedrooms 8, total floors 8,
  floor 4, building 3. NEXT: check every override against the ad and photos; check the first-floor "dark" verdicts.
- THE USER'S FLAT-BY-FLAT REVIEW (16 Dec 2026). (1) NEIGHBOURHOOD FROM THE AD IS SOMETIMES WRONG: apt_176 filed Sop. Dighomi,
  address Vazha-Pshavela II lane (338/338 market ads on that street are Saburtalo); apt_162 filed Chugureti, Grozny St
  (13/13 ads are Kukia = upper Chugureti). A crude first-word street match finds 16 tested flats whose street sits in
  another neighbourhood in 80%+ of market ads (7 learning, 1 tuned, 8 locked); long avenues and ss.ge/myhome name
  differences make some doubtful. Not fixed: fix to test = street decides the neighbourhood. (2) Grader: apt_146 graded
  5 (user: standard 4), apt_187 graded 5 (user: premium 6); the user's grades bring both closer. new_132 and new_012
  are already priced as grade 4: their "modern" label does not move the price; their misses come from elsewhere.
  (3) Big flats lean high: learning+tuned 90-120 m2 +2.9%, 120+ +1.8%; locked +2.9%, +4.0% (misses 12.2, 15.5).
  Comparables are already big flats of the same neighbourhood (+-35% size). Not changed.
- STREET DECIDES THE NEIGHBOURHOOD (the user, 16 Dec 2026: "fix it fast"): streets.street_home, tools.STREET_HOME. The
  flat is priced where myhome files its street when the listed neighbourhood holds fewer than 2 of the street's ads,
  another one holds 80%+ and at least 5, and both are in the same district (without that, a bad address match sent a
  Didube flat on Tsereteli Ave to Vake). Moves 18 tested flats (8 learning, 2 tuned, 8 locked); on 4 learning flats the
  agent had not already fixed it. Free check without AI on those 4 + 1 tuned: mean miss 8.45 -> 6.18. Test added.
- RENOVATION LABEL FROM THE GRADES (the user, 16 Dec 2026: the grades are right, the AI's "modern" is not):
  estimate.grade_level; blind_test and tools use it for every graded flat. The label changes on 39 learning and 21 tuned
  flats; no price moves (the price already came from the grades). 120 tests pass.
- TEXT VS AD (the user: keep trusting the text, but state the contradictions): 50 on the tested flats (neighbourhood 16,
  area 9, rooms 8, total floors 6, bedrooms 5, floor 4, building 2), listed in data/reports/text_vs_ad.html.
- BANK FIGURES IN THE OFFLINE SCORES ARE INDEXED: exp_base.load raises each stated bank figure by Geostat's Tbilisi
  price index in dollars from the ad's date to December (up to +8%). The program's
  own run reports use the stated figure. Learning against stated: 29/61/90, 10.22 (indexed 37/70/93, 8.48); tuned
  7.48 (7.45). Waiting for the user: which figure to score against.
- WHAT THE FIXES DO (16 Dec 2026; free, no AI: moved flats re-priced from both neighbourhoods, the ratio applied to their
  full price). Street rule: learning indexed 37/70/93 8.48 -> 38/69/93 8.50, stated 10.22 -> 10.16; tuned 7.45 -> 7.48
  (stated 7.48 -> 7.50). Of the 4 moved learning flats, 2 got closer and 1 further; of the 2 tuned, 1 further (myhome
  files Varazi St under Lisi lake, as its own ad says). Label rule: no price moves. Text rule: unchanged. None of the three explains the big misses.
- SIZE EFFECT BY AREA (the user, 16 Dec 2026, on all 361 priced bank valuations; data/version_test/size_by_area/check.py;
  within-neighbourhood fits, old/new and photo grade held the same, stated bank figures). Bank $/m2 per doubling of m2:
  Vake-Saburtalo -5.2% (95% -8.6 to -2.4), outer districts (Gldani-Nadzaladevi, Isani-Samgori, Didube-Chugureti) -10.2%
  (-13.2 to -7.3), Old Tbilisi -9.1% (25 flats). Market ads say the same: Vake-Saburtalo -6.2 new / -6.8 old, Old
  Tbilisi -1.6 / -3.1, outer -9 to -13%. Our rule is one curve per building type (new -8.9%, old -15%). Our miss per
  doubling: outer +6.2 points (95% +1.2 to +10.9: bigger flats priced further above the bank), Vake-Saburtalo +0.1.
  Same direction on each list: learning+tuned outer +3.8 (luck alone), locked +12.2. Outer lean by size: under 60 m2
  +2.5%, 60-90 +3.5%, 90-120 +7.0%, 120+ +8.7% (7 flats). Not built: a size curve per area is the idea to test.
- SMALL-FLAT SIDE BY AREA (the user, 16 Dec 2026; size_by_area/small.py; knot 65 m2). $/m2 per halving below 65 m2 |
  per doubling above. Bank: Vake-Saburtalo +9.3 (95% +3.1 to +17.2) | -3.7; outer +5.9 (luck) | -14.6 (-19.1 to -9.3);
  Old Tbilisi 25 flats, too few. Market: Vake-Saburtalo +6.9 | -6.0; outer +10.7 | -11.4; Old Tbilisi +2.2 | +2.0.
  Our miss: no small-side slope beyond luck anywhere (Vake-Saburtalo -1.7, outer -4.3); big side outer +8.6 (-0.4 to
  +16.9). Lean by size, outer: under 45 m2 -1.8 (12 flats), 45-60 +4.1, 60-90 +3.5, 90-120 +7.0, 120+ +8.7. The
  problem is the big side in the outer districts. Recommended source for a per-area curve: market ads (thousands of
  ads, not the test flats). Not built.
- PER-DISTRICT SIZE CURVE TESTED (the user, 16 Dec 2026: "market ads"; size_by_area/market_curves.py, test_curves.py).
  Drop per doubling from every market ad (within neighbourhood, condition held): new Vake-Saburtalo 5.8, Old Tbilisi 3.5,
  Isani-Samgori 9.1, Gldani-Nadzaladevi 9.1, Didube-Chugureti 11.8; old 9.0, 3.5, 10.8, 13.3, 7.7. Offline: learning
  stated 10.22 -> 10.31 (+0.08, 95% -0.19 to +0.35), indexed 8.48 -> 8.50; tuned 7.48 -> 7.45. One city curve by the
  same method (new 6.9, old 8.9): learning 10.38. NO GAIN: removed from the code. Why: comparables are already about the
  flat's size (middle 91% of its m2, 82-108%), so the curve barely moves them. The outer-district big-flat gap is
  between the bank and the asking prices of big flats there, not in the size adjustment.
- FRESH FULL RUN OF 6 BIG FLATS (the user, 16 Dec 2026; scratchpad six_fresh, every saved answer cleared, today's
  program). Re-reading everything changes little: 2 of the 6 moved closer, by about a fifth of their miss. Big new
  flats are compared with mostly white-frame ads, so the renovation gap lifts the ads (apt_123 x1.22, apt_183 x1.12,
  apt_156 x1.10); the bank sits 25-35% under the ads on 5 of 6. (A first try failed: the gcloud-sasha login had expired.)
- LOGIC AUDIT (the user, 16 Dec 2026: "take it that our logic is wrong; only all green flags = correct";
  data/version_test/logic_audit, all 361 priced bank flats, free). STEP 1 SEARCH: ads per flat median 66 (big flats 44);
  15 flats under 15 ads miss more (15.1 vs 10.2); for them the full crawl has median 44 with the same rules, 264 at half
  to double the m2 (the live search sees only today's ads of one neighbourhood). STEP 2 ADJUSTMENTS (do adjusted ads
  agree?): new buildings: size -2.4%/doubling left (RED), black frame +3.7% (RED), white frame +0.8, old renovated -1.1,
  first floor +1.5, top -0.7; old buildings: white frame +4.6% (RED), top floor -2.7% (RED), size, old renovated, first
  floor green. STEP 3 BANK FACTOR: against the stated figure, the age of the bank figure drives the lean (+9.2 points a
  year, 95% +4.8 to +13.8: under 3 months +0.7%, over 9 months +7.6%); against the indexed figure it is gone (+0.6). So
  scoring against the indexed figure is right. Nothing else beyond luck together (size +2.6/doubling borderline). By
  group: grade-3 flats lean +7.2% (95% +2.5 to +12.2). Most of the miss is flat-by-flat scatter, not a broken step.
- BIG FLATS TAKE SMALLER ADS (16 Dec 2026): flats of 150 m2 and over also use ads down to 120 m2 (estimate.area_window;
  only flats over 185 m2 change). Offline on learning and tuned: 1 learning flat, 4 tuned; mixed, too few to judge.
- SIZE CURVE FROM THE BANK (16 Dec 2026): the bank's own curve is gentler than the market's (new about -4%, old about
  -10% per doubling vs -8.9 / -15). Used for the adjustment it gave no gain on learning; the market curve stays.
- BIG-FLAT RULE KEPT (the user, 16 Dec 2026, "Keep it"), though learning showed no gain: learning mean 9.46 -> 9.49,
  within 10% 65 -> 64; tuned 7.45 -> 7.35, one more flat in each band (offline, indexed bank). Uncommitted.
- One learning flat removed from the test on the user's word (16 Dec 2026): its listed area seems to include a basement.
- FLAT-BY-FLAT REVIEW of the worst learning and tuned flats (16 Dec 2026, offline). Bugs found: the photo grader graded
  AI-made interior renders as the flat's renovation; a nearly finished flat (one bare ceiling) was called "in progress"
  and lost its grades; a high first floor read as floor 1 (known); the complex directory misses complexes listed under
  another name or not at all; the report priced tuned flats from a run made before today's street code; a street name
  without its numeral ("Teimuraz") does not match the numbered street. Not fixed yet.
- FIXES FROM THE REVIEW (16 Dec 2026, evening, uncommitted): photo readers told to ignore renders (and told when the
  ad's text says it has some), "in progress" only when several rooms are unfinished; a "high first floor" keeps the
  listing's floor; an unfound complex is looked for by its developer on the flat's street; an address without the
  street's numeral finds the only such street. The photo changes still need a paid re-read to be judged.

### ss.ge as a source of comparables (16 Dec 2026)
A module read ss.ge's search the way `myhome.Client.search` reads myhome (neighbourhood, size, building, condition and
Soviet series filters) and returned myhome-shaped listings. Removed on 16 Dec 2026 (the user: no need for it). Tried on
50 holdout flats with the same pricing, only the ads' source swapped: ss.ge alone or ss.ge with myhome was no more
accurate than myhome alone; the same-series filter helped none of the three flats it applied to.
20 more holdout flats (70 in all): ss.ge did better on those 20, but over all 70 the three sources tie within
noise; the same-series filter again gave no gain.

### v1 engine (16 Dec 2026, night)
- SEARCH BY BUILDING TYPE: myhome is asked for old buildings only or new only (`statuses`), so its page cap is no
  longer shared; ads per flat rose (middle 67 -> 92). Live, learning mean miss 8.62 -> 8.54, tuned 7.30 -> 7.19.
- LOCAL COPY OF THE MARKET: `scripts/crawl_market.py` downloads every Tbilisi flat for sale (about 85,000 ads, an hour)
  into `data/market_full.json.gz`; the main search reads every ad of the neighbourhood from it (no 48-ad cap, reposts
  merged as before) and falls back to live myhome when the copy is missing or older than 3 days
  (`tools.LOCAL_SEARCH`, `nearby.search`). The crawl has to be run every 3 days.
- STREET MAP: `street_geo.py` places our streets on OpenStreetMap ways by name (never listing pins): bridges, squares
  and parks left out, Georgian names first, same-name streets in different places kept apart. `data/street_geo.json`.
- NEARBY NUDGE (`nearby.py`, `tools.NEARBY`): the neighbourhood stays the base; when the flat's street or the streets
  within 0.5-2 km hold 50+ similar ads (same building type, similar height) from 5+ buildings, the level moves a quarter
  of the way toward their middle; the street factor stays. Pricing from nearby ads alone lost on every list.
- COMBINED CHECK (all ads from the 16 Dec copy, mean miss / within 5% / within 10%): learning live search 8.62 / 44 /
  67 -> v1 8.47 / 41 / 68; tuned 7.30 / 43 / 83 -> 7.02 / 53 / 80; holdout 10.12 / 59 / 96 -> 9.97 / 63 / 98. The
  same program on another day's ads moves learning by about half a point: today's gains are of that size.
- TRIED AND NOT KEPT: comparables from nearby streets only (3 versions); a stronger Saburtalo street cut; a cut for
  dated renovations and a lift for first floors; more weight for the AI appraiser when it says higher (a small gain on
  learning, left out on the user's word); a no-lift cut for high floors (no learning flat to test it on).
- CLEAN-UP: the one-off experiment scripts and the local test folders were removed; every experiment's result is in
  these notes (the local full notes also keep an index of the 70 test folders).

### Agentic appraiser, step 1: same kind of building (17 Dec 2026, branch agentic-appraiser). REMOVED
The user's idea after the Kostava 63 upload (a Stalin-era block priced against every old Saburtalo block): make the
appraiser judge like a person. Step 1: the AI (Flash Lite) sorted every old-building ad, and the flat, into pre-1921,
Stalin-era, Khrushchev, Czech, other Soviet or unclear, from every clue (words, ceilings, walls, storeys, street),
with a reason; an old flat was priced from its own kind when 8+ sure ads were found. 15,358 ads read, under $2.
Learning and tuned (locked not run), 16 Dec copy, AI figure blended as in the combined check; new buildings unchanged.
- learning 8.47% / 41 within 5% -> 8.54% / 40; tuned 7.02% / 53 -> 7.20% / 48. Old flats only: learning 10.55% / 9
  of 34 -> 10.75% / 8; tuned 7.04% / 13 of 24 -> 7.90% / 8.
- Stalin flats only, other kinds as before: a tie (learning one flat better, tuned one worse).
- The sorting itself read well (reasons such as "3.3 m ceilings, brick, 6 storeys on Chavchavadze"); the banks'
  values did not follow it. Old buildings remain the weak spot: about a quarter of the learning old flats within 5%.
Removed on the user's word ("remove step 1 and get back to the level we had"). Do not propose again.

### Stalin-era flats halfway between old and new buildings (17 Dec 2026, branch agentic-appraiser). IN, by the user's decision
The user: "stalin era buildings should be priced between old built soviet and new built buildings - the should be in
between - no matter what i know that is right". A flat the AI judges (house_types.of_subject, medium or high sure) to
be in a Stalin-era block is priced from old-building ads and, separately, from new-building ads, and placed halfway
(in logs) between the two bank figures (tools.STALIN_BETWEEN = 0.5), after the nudge and before the AI appraiser.
Put in by the user's decision, not by a test. Measured afterwards (free, saved AI figures, 16 Dec copy): learning
8.47% / 41 within 5% -> 8.39% / 42 (one flat changes); tuned 7.02% / 53 -> 7.07% / 52 (four change: two closer, two
further). Not in the Docker API until it is rebuilt from this branch.
