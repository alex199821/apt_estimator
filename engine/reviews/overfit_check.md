# Steps built too closely around the 112 flats (14 Dec 2026)

The 112 only; the locked flats were not used. Nothing in the program was changed. Scripts: data/version_test/overfit (steps.py, knobs.py, exceptions.py, simpler.py; world.py reprices offline, 57 / 89 / 110 against the real run's 56 / 89 / 111).

## 1. Steps made from one or two flats

| Step | Made from | Other flats it moves | On those others |
|---|---|---|---|
| Attic x0.85 | [apt_120](https://www.myhome.ge/en/pr/23794481/), [apt_103](https://www.myhome.ge/en/pr/25537644/) | 0 | - |
| Run-down yard x0.81 | [apt_008](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-sololakshi-26586649/) | 0 | - |
| Soviet first floor x0.90 | [apt_095](https://www.myhome.ge/en/pr/24088520/), [apt_044](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-saburtaloze-26627126/) | 0 | - |
| Luxury top floor | [apt_104](https://www.myhome.ge/en/pr/25837780/) | 0 | - |
| Low-quality first floor (room by room) | [apt_110](https://www.myhome.ge/en/pr/26941343/), [apt_109](https://www.myhome.ge/en/pr/26857273/) | 0 | - |
| Duplex in a Soviet block x0.92 | [apt_033](https://www.myhome.ge/udzravi-qoneba/iyideba-5-otaxiani-dzveli-ashenebuli-bina-temqaze-26862461/) | 0 | - |
| No balcony x0.95 | [apt_042](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-nutsubidzis-ferdobze-26759778/), [apt_110](https://www.myhome.ge/en/pr/26941343/) | 0 | - |
| Half-basement x0.82 | [apt_066](https://www.myhome.ge/udzravi-qoneba/iyideba-5-otaxiani-dzveli-ashenebuli-bina-didubeshi-26539777/) | 1 | farther |
| Big terrace | [apt_092](https://www.myhome.ge/en/pr/25459324/) | 1 | farther |
| Extension x0.92 | [apt_024](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-dighmis-masivshi-26892444/) | 1 | farther |
| Poor-quality new building | [apt_077](https://www.myhome.ge/en/pr/25241541/) (does not fire on it) | 5 | 5 closer |

Each flat priced WITHOUT the steps made from it: 56 / 89 / 111 -> 51 / 82 / 105, mean miss 6.32 -> 7.61. The 13 flats themselves: 6.9 -> 18.0.

## 2. Numbers the ads do not support

- Luxury top floor: no measurement. Top floor without a lift, extra x0.95: never measured, 4 closer / 2 farther without it. No balcony: 16 ads, -16 to +4%.
- Soviet first floor: 399 ads say -5.5%, we use -10% (chosen on [apt_095](https://www.myhome.ge/en/pr/24088520/), [apt_044](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-saburtaloze-26627126/)).
- Duplex in a new building: 104 ads say -11%, we use 0 because [apt_005](https://www.myhome.ge/udzravi-qoneba/iyideba-5-otaxiani-axali-ashenebuli-bina-did-dighomshi-26823123/), [apt_112](https://www.myhome.ge/en/pr/25291100/) disagreed.
- Not in this group: buildings of 2000-2012 (ads -8.5%, we use 0). Applying it makes 12 of 12 flats worse, so the bank figures themselves speak against it.

## 3. The broad settings

Each sits at or next to its best value on the 112 (bank cut 0.94, AI share 25%, street 50%, renovation steps, size range, outliers). None is fragile. Tuned together on 4/5 of the flats: 6.07 on those, 7.13 on the fifth left out.

## 4. What helps flats no step was made from (92 flats, today 47 / 76 / 91, mean 5.93)

| Taken out | Mean miss change on the 92 | 95% |
|---|---|---|
| Street level | +0.97 | +0.36 to +1.65 |
| Building class and the 3% | +0.25 | -0.40 to +0.91 |
| Poor-quality building | +0.19 | -0.08 to +0.55 |
| AI appraiser | +0.17 | -0.23 to +0.59 |
| Photo inspector and level place together | +0.14 | -0.18 to +0.49 |
| Class, poor build, inspector, place, AI appraiser and the unsupported numbers together | +1.11 | +0.07 to +2.20 |

## 5. Suggested cut: seven steps

**Withdrawn after the live test (14 Dec 2026): on the 63 locked flats the version without the seven was worse, 41 / 62 / 81% -> 33 / 57 / 79%, mean miss 11.9 -> 12.9. The steps stay.**

The five numbers of section 2 (out, or set to what the ads say), the photo inspector and the level place.
| | all 112 | mean | the 92 others | mean |
|---|---|---|---|---|
| today | 57 / 89 / 110 | 6.26 | 47 / 76 / 91 | 5.93 |
| without the seven | 59 / 86 / 108 | 6.68 | 50 / 76 / 91 | 6.01 (95% -0.29 to +0.46) |
The loss falls on the flats the steps were made from ([apt_042](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-nutsubidzis-ferdobze-26759778/), [apt_095](https://www.myhome.ge/en/pr/24088520/), [apt_104](https://www.myhome.ge/en/pr/25837780/), [apt_112](https://www.myhome.ge/en/pr/25291100/)). Whether new flats gain cannot be seen on the 112.
Four of the seven were also among the ten taken out on 13 Dec (both groups got worse then); the other six of that ten are kept here.
