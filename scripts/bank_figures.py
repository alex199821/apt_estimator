# Bank figures read by hand from each listing's description (USD).
# value: (bank_usd, bank_name, basis)  basis: stated | price = appraisal | per m2 x area | given by user
B = {
    # myhome.ge, Tbilisi
    "26823123": (128000, "Livo", "stated"),
    "26290258": (245000, None, "stated"),
    "26586649": (140000, None, "stated"),
    "26892041": (81000, "TBC", "stated"),
    "26217958": (190000, None, "stated"),
    "26156351": (158000, None, "stated"),
    "26725642": (105000, "Bank of Georgia", "stated"),
    "26616347": (145000, None, "stated"),
    "26564943": (91000, None, "stated"),
    "26939389": (75000, None, "stated"),
    "26928865": (137000, None, "stated"),
    "26083148": (96000, "TBC (Bank of Georgia 94,000)", "stated"),
    "26892941": ("2000/m2", None, "per m2 x area"),
    "26892444": (122000, "Bank of Georgia", "stated"),
    "26888362": (330000, "Halyk", "stated"),
    "26889623": (116000, None, "stated"),
    "26877423": (275000, None, "stated"),
    "26869638": (147000, None, "stated"),
    "26391474": (125000, None, "stated"),
    "26862461": (140000, None, "stated"),
    "26861806": (141000, "TBC", "stated"),
    "26681373": ("2255/m2", None, "per m2 x area"),
    "26647176": (66200, "TBC", "stated"),
    "26851909": (80000, "Bank of Georgia", "stated"),
    "26004923": (43000, "TBC", "stated"),
    "26656681": (185000, None, "stated"),
    "26759778": (117000, "Bank of Georgia", "stated"),
    "26625088": (75000, None, "stated"),
    "26627126": (140000, None, "stated"),
    "26927825": (92000, None, "stated"),
    "26929265": (181000, None, "stated"),
    "26787393": (128000, None, "stated"),
    "26927265": (79500, "Bank of Georgia", "stated"),
    "26848758": (90000, "TBC", "stated"),
    "26823624": (92400, None, "stated"),
    "26384859": (169000, None, "stated"),
    "25146768": (262000, "TBC", "stated"),
    "26782344": (195000, "Basisbank", "stated"),
    "26656629": (262000, None, "stated"),
    "26210765": (105000, "Bank of Georgia", "stated"),
    "26298249": (143000, None, "stated"),
    "26138445": (268000, "Bank of Georgia", "stated"),
    "26853250": (79000, None, "stated"),
    "26929052": (125000, None, "stated"),
    "26890238": (125000, None, "stated"),
    "26867291": (185000, "TBC", "stated"),
    "26841774": (130000, None, "stated"),
    "25772861": (285000, None, "stated"),
    "26939404": (91000, "TBC", "stated"),
    "26937786": (82000, None, "stated"),
    "26755683": (131000, None, "given by user"),
    "26728820": (112000, None, "given by user"),
    "26156569": (100000, None, "given by user"),
    "26961812": (None, None, "price = appraisal"),
    "26765573": (None, None, "price = appraisal"),
    "26756115": (156500, None, "price = appraisal"),
    "26856441": (None, None, "price = appraisal"),
    "23459884": (None, None, "price = appraisal"),
    "26817401": (None, None, "price = appraisal"),
    "26818621": (None, None, "price = appraisal"),
    "26539777": (85000, None, "stated"),
    "26820321": (60000, "Bank of Georgia", "stated"),
    "26358622": (110000, None, "stated"),
    "26691065": (75000, "TBC (Bank of Georgia 73,000)", "stated"),
    "23990516": (131000, None, "stated"),
    "26849198": (105000, None, "stated"),
    "23869289": (102000, None, "stated"),
    # outside Tbilisi
    "26954252": (96000, "Bank of Georgia", "stated"),
    "26885355": (180000, "Bank of Georgia", "stated"),
    "26821522": (72700, "TBC", "stated"),
    # ss.ge
    "33508661": ("1500/m2", "Livo", "per m2 x area"),
    "37549015": (73000, None, "stated"),
    "36054578": (249000, "Bank of Georgia", "stated"),
    # found by scripts/find_bank_valuations.py, 10 Dec 2026
    "24875227": (199000, None, "stated"),
    "25819740": (153000, "TBC", "stated"),
    "25241541": (178000, None, "stated"),
    "26865477": (85000, None, "stated"),
    "26410093": (58000, "Bank of Georgia (Liberty 60,000)", "stated"),
    "26683115": (125000, None, "stated"),
    "26716679": (109000, "TBC", "stated"),
    "26844026": (82000, None, "stated"),
    "26679370": (92400, None, "stated"),
    "26886842": (130000, None, "stated"),
    "26969656": (66500, None, "stated"),
    "26970114": (100000, "Bank of Georgia", "stated"),
    "26533528": (102000, None, "stated"),
    "26747077": (70000, "TBC", "stated"),
    "26852560": (94000, None, "stated"),
    "26866716": (112000, "Bank of Georgia", "stated"),
    "24687777": (186000, None, "stated"),
    "25459324": (100000, None, "stated"),
    "26369133": (96000, None, "stated"),
    "26822418": (90000, "Halyk", "stated"),
    "24088520": (140000, "TBC", "stated"),
    "25747856": (146000, None, "stated"),
    "26188875": (88000, None, "stated"),
    "26572056": (89000, "Bank of Georgia", "stated"),
    "26627127": (116000, "Bank of Georgia", "stated"),
    "26691188": (100000, None, "stated"),
    "25400205": (169000, None, "stated"),
    "25507164": (130000, "Bank of Georgia", "stated"),
    "25537644": (114000, None, "stated"),
    "25837780": (521000, "Livo", "stated"),
    "26649027": (265000, "TBC", "stated"),
    "26714679": (123000, None, "stated"),
    "26740128": (170000, None, "stated"),
    "26810364": (260000, None, "stated"),
    "26857273": (109000, None, "stated"),
    "26941343": (120000, None, "stated"),
    "26956273": (161000, "Bank of Georgia", "stated"),
    "25291100": (176000, "TBC", "stated"),
    "26635963": (54000, None, "stated"),
    "26756360": (105000, None, "stated"),
    "26378289": (56000, None, "stated"),
    "26379612": (116000, "Bank of Georgia", "stated"),
    "26703845": (102000, None, "stated"),
    "26713897": (80000, None, "stated"),
    "26631083": (97000, None, "stated"),
    "23794481": (180000, None, "stated"),
    # Locked holdout (HOLDOUT below), found 11 Dec 2026
    "26955370": (70000, None, "stated"),
    # Locked holdout, found 11 Dec 2026 in the 10 Dec crawl and live search after tuning (hand-checked: a recent bank
    # valuation of the flat as listed; reposts of test flats, old valuations, parking or garage included, a house and
    # a flat with conflicting facts left out)
    "25241146": (160000, None, "stated"),
    "26470340": (300000, None, "stated"),
    "26808372": (126000, None, "stated"),
    "26573168": (120000, "TBC Bank", "stated"),
    "26743873": (60000, None, "stated"),
    "26810834": (65000, None, "stated"),
    "26930655": (80000, "TBC Bank", "stated"),
    # Locked holdout, found 13 Dec 2026 by text search on ss.ge (searchString) and myhome.ge (hand-checked as above)
    "36724912": (66000, None, "stated"),
    "35901092": (108000, None, "stated"),
    "36110223": (57000, "Bank of Georgia", "stated"),
    "36315098": (79600, None, "stated"),
    "37020674": (77000, "TBC", "stated"),
    "26986495": (62000, None, "stated"),
    "37355544": (131000, None, "stated"),
    "36138144": (65000, "Bank of Georgia", "stated"),
    "35825643": (155000, "TBC", "stated"),
    "36683054": (55000, "TBC and Credo", "stated"),
    "35933386": (98000, None, "stated"),
    "36683017": (95000, None, "stated"),
    "26768439": (135000, "Bank of Georgia", "stated"),
    "37504666": (107000, None, "stated"),
    "23901035": (140000, None, "stated"),
    "26989068": (162000, None, "stated"),
    "37423000": (240000, "TBC (Bank of Georgia 255,000)", "stated"),
    "36640910": (112000, None, "stated"),
    "26130544": (210000, None, "stated"),
    "37079407": (152000, None, "stated"),
    "37330216": (145000, None, "stated"),
    "27001171": (270000, "TBC", "stated"),
    "35682066": (140000, None, "stated"),
    "26940430": (185000, "TBC", "stated"),
    "35192210": (263000, "Bank of Georgia", "stated"),
    "37566110": (420000, None, "stated"),
    "26994327": (421000, None, "stated"),
    "37548814": (500000, None, "stated"),
    # Locked holdout, second search of 13 Dec 2026 and the weaker cases (HOLDOUT_WEAK), added at the user's word
    "25024606": (230000, None, "stated"),
    "26924690": (190000, None, "price = appraisal"),
    "37612454": (180000, None, "stated"),
    "26998524": (74000, None, "price = appraisal"),
    "26513002": (100000, None, "price = appraisal"),
    "37199290": (125000, None, "price = appraisal"),
    "36877826": (117000, None, "price = appraisal"),
    "35853933": (198000, None, "price = appraisal"),
    "37550095": (255000, None, "price = appraisal"),
    "37303034": (133000, None, "stated, no bank named"),
    "37376217": (98000, None, "stated, no bank named"),
    "37561410": (155000, None, "stated, no bank named"),
    "26521487": (106000, None, "stated"),
    "37655310": (86000, "TBC", "stated"),
}

