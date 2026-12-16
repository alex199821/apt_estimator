# How flats are really valued, against what our program does (13 Dec 2026)

Nothing in the program was changed. Every line says how strong its source is:
**rule** (law, National Bank, international standard), **practice** (seen in a real report or a study), **opinion**
(a broker's or appraiser's page).

## Comparison, step by step

| Step | How it is done | Source | Our program | Verdict |
|---|---|---|---|---|
| Main method | Compare with similar flats on the market (market approach) | rule [1][3], practice [2] | the same | same |
| Price evidence | Georgia: sales **and offers** both count [1]. IVS: real sales are better, and asking prices alone should not be the only evidence [3] | rule | myhome.ge asking prices only | same as Georgian practice; real sale prices are missing |
| Number of comparables | Georgia: at least 3, fewer only if justified [1]. The real report used 3 [2] | rule, practice | median 75 per flat | different |
| Biggest single adjustment | 15% [1] | rule | no limit; renovation is over 15% for half of our comparables | different |
| Total adjustment of one comparable | 25%, up to 35% if clearly justified [1]. The real report: 4–22% [2]. IVS: prefer comparables that need little adjusting [3] | rule, practice | no limit; typical 28% | different |
| Reaching one number | Weights by closeness: 0.4 / 0.3 / 0.3 [2]. Different methods' results may not simply be averaged [1][3] | practice, rule | median of all, every comparable counts the same; then 25% AI appraiser (3–6 closest, weighted) | partly different |
| Asking to sale price | −5% on every comparable [2]; a broker also says about 5%, from its own deals [9]. No official figure | practice, opinion | −6% on the final number | same idea, same size |
| Renovation | −5 / −10 / −15% [2] | practice (1 report) | −$100 to −$600/m² (about −6% to −38% of a typical $1,576/m²) | same for finished flats, far larger for frames. The market agrees with the large step: a broker's table has finishing adding $360–680/m² to a black frame [9] |
| Size | +15% for 100 m² against 79 m² [2] | practice (1 report) | +6% for the same pair | ours is smaller; one report is weak evidence |
| Floor | no adjustment for 4th of 9 [2] | practice (1 report) | none for middle floors, cuts for first and top | same |
| Street, complex | "location" adjustment; 0% in the report, comparables were nearby [2] | practice | street and complex factors | same idea |
| Age of the ads | the report used ads up to 3 weeks old [2]; IVS: closer to the valuation date is better [3] | practice, rule | newest ads are read first, but an old ad counts as much as a new one | partly missing |
| Income and cost methods | Georgia: several methods desirable; all three only for complex commercial property [1] | rule | income method tested on 11 Dec, less accurate, left out | same in practice |
| Visit | on-site inspection with photos [1] | rule | listing photos and text | missing |
| Who signs | only a certified valuer may value and sign [4]. IVS: a model without a valuer's judgement is not an IVS valuation [3] | rule | no valuer | missing: our number is an estimate, not a valuation report |

How our own comparables were measured: the 112 flats of run 2026-12-13_0215, re-priced from the saved market crawl.
Total adjustment = renovation + size + floor and building + street or complex + 5% bargaining, each without its sign.
41% of our comparables fit the bank limits (each at most 15%, total at most 25%); 104 of 112 flats have 3 or more.

## How accurate is good?

| Who | Compared with | within 5% | within 10% | within 20% | typical miss |
|---|---|---|---|---|---|
| **Our program, 112 worked-on flats** | bank value | 52% | 79% | 99% | 4.9% |
| **Our program, 50 set-aside flats** | bank value | 38% | 58% | 82% | 8.5% |
| Germany, best model, 1.2 million bank valuations [5] | bank value | not given | 47% | 78% | 10.8% |
| Germany, the 5 most similar, averaged [5] | bank value | not given | 33% | 59% | 16.2% |
| Oslo, model [6] | sale price | 47% | 76% | 96% | 5.4% |
| Oslo, estate agents, 2016–17 [6] | sale price | 48% | 74% | 97% | 5.3% |
| Oslo, estate agents, early 2018 [6] | sale price | 71% | 94% | 100% | 3.0% |

The German study covers a whole country, houses too, without photos: a harder job than one city's flats.
Oslo had years of real sale prices. So these show the range, not a fair race.

- The assessors' standard (IAAO) scores the average spread, COD: 5 to 15 is good for older or mixed areas, 5 to 10 for
  new, similar ones [7]. Ours: 7.1 on the 112, 11.3 on the 50 (49 with a result).
- The European AVM standard says to test against sale prices or surveyor valuations, never asking prices, and to use
  margins of at least 10%, most often 20% [8].
- IAAO: keep flats aside that were never used in building the model; much worse results there mean the model needs
  another look [7]. That is our gap between the 112 and the 50.

## What this means

1. The method is right: the same approach, the same evidence and the same bargaining cut as in Georgia.
2. The one real break with the bank's rule is the size of the adjustments: we use comparables that a Georgian appraiser
   would have to reject, mostly because of renovation.
3. Copying "3 to 5 closest" blindly is risky: in the German study it was the worst of four methods, and our own
   earlier tests (same renovation only; closeness in size) did not help either. The AI appraiser already does it at 25%.

