# Tbilisi apartment estimator: summary (9–11 Dec 2026)

## Goal
A mini replacement for valuation agencies: give one exact bank-appraisal figure for a Tbilisi flat.
Target: within 3–5% of the real bank valuation in 95%+ of cases. The asking price is never an input
(used only to diagnose misses).

## Test set
- 121 flats with a real bank valuation, collected from myhome.ge listings that quote one (data/bank_valuations.json).
- The AI sees only a blind copy (data/apartments_blind.json): no price, no bank figure, no link.
- 115 Tbilisi flats are tested (apt_009 Rustavi and apt_028 Batumi left out, apt_119 removed as its listing
  was taken down, apt_121 locked as a holdout we never tune on). apt_033 gets no estimate (no comparables).
- Every full run is a LangSmith experiment, under 15 minutes, on dataset "apartment-estimator-blind".

## How a quote is made
1. Live myhome.ge listings in the same neighbourhood, area within ±30%. The flat's own listing and its reposts
   are excluded (they carry its asking price).
2. Each comparable's $/m² is adjusted to the flat: renovation level (from the flat's photos, read by Gemini),
   floor (first, top, attic, half-basement, first-floor kind), size. Outliers dropped, median taken.
3. Street factor: how the street asks against its neighbourhood (from a full crawl of 84,489 listings, 1,389
   streets), shrunk toward 1 and applied at half weight. Premium complexes (15%+ above their neighbourhood) use
   the complex's own level instead (blended with the street, to the power 0.75).
4. × 0.94 ("the −6% bank step": asking prices run above valuations), × 0.92 more on a first floor.
5. Output: the bank-appraisal figure (±1.5%), likely sale range, quick-sale price, confidence with reasons.

## What was built, in order
- Estimator, LangChain + Gemini agent, blind test with LangSmith scoring.
- Renovation level of the flat from its photos (ruined … premium, frames).
- Street price levels from a full market crawl.
- Premium complex levels (Lisi Veranda, Retro Dadiani, Axis Chavchavadze).
- The street the description names (agents list flats under a better-known street nearby).
- A flat in a known new complex is priced as new even if listed as old (apt_083).
- Attic flats −8%; half-basement ×0.82.
- First-floor kinds from description + photos: Italian yard ×0.87; dark ×0.91 (old) / ×0.77 (new);
  low quality ×0.89 / ×0.76; normal, bright, own garden.
- Black frames priced from black frames only.
- Confidence on every quote (high / medium / low) with why and what would help.
- Owner's facts (year built, residential/commercial, balcony, house number): saved, not priced yet;
  commercial status and an unidentified building lower the confidence.
- Valuation form (uv run python -m apartment_estimator.web → localhost:8765): type the facts or fill from a
  myhome link; it asks for what would firm up the quote; a "bank figure" field shows the miss for testing.
- Research agent in the blind test: for every flat it reads the same flat's reposts, the buildings on its
  street and the korter export, then prices it and writes FOUND (facts with listing IDs) and specific
  QUESTIONS for the owner (e.g. "listing 26763537 says Gobronidze 59, 26776401 says 39: which is on the deed?").
  Reposts that state the bank's figure or a price are stripped (checked on all 119 flats).

## Results (blind runs, share of flats within X% of the bank)

| Run | Flats | Median miss | ±3% | ±5% | ±10% | ±20% |
|---|---|---|---|---|---|---|
| 9 Dec, first | 65 | 9.3% | 18% | 32% | 57% | 88% |
| 10 Dec 14:24 | 114 | 7.3% | 22% | 37% | 61% | 90% |
| 11 Dec 04:44 (street, attic, description fixes) | 115 | 6.9% | 20% | 40% | 64% | 92% |
| 11 Dec 06:37 (first-floor kinds) | 114 | 6.7% | 22% | 41% | 69% | 92% |
| 11 Dec 13:31 (research agent, latest) | 114 | 6.5% | 22% | 39% | 69% | 95% |

Latest: 25 flats within 3%, 45 within 5%, 79 within 10% (of 114). The goal (95% within 5%) needs ~108.

Confidence in the latest run: high 24 flats (21%): 62% within 5%, 88% within 10%; medium 44: 41% / 66%;
low 46: 26% / 63%. It ranks quotes but is not a guarantee: even "high" misses 5% about 4 times in 10.

## Tested and not kept (no gain or worse)
- Comparables of the same condition only (every condition); same korter class; same building age.
- Building-age and building-height adjustments; narrower size windows; weighting by size.
- Comparables' renovation level from their photos (site labels price as well).
- Pricing from the same building (street + floors, or street + house number from the research): within 5%
  unchanged or worse across four runs.
- Bank step other than −6% (−4% … −10%); 0.95 looked best in hindsight but is in-sample.
- korter-matched classes: only 9% of new-building listings could be matched to a complex.

## What we learned
- The bank sits closer to the seller's ask than we do: quoting every seller's ask would land ~77% within 10%
  of the bank. A market-only method is near that ceiling.
- Getting the facts right (street, floors, complex, reposts) now works, but barely moves the price: the misses
  come from how banks value specific flats, not from wrong facts.
- Biggest open misses: apt_077 Bagebi +42% (likely an older building than its "new" label), apt_093 Dirsi
  +31%, apt_104 penthouse −29%, apt_120 attic +25%, apt_042 +19% (commercial status, no balcony, listed on the
  wrong street).
- What the research can't settle predicts the miss: no house number found → 26% within 5% (42% with one);
  three open questions → 17%.

## Open decisions for the owner of the project
- apt_059: answer key has $525,000, a repost says the bank valued it at $549,000. Which is right?
- Drop apt_059 and apt_083 (conflicting figures) from the test?
- Keep showing the confidence label, or only its reasons and questions until "high" means 90%+ within 5%?

## Where things are
- Code: src/apartment_estimator/ (estimate.py, tools.py, agent.py, research.py, web.py, streets.py,
  complexes.py, photos.py). Blind test: scripts/blind_test.py (--all, --only, --report, --holdout).
- Full history and every measurement: NEXT_STEPS.md. Tests: uv run pytest (67 pass).