# Notes on a figure, shown in bank_valuations.json only (never in the blind file).
NOTES = {
    "24875227": "Description: starting price $210,000, bank valuation $199,000.",
    "26679370": "Later reposts of the same Archi Alley flat by other agents state $86,000.",
    "26886842": "Offered at the bank valuation.",
    "26969656": "Offered at the bank valuation.",
    "25537644": "Valued about a month before the listing was posted.",
    "26714679": "Asking $127,000 with appliances and partial furniture, $122,000 without.",
    "26635963": "Has a parking space; the description does not say whether the valuation includes it.",
    "26631083": "Asking price includes parking; the description does not say whether the valuation does.",
    "26470340": "Has 1 covered parking space; the description does not say whether the valuation includes it.",
    "26808372": "Says 'for sale at the bank valuation price of $126,000' while asking $132,000.",
    "25241146": "153 m2 with an 80 m2 veranda; asking $135,000-145,000.",
    "37079407": "Valued in May 2026, per the description.",
    "23901035": "Listed since February 2026, reposted 12 Dec 2026 with the same valuation.",
    "35192210": "Description: valued by Bank of Georgia at exactly the asking price. Repost 35695740 says $265,000, 153 m2 and floor 13 in its fields but 12 in its text.",
    "37330216": "85 m2 living area plus a 40 m2 veranda; listed as 121 m2.",
    "37548814": "8 bedrooms and 8 bathrooms; the description says 200 m2, the listing 210 m2.",
    "37566110": "Duplex; the description says floors 14/15.",
    "36110223": "ss.ge lists the building as under construction; the description says the flat can be renovated right away.",
    "36640910": "Address field says 86 Mirian Mepe St, the description 84.",
}