## The three tests (run 13 Dec 2026, none kept)

On the saved comparables of the 112 flats (rebuilt exactly: 52 / 79 / 99%, median 4.9%), the AI appraiser's part unchanged.

| Version | within 5% | within 10% | within 20% | typical miss | mean miss |
|---|---|---|---|---|---|
| **Today: median of all** | 52% | 79% | 99% | 4.9% | 6.5% |
| 1. Bank limit (each at most 15%, total 25%, else 35%) | 48% | 76% | 96% | 5.3% | 7.1% |
| 2. Closer counts more (medium) | 52% | 80% | 98% | 4.7% | 6.6% |
| 2. Only the 5 closest, weighted average | 35% | 65% | 93% | 7.4% | 8.6% |
| 3. Fresher ads count more (half weight per 14 days) | 54% | 79% | 98% | 4.8% | 6.5% |
| 3. Only ads of the last 21 days | 54% | 79% | 98% | 4.7% | 6.6% |

- Tried 15 versions (looser and stricter limits, 3 strengths of closeness, 5 and 10 closest, 5 ad-age rules). No version
  lowered the mean miss. Moving each version by its own best constant changes nothing.
- The same on two earlier full runs (12 Dec 16:35, 11 Dec 23:31).
- 3,000 ordinary market ads, priced from their neighbours against their own asking price: the bank limit +0.1 points
  worse, closeness 0.07 better on 12.6, ad age no better. Too small to matter.
- Ad age has little room: the search reads the newest ads first, so half are 1-2 days old and 90% under two weeks.
- The bank's limit suits a person who picks 3 flats by eye. With about 75 comparables the median already cancels the
  errors of single adjustments, and throwing flats away loses more than it gains.

### The same 15 versions on the 50 set-aside flats (asked for by the user, 13 Dec 2026; totals only)

| Version | within 5% (50 / 112) | within 10% | within 20% | mean miss |
|---|---|---|---|---|
| **Today: median of all** | 38 / 52% | 58 / 79% | 82 / 99% | 12.0 / 6.5% |
| 1. Bank limit (each at most 15%, total 25%, else 35%) | 40 / 48% | 58 / 76% | 80 / 96% | 12.0 / 7.1% |
| 2. Closer counts more (medium) | 36 / 52% | 56 / 80% | 82 / 98% | 12.2 / 6.6% |
| 2. Only the 5 closest, weighted average | 26 / 35% | 56 / 65% | 80 / 93% | 14.4 / 8.6% |
| 3. Fresher ads count more (half weight per 14 days) | 38 / 54% | 60 / 79% | 82 / 98% | 12.0 / 6.5% |
| 3. Only ads of the last 3 days | 42 / 51% | 62 / 80% | 82 / 98% | 11.9 / 6.7% |

The largest drop in the mean miss on the 50 is 0.1 points (95% range -0.9 to +0.7). The best of 15 versions would look at
least this good by luck 9 times in 10. The last-3-days version gains 2 flats within 5% on the 50 and loses 1 on the 112. None kept.

## Not found

- Any official Georgian figure for the asking-to-sale discount, or for floor, size or renovation adjustments.
- More than one full Georgian appraisal of a flat: lines marked "1 report" rest on it alone.
- How the banks work inside, and whether they use automatic models.
- The full text of RICS and the European Valuation Standards 2025 (blocked); they are not used above.
- A separate Georgian law on valuation, planned for 2019: not found, so [4] is the rule as it stands on matsne.gov.ge.

## Sources

1. National Bank of Georgia, order 84/04, 14 May 2018: https://matsne.gov.ge/ka/document/view/4190992 . Amendments of
   2020, 2023 and 2025 did not change the number of comparables or the 15 / 25 / 35% limits.
2. One real report for a bank-type valuation, March 2024 (data/appraisal_reports.json, kept off GitHub).
3. International Valuation Standards 2025, IVS 103 (10.07, A10.03, A10.07) and IVS 105:
   https://saicawebprstorage.blob.core.windows.net/uploads/resources/IVS-effective-31-January-2025.pdf
4. Law on Accounting, Reporting and Audit, transitional article, point 8: https://matsne.gov.ge/ka/document/view/3311504 ;
   certification body: https://www.certification.org.ge/wm.php?page=cert_sqema02&subpage=sp02&lng=ge_
5. Stang and others, 2022, table 7: https://pmc.ncbi.nlm.nih.gov/articles/PMC9294847/
6. Birkeland and others, 2021, table 5: https://www.gssinst.org/irer/wp-content/uploads/2021/07/v24-no2-1_The-Predictability-of-House-Prices_Human-Against-Machine.pdf
7. IAAO Standard on Automated Valuation Models: https://www.iaao.org/wp-content/uploads/Standard_on_Automated_Valuation_Models.pdf
8. European AVM Alliance, standards, 3rd edition: https://www.europeanavmalliance.org/files/eaa/Downloads/EAA_Standards_3rd_Edition.pdf
9. Tbilisi Home (a broker): https://tbilisihome.ge/sell
