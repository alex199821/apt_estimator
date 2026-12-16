# How a flat is priced

The program predicts what the **bank will value** a Tbilisi flat at. It never uses the flat's asking price and never uses map pins.
All numbers below are the ones in the code today (15 Dec 2026).

## The scheme in one line

**Similar ads nearby → each one corrected to look like our flat → the middle of them → street → AI appraiser → special cuts → × m² × 0.94 (old buildings × 0.92) = bank value**

## Step by step

### 1. Read the flat
From its ad: neighbourhood, street, m², floor, floors in the building, old or new building, the description.
Where the description contradicts the ad's fields, the description wins.

From its photos (Gemini Flash Lite, 3 looks each, the middle answer counts):
- **Renovation category, 0–6**: 6 wow, 5 good, 4 standard, 3 economy or bad taste, 2 old but livable, 1 unlivable, 0 structural damage.
- **First floor kind**: Italian yard, dark, own garden, low quality and so on.
- **New building**: its era and class (economy, comfort, business, premium).
- **New: pre-1921 house class** (old buildings of up to 5 floors). First, is it a pre-1921 house at all? The ad's words decide first: a Soviet project in the text or tag (Khrushchev, Czech, Moscow, City, Metromshen and so on) means no; an Italian or Tbilisi yard means yes. If the words say nothing, the photos decide, but only in the old centre (Sololaki, Mtatsminda, Chugureti, Vera, Abanotubani). Then the photos grade it **high** (merchant's or noble's house: high ceilings, tall windows) or **low** (simple yard house: ordinary ceilings and windows). Wear and renovation are ignored.

### 2. Find similar ads
Live myhome.ge ads in the **same neighbourhood**, same building type (old/new), **size within ±35%**.
The flat's own ads, reposts and duplicates are removed.

### 3. Correct each ad to look like our flat
Each ad's asking $/m² is moved, step by step, to what it would ask if it were our flat:

| What differs | Correction |
|---|---|
| **Renovation** | Add the gap in $/m²: category 6 +100, 5 0, 4 −100, 3 −150, 2 −200, 1 −350, 0 −550. Frames: white −400, black −600. |
| **Size** | Bigger flats are cheaper per m²: old buildings −15% per doubling of m², new −8.9%. Flats under 45 m² are priced like 45 m². |
| **Floor** | First floor ×0.93 against a middle floor (market). Top floor ×0.97, ×0.92 without a lift. First-floor kinds replace it: Italian yard ×0.87, run-down yard ×0.81, dark ×0.91 (new ×0.77), low quality ×0.89 (new ×0.76). A first floor in a Soviet block at most ×0.90. |
| **Special flats** | Attic ×0.85, half-basement ×0.82, duplex in a Soviet block ×0.92, extension ×0.92, no balcony (new building) ×0.95, big terrace counted at 30%. |
| **New building's class** | Economy ×0.93, business ×1.036, premium ×1.15; built 2013–2019 ×1.03. |

### 4. Take the middle
The **median** of the corrected $/m². Ads more than 35% away from it are dropped as odd ones.

### 5. Street or complex
Some streets are dearer or cheaper than their neighbourhood. The street's own ads give a factor (shrunk toward its neighbourhood or similar streets when it has few ads). A named residential complex replaces the street.

### 6. AI appraiser (25%)
Gemini looks at the flat and all the ads, picks the few most like it, and gives its own $/m². It counts **25%**, the ads' level **75%**.

### 7. Special cuts after the blend
- **Poor-quality new build**: priced halfway to Soviet blocks.
- **New: low-class pre-1921 house** (built 15 Dec 2026). Its nearby ads are mostly better houses (in the old centre 60–77% of pre-1921 ads are high class), so it gets a cut:

| Low-class pre-1921 house | Flat NOT renovated (category under 4) | Flat renovated (category 4+) |
|---|---|---|
| **Old centre** (Sololaki, Mtatsminda, Chugureti, Vera, Abanotubani) | **−7.3%** | −2.2% |
| Elsewhere | −3.7% | −0.8% |

High-class houses get no change. These numbers come from 878 market ads graded from their photos (renovation, size and area held the same), not from our bank values.

### 8. Bank value
**Level $/m² × m² × 0.94** for a new building, **× 0.92** for an old one = the bank's figure (banks value about 6% under asking prices; old flats' ads ask further above the bank, so 8% there: the user's choice, 15 Dec 2026).
Shown with ±1.5%, plus a likely sale price (0.88–0.98 of it) and a quick-sale price (×0.75).

### 9. Confidence
High, medium or low, from: how many ads there are (15+), how much they agree, whether any are on the same street, whether the renovation is clear in the photos, whether the building is identified. High-confidence quotes miss far less (about 5% against 10%).

## Where it goes wrong today (learning list, 74 flats, run of 15 Dec 2026 with the house-class cut)
- Average miss 9.1%; 23 of 74 within 5%, 48 within 10%, 68 within 20%. With 0.92 for old flats (saved run 1739 re-scored): 8.9%.
- Old buildings 11.1% against about 7.6% in new ones; most big misses are priced too high.

## Example: new_090 (Mtatsminda, 121 m², floor 2 of 2, old building)
| Step | Result |
|---|---|
| 1. Read the flat | Renovation category 4, 3, 4 (mean 3.7: not renovated). Pre-1921 house, **low class** (3 of 3 looks). |
| 2. Similar ads | 39 old-building ads in Mtatsminda, 79–163 m²; asking median $2,065/m². |
| 3–4. Corrected and middle | Each moved to its renovation, size and floor: median **$2,081/m²**. |
| 5. Street | No street factor (street not in the table). |
| 6. AI appraiser | Its picks say $1,722/m²; blended 25%: ×0.954 → $1,985/m². |
| 7. Low-class house, old centre, not renovated | ×0.927 → $1,840/m². |
| 8. Bank value | $1,840 × 121 m² × 0.92 (old building) ≈ **$205,000**. The bank's figure was well below: still **+18%** too high. |