# Apartments kept in the dataset (so blind keys do not shift) but left out of the test, by listing ID.
REMOVED = {
    "26631083": "Listing taken down; dropped from the test on the user's word, 11 Dec 2026.",
    "25400205": "Same flat as apt_054 (26384859): same photos, address, floor and bank figure; dropped on the user's word, 13 Dec 2026.",
    "26756360": "Same flat as apt_072 (26849198): same photos, area, floor and bank figure; dropped on the user's word, 13 Dec 2026.",
    "26937786": "Same flat as apt_010 (26892041): same photos and floor plan, area and floor; dropped on the user's word, 13 Dec 2026.",
}


# The locked holdout (the user, 11 Dec 2026): bank-valued listings found after the estimator was tuned, kept as a
# final exam. The normal blind test skips them; run them only with `scripts/blind_test.py --all --holdout`, and
# never change the estimator because of how they score. By listing ID.
HOLDOUT = {
    "26955370",  # Didube, 53 m2, 7/11, old building: "The bank valued it at $70,000; I am selling it for $75,000"
    "25241146",  # Avlabari, 153 m2, 6/6, new: "ბანკის მიერ შეფასებულია 160000$-ად"
    "26470340",  # Lisi lake, 250 m2, 2/4, new: "The bank appraised it at $300,000"
    "26808372",  # Ortachala, 107 m2, 4/4, old: "For sale at the bank valuation price of $126,000"
    "26573168",  # Digomi 1-9, 80 m2, 1/9, new (Green Diamond): "recently appraised by TBC Bank at 120,000 USD"
    "26743873",  # Mukhiani, 42 m2, 6/12, new: "appraised by the bank at $60,000"
    "26810834",  # Didi Digomi, 37 m2, 9/11, new: "appraised by the bank at $65,000"
    "26930655",  # Saburtalo, 34 m2, 8/8, old: "valued at $80,000 by TBC Bank"
    # found 13 Dec 2026
    "36724912",  # Didi Digomi, 47 m2, 3/3, new, bank $66,000
    "35901092",  # Didube, 53 m2, 2/10, new, bank $108,000
    "36110223",  # Didi Digomi, 53 m2, 11/22, green frame, building being finished, bank $57,000
    "36315098",  # Isani, 53 m2, 19/23, new, bank $79,600
    "37020674",  # Didi Digomi, 55 m2, 10/10, new, bank $77,000
    "26986495",  # Digomi 1-9, 57 m2, 6/7, new, green frame, bank $62,000
    "37355544",  # Saburtalo, 60 m2, 5/14, new, bank $131,000
    "36138144",  # Gldani, 61 m2, 9/9, old, bank $65,000
    "35825643",  # Saburtalo, 61 m2, 27/28, new, bank $155,000
    "36683054",  # Navtlugi, 62 m2, 1/2, old, bank $55,000
    "35933386",  # Gldani, 65 m2, 14/14, new, bank $98,000
    "36683017",  # Saburtalo, 72 m2, 1/5, new, black frame, bank $95,000
    "26768439",  # Saburtalo, 80 m2, 2/8, new, bank $135,000
    "37504666",  # Mukhiani, 83 m2, 13/24, green frame, building nearly finished, bank $107,000
    "23901035",  # Vera, 83.3 m2, 2/2, old, bank $140,000
    "26989068",  # Lisi lake, 85 m2, 4/12, new, bank $162,000
    "37423000",  # Saburtalo, 93 m2, 2/6, new, bank $240,000
    "36640910",  # Didi Digomi, 101 m2, 5/5, new, bank $112,000
    "26130544",  # Saburtalo, 115 m2, 1/3, old, bank $210,000
    "37079407",  # Didi Digomi, 116 m2, 13/13, new, bank $152,000
    "37330216",  # Didi Digomi, 121 m2 with a 40 m2 veranda, 8/8, new, bank $145,000
    "27001171",  # Saburtalo, 138 m2, 21/23, new, bank $270,000
    "35682066",  # Vazisubani, 140 m2, 3/9, old, bank $140,000
    "26940430",  # Didi Digomi, 140 m2, 9/10, new, bank $185,000
    "35192210",  # Saburtalo, 155 m2, 12/14, new, bank $263,000
    "37566110",  # Saburtalo, 185 m2 duplex, 13/14, new, bank $420,000
    "26994327",  # Lisi lake, 206 m2, 2/6, new, green frame, bank $421,000
    "37548814",  # Saburtalo, 210 m2 duplex, 2/2, new, bank $500,000
    "25024606",  # Abanotubani, 90 m2 duplex, 1/2, old, bank $230,000
    "26924690",  # Vake, 68 m2, 3/11, new, bank $190,000
    "37612454",  # Vake, 76 m2, 6/8, new, bank $180,000
    "26998524",  # Didi Digomi, 55 m2, 4/18, new, bank $74,000
    "26513002",  # Lisi lake, 60 m2, 9/14, new, bank $100,000
    "37199290",  # Chugureti, 73 m2, 2/9, new, bank $125,000
    "36877826",  # Didi Digomi, 77 m2, 16/16, new, bank $117,000
    "35853933",  # Lisi lake, 187 m2, 2/13, new, green frame, bank $198,000
    "37550095",  # near Polytechnic metro, 100 m2, 4/14, new, bank $255,000
    "37303034",  # Lisi lake, 70 m2, 2/5, new, bank $133,000
    "37376217",  # Didi Digomi, 77.5 m2, 12/13, bank $98,000
    "37561410",  # Saburtalo, 99 m2, 12/12, old, bank $155,000
    "26521487",  # Okrokana, 75.5 m2, 1/3, old, bank $106,000
    "37655310",  # Lisi lake, 54 m2, 2/4, new, bank $86,000
}


# Holdout flats whose bank figure or facts are weaker evidence: score them apart from the rest. Listing ID: why.
HOLDOUT_WEAK = {
    "26924690": "offered 'at the bank valuation price'; no figure stated",
    "37612454": "conflicting facts: the fields say floor 6/8, the description floor 4 of 14",
    "26998524": "offered 'at the bank valuation price'; no figure stated",
    "26513002": "offered 'at bank appraisal price'; no figure stated",
    "37199290": "offered 'at the bank valuation price'; no figure stated",
    "36877826": "offered 'at the bank valuation price'; no figure stated",
    "35853933": "offered 'at the bank valuation price'; no figure stated",
    "37550095": "offered 'at the bank valuation price', no figure stated; no neighbourhood or street",
    "37303034": "'the valuation is $133,000': no bank named",
    "37376217": "'valued at $98,000' without the parking: no bank named; ss.ge says old building, the text says built by Archi",
    "37561410": "'valued at $155,000': no bank named; asking $120,000",
    "26521487": "Okrokana is not in myhome.URBAN_IDS: the estimator may not be able to price it",
    "37655310": "not built yet: finished in May 2027, sold as a green frame",
}
