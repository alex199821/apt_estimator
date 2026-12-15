# Which pricing rules rest on only a few flats (13 Dec 2026)

The 112 only (data/version_test/rule_check/rules.py). Nothing was changed. Today: 58 within 5%, 89 within 10%, mean miss 6.48%.

| Rule | Flats it moves | Without it: within 5% / 10% (flats) | Without it: mean miss | Closer / farther on | Where its number comes from | Flats |
|---|---|---|---|---|---|---|
| Luxury top floor (own floor or lift) priced as premium | 1 | 58 / 88 | 6.58 | 1 / 0 | user's rule, not measured | [apt_104](https://www.myhome.ge/en/pr/25837780/) |
| Extension on a Soviet block x0.92 | 1 | 57 / 88 | 6.56 | 1 / 0 | 106 ads | [apt_024](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-dighmis-masivshi-26892444/) |
| Duplex in a Soviet block x0.92 | 1 | 58 / 89 | 6.57 | 1 / 0 | 67 ads (-17 to -1%) | [apt_033](https://www.myhome.ge/udzravi-qoneba/iyideba-5-otaxiani-dzveli-ashenebuli-bina-temqaze-26862461/) |
| Complex premium (x0.75 of its gap) | 1 | 57 / 89 | 6.55 | 1 / 0 | 0.75 fitted on 13 test flats | [apt_063](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-axali-ashenebuli-bina-lisze-23459884/) |
| Premium building x1.15 | 1 | 57 / 88 | 6.59 | 1 / 0 | 13 ads, capped | [apt_060](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-bagebshi-26765573/) |
| Run-down yard first floor x0.81 | 1 | 58 / 88 | 6.62 | 1 / 0 | 31 ads | [apt_008](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-sololakshi-26586649/) |
| Dark first floor x0.91/0.77 | 1 | 58 / 89 | 6.50 | 1 / 0 | 172 and 54 ads | [apt_067](https://home.ss.ge/ka/udzravi-qoneba/iyideba-2-otaxiani-bina-mtatsmindaze-37549015) |
| No balcony x0.95 | 1 | 58 / 88 | 6.53 | 1 / 0 | 16 ads (-16 to +4%) | [apt_042](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-nutsubidzis-ferdobze-26759778/) |
| Level "in progress" -$300 | 1 | 57 / 88 | 6.54 | 1 / 0 | first guess | [apt_010](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-axali-ashenebuli-bina-did-dighomshi-26892041/) |
| Big terrace counts less | 2 | 57 / 88 | 6.55 | 1 / 1 | 95 ads over 30% | [apt_092](https://www.myhome.ge/en/pr/25459324/), [apt_116](https://www.myhome.ge/en/pr/26379612/) |
| Low-quality first floor x0.89/0.76 | 2 | 57 / 88 | 6.67 | 2 / 0 | 93 and 24 ads | [apt_109](https://www.myhome.ge/en/pr/26857273/), [apt_110](https://www.myhome.ge/en/pr/26941343/) |
| Soviet first floor at most x0.90 | 2 | 58 / 89 | 6.58 | 2 / 0 | market says -5.5%; -10% chosen on the test flats | [apt_044](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-saburtaloze-26627126/), [apt_095](https://www.myhome.ge/en/pr/24088520/) |
| Half-basement x0.82 | 2 | 57 / 89 | 6.65 | 1 / 1 | 61 and 9 ads | [apt_066](https://www.myhome.ge/udzravi-qoneba/iyideba-5-otaxiani-dzveli-ashenebuli-bina-didubeshi-26539777/), [apt_113](https://www.myhome.ge/en/pr/26635963/) |
| Attic x0.85 | 2 | 57 / 88 | 6.82 | 2 / 0 | 51 ads | [apt_103](https://www.myhome.ge/en/pr/25537644/), [apt_120](https://www.myhome.ge/en/pr/23794481/) |
| Level "premium" +$150 | 2 | 57 / 89 | 6.51 | 1 / 1 | first guess | [apt_063](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-axali-ashenebuli-bina-lisze-23459884/), [apt_105](https://www.myhome.ge/en/pr/26649027/) |
| Level "needs full renovation" -$350 | 2 | 56 / 87 | 6.68 | 2 / 0 | first guess | [apt_043](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-didubeshi-26625088/), [apt_066](https://www.myhome.ge/udzravi-qoneba/iyideba-5-otaxiani-dzveli-ashenebuli-bina-didubeshi-26539777/) |
| Bright/normal first floor | 5 | 57 / 87 | 6.65 | 5 / 0 | 17 to 93 ads | [apt_005](https://www.myhome.ge/udzravi-qoneba/iyideba-5-otaxiani-axali-ashenebuli-bina-did-dighomshi-26823123/), [apt_050](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-chughuretshi-26841774/), [apt_075](https://www.myhome.ge/en/pr/24875227/), [apt_094](https://www.myhome.ge/en/pr/26822418/), [apt_102](https://www.myhome.ge/en/pr/25507164/) |
| Poor-quality new building, halfway to Soviet | 6 | 56 / 88 | 6.65 | 5 / 1 | made for one flat | [apt_026](https://www.myhome.ge/udzravi-qoneba/iyideba-5-otaxiani-axali-ashenebuli-bina-saburtaloze-26888362/), [apt_052](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-axali-ashenebuli-bina-saburtaloze-26823624/), [apt_055](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-axali-ashenebuli-bina-vakeshi-25146768/), [apt_074](https://home.ss.ge/ka/udzravi-qoneba/iyideba-4-otaxiani-bina-saburtaloze-36054578), [apt_089](https://www.myhome.ge/en/pr/26852560/), [apt_107](https://www.myhome.ge/en/pr/26740128/) |
| Top floor without a lift x0.95 more | 6 | 59 / 89 | 6.46 | 2 / 4 | not measured | [apt_002](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-chughuretshi-26156569/), [apt_032](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-dighmis-masivshi-26391474/), [apt_037](https://www.myhome.ge/udzravi-qoneba/iyideba-2-otaxiani-dzveli-ashenebuli-bina-varketilshi-26647176/), [apt_043](https://www.myhome.ge/udzravi-qoneba/iyideba-3-otaxiani-dzveli-ashenebuli-bina-didubeshi-26625088/), [apt_064](https://www.myhome.ge/udzravi-qoneba/iyideba-4-otaxiani-dzveli-ashenebuli-bina-sof-dighomshi-26817401/), [apt_078](https://www.myhome.ge/en/pr/26865477/) |
| Business building x1.036 | 13 | 56 / 89 | 6.69 | 10 / 2 | 92 ads |  |
| Top floor x0.97 | 16 | 57 / 88 | 6.58 | 10 / 5 | all ads |  |
| Economy building x0.93 | 19 | 55 / 87 | 6.81 | 11 / 7 | 73 ads |  |
| Level "standard" -$100 | 30 | 51 / 85 | 6.92 | 17 / 12 | first guess |  |
| Built 2013-2019 x1.03 | 30 | 53 / 88 | 6.70 | 21 / 9 | 193 ads (0 to +5%) |  |
| Street level, half of its gap | 73 | 53 / 90 | 6.88 | 39 / 31 | all ads; the half fitted on test flats |  |
| AI appraiser, 25% | 90 | 50 / 85 | 7.21 | 55 / 31 | 25% fitted on test flats |  |

- The 19 rules that move 8 flats or fewer touch 37 flats. Those miss by 4.8% on average (86% within 10%), the other 75 by 7.3% (76%).
- Without all 19: 48 / 75 / 105 flats within 5 / 10 / 20%, mean miss 8.7%. Without the 10 weakly backed ones (21 flats): 53 / 81 / 109, 7.4%.
- The poor-building rule was made for [apt_077](https://www.myhome.ge/en/pr/25241541/) and does not fire on it: its photos do not show the problem (still +47%).
- Method: a rule's factor is divided out of the saved result, so the AI appraiser's own reaction is not re-run.

**Tested live the same day:** without the ten weakly backed rules both groups got worse (the 50: mean miss 11.9 -> 12.7%; the 112: 6.5 -> 7.5%). The rules stay.
