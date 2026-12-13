# What is unusual about the flats we miss

14 December 2026. Only the 112 flats we work on were loaded; the locked flats are blocked in the script (data/version_test/unusual/only112.py).

An AI (Gemini Pro) looked at all 112 twice, without prices and without being told which ones we miss. Run: 2026-12-13_2345, the current program.

## The 23 flats missed by more than 10%

| Flat | Our miss | Area | What is unusual | Rule we have | Remark |
|---|---|---|---|---|---|
| [apt_077](https://www.myhome.ge/en/pr/25241541/) | +46.1% | Bagebi, 115 m2, 6/8 | storage, open view of the hills | none | Bank is below every similar ad |
| [apt_120](https://www.myhome.ge/en/pr/23794481/) | +18.9% | Vedzisi, 115 m2, 6/6 | attic floor with sloped ceilings | attic -15% | 24 similar ads; rule is there, cut may be too small here |
| [apt_038](https://www.myhome.ge/udzravi-qoneba/iyideba-1-otaxiani-dzveli-ashenebuli-bina-vakeshi-26851909/) | +18.8% | Vake, 37 m2, 6/8 | nothing | - | Bank is below every similar ad (20); you marked it unsolvable |
| [apt_068](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-dzveli-ashenebuli-bina-nutsubidzis-ferdobze-26820321/) | +18.3% | Nutsubidze plateau, 50 m2, 12/16 | water stains on the ceiling, worn | renovation level | 12 similar ads; bank is below every one |
| [apt_095](https://www.myhome.ge/en/pr/24088520/) | +16.4% | Krtsanisi, 128 m2, 1/9 | first floor (the two looks disagree on good or bad) | Soviet first floor -10% | 13 similar ads |
| [apt_106](https://www.myhome.ge/en/pr/26714679/) | +16.3% | Saburtalo, 98 m2, 2/9 | real street differs from the advertised one, large yard parking | address already corrected | 49 similar ads |
| [apt_054](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-saburtaloze-26384859/) | +14.8% | Saburtalo, 90 m2, 15/17 | open view, walk-in wardrobe | none | View was tested: no gain |
| [apt_033](https://www.myhome.ge/udzravi-qoneba/iyideba-5-otaxiani-dzveli-ashenebuli-bina-temqaze-26862461/) | +13.6% | Temqa, 220 m2, 8/9 | duplex of 220 m2, fireplace | Soviet duplex -8% | Only 4 similar ads, none over 150 m2 |
| [apt_090](https://www.myhome.ge/en/pr/26866716/) | +11.6% | Gldani, 78 m2, 3/12 | low beams, dated stretch ceilings | renovation level | Photo check keeps it at modern |
| [apt_093](https://www.myhome.ge/en/pr/26369133/) | +11.5% | Isani, 90 m2, 19/26 | huge complex; real area larger than in the papers | none | The other three with this note miss by only 2 to 6% |
| [apt_041](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-vakeshi-26656681/) | +11.4% | Vake, 76 m2, 2/6 | parking space | none (market pays +1.6%) | One photo only, from outside |
| [apt_017](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-vazisubanshi-26939404/) | +11.0% | Vazisubani, 64 m2, 4/12 | nothing both looks agree on | - | - |
| [apt_070](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-axali-ashenebuli-bina-muxianshi-26691065/) | +10.7% | Mukhiani, 51 m2, 10/11 | open view of the city and mountains | none | View was tested: no gain |
| [apt_006](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-lisze-26210765/) | +10.5% | Nutsubidze plateau, 80 m2, 2/13 | bare slope right in front of the windows | none | The other three blocked views: +46%, +3%, -4% |
| [apt_015](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-did-dighomshi-26616347/) | -10.3% | Didi digomi, 89.7 m2, 4/5 | 5-floor, low-density new building | none | 3 such flats: -5.8 on average, 1 missed |
| [apt_084](https://www.myhome.ge/en/pr/26886842/) | -10.8% | Didi digomi, 87 m2, 5/11 | nothing both looks agree on | - | - |
| [apt_113](https://www.myhome.ge/en/pr/26635963/) | -11.1% | Temqa, 43.5 m2, 1/7 | half-basement, no balcony, storage, parking | half-basement -18% | 12 similar ads; parking and storage add nothing in the market |
| [apt_035](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-saburtaloze-26681373/) | -12.0% | Saburtalo, 63 m2, 2/12 | sports ground in the complex, hillside | building class | Photo inspector lowered it to standard |
| [apt_031](https://www.myhome.ge/udzravi-qoneba/iyideba-4-otaxiani-axali-ashenebuli-bina-dighmis-masivshi-26867291/) | -12.4% | Digomi, 97.5 m2, 5/17 | well-known developer, guarded yard, corner flat | building class | - |
| [apt_013](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-nadzaladevshi-26298249/) | -12.6% | Nadzaladevi, 60 m2, 9/11 | rooftop garden | building class | Rooftop garden: the only one with it |
| [apt_034](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-didubeshi-26861806/) | -14.2% | Didube, 66.2 m2, 15/16 | river view, well-known developer | building class | Photo inspector lowered it to standard |
| [apt_108](https://www.myhome.ge/en/pr/26810364/) | -16.9% | Saburtalo, 130 m2, 4/13 | nothing | - | Priced as an economy building |
| [apt_056](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-axali-ashenebuli-bina-vakeshi-26728820/) | -17.0% | Lisi lake, 59 m2, 4/10 | next to a protected green zone, better facade and entrance | building class | The other 7 near parks: -6 to +1 |

## Types with no rule (named by both looks, 3 flats or more)

| Type | Flats with it | Missed by over 10% |
|---|---|---|
| open panoramic view | 27 | 4 |
| corner or dual aspect layout | 10 | 1 |
| extra storage spaces | 9 | 3 |
| near park or good location | 8 | 1 |
| security and gated access | 7 | 1 |
| parking space included | 7 | 2 |
| high ceilings | 6 | 0 |
| bad or noisy location | 6 | 2 |
| can be divided or commercial | 6 | 0 |
| landscaped green courtyard | 5 | 2 |
| near metro station | 5 | 0 |
| premium aluminum panoramic windows | 4 | 1 |
| windowless or secondary light bedroom | 4 | 0 |
| active construction site nearby | 3 | 0 |
| low rise low density building | 3 | 1 |
| blocked view | 3 | 1 |
| extremely small balcony | 3 | 0 |

## What this shows

- Missed flats do not have more unusual things: 14 of 23 (61%) have a type with no rule, against 70 of 89 (79%) of the others.
- 64 possible rules were tried, the size always learned on the other flats of the type. The best one gains 0.13 on the mean miss; shuffled misses give 0.12, so it is chance.
- One rule for everything, the balance of pluses and minuses: 6.32 -> 6.38, no gain.
- The one clear difference is the number of similar ads: under 25 ads 6 of 14 flats are missed (43%), with 25 or more 17 of 98 (17%); chance of that by luck 4%.
- No rule was added and the program is unchanged.
- Tested the same day: ads borrowed from other neighbourhoods for the flats with few ads made them worse (9.3 -> 10.4%). So few ads go with misses but do not cause them.
