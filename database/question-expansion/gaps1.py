"""Gap-fill batch 1: state/province capitals, former country names, former currencies."""
from qlib import Bank, table

g = Bank("geography_gaps_capitals_former.csv", "Geography")

us = table("""
Alabama|Montgomery
Alaska|Juneau
Arizona|Phoenix
Arkansas|Little Rock
California|Sacramento
Colorado|Denver
Connecticut|Hartford
Delaware|Dover
Florida|Tallahassee
Georgia|Atlanta
Hawaii|Honolulu
Idaho|Boise
Illinois|Springfield
Indiana|Indianapolis
Iowa|Des Moines
Kansas|Topeka
Kentucky|Frankfort
Louisiana|Baton Rouge
Maine|Augusta
Maryland|Annapolis
Massachusetts|Boston
Michigan|Lansing
Minnesota|Saint Paul
Mississippi|Jackson
Missouri|Jefferson City
Montana|Helena
Nebraska|Lincoln
Nevada|Carson City
New Hampshire|Concord
New Jersey|Trenton
New Mexico|Santa Fe
New York|Albany
North Carolina|Raleigh
North Dakota|Bismarck
Ohio|Columbus
Oklahoma|Oklahoma City
Oregon|Salem
Pennsylvania|Harrisburg
Rhode Island|Providence
South Carolina|Columbia
South Dakota|Pierre
Tennessee|Nashville
Texas|Austin
Utah|Salt Lake City
Vermont|Montpelier
Virginia|Richmond
Washington|Olympia
West Virginia|Charleston
Wisconsin|Madison
Wyoming|Cheyenne
""", 2)
EASY = {"Texas", "California", "Florida", "New York", "Massachusetts", "Georgia", "Hawaii", "Colorado", "Tennessee", "Arizona", "Utah", "Louisiana"}
cities = {}
for st, cap in us:
    cities.setdefault(cap, []).append(st)
for st, cap in us:
    d = 2 if st in EASY else 3
    g.add("US State Capitals", d, f"What is the capital of the US state of {st}?", cap)
    if len(cities[cap]) == 1 and cap not in ("Springfield", "Columbia", "Charleston", "Jackson", "Richmond", "Lincoln", "Salem", "Concord", "Dover", "Augusta", "Madison", "Columbus", "Albany"):
        g.add("US State Capitals", d, f"{cap} is the capital of which US state?", st)
for q, a in [("Which US state capital is the only one with no McDonald's restaurant?", "Montpelier, Vermont"),
             ("Which US state capital can only be reached by air or sea, not by road?", "Juneau, Alaska"),
             ("Which US state capital is the most populous?", "Phoenix, Arizona"),
             ("Which US state capital is the oldest, founded in 1610?", "Santa Fe, New Mexico"),
             ("Which US state capital sits at the highest elevation?", "Santa Fe, New Mexico"),
             ("What is the capital of the US territory of Puerto Rico?", "San Juan")]:
    g.add("US State Capitals", 3, q, a)

for region, rows, label in (
    ("Australian Capitals", """New South Wales|Sydney
Victoria|Melbourne
Queensland|Brisbane
Western Australia|Perth
South Australia|Adelaide
Tasmania|Hobart
Northern Territory|Darwin
Australian Capital Territory|Canberra""", "Australian state or territory"),
    ("Canadian Capitals", """British Columbia|Victoria
Alberta|Edmonton
Saskatchewan|Regina
Manitoba|Winnipeg
Ontario|Toronto
Quebec|Quebec City
New Brunswick|Fredericton
Nova Scotia|Halifax
Prince Edward Island|Charlottetown
Newfoundland and Labrador|St. John's
Yukon|Whitehorse
Northwest Territories|Yellowknife
Nunavut|Iqaluit""", "Canadian province or territory"),
    ("German State Capitals", """Bavaria|Munich
Baden-Württemberg|Stuttgart
North Rhine-Westphalia|Düsseldorf
Hesse|Wiesbaden
Lower Saxony|Hanover
Saxony|Dresden
Saxony-Anhalt|Magdeburg
Thuringia|Erfurt
Brandenburg|Potsdam
Mecklenburg-Vorpommern|Schwerin
Schleswig-Holstein|Kiel
Rhineland-Palatinate|Mainz
Saarland|Saarbrücken""", "German state"),
    ("US State Capitals", "", ""),
):
    if not rows:
        continue
    for line in rows.splitlines():
        st, cap = line.split("|")
        g.add(region, 3, f"What is the capital of the {label} of {st}?", cap)
        if cap not in ("Victoria",):
            g.add(region, 3, f"{cap} is the capital of which {label}?", st)
g.add("Canadian Capitals", 2, "Which city is the capital of Canada?", "Ottawa")

former = table("""
Sri Lanka|Ceylon|2
Thailand|Siam|1
Iran|Persia|1
Myanmar|Burma|1
Zimbabwe|Rhodesia (Southern Rhodesia)|2
Zambia|Northern Rhodesia|3
Malawi|Nyasaland|3
Ghana|Gold Coast|2
Benin|Dahomey|3
Burkina Faso|Upper Volta|3
Botswana|Bechuanaland|3
Lesotho|Basutoland|3
Tanzania (mainland)|Tanganyika|3
Democratic Republic of the Congo|Zaire|2
Namibia|South West Africa|3
Eswatini|Swaziland|2
Bangladesh|East Pakistan|2
Cambodia|Kampuchea|3
Taiwan|Formosa|2
Ethiopia|Abyssinia|2
Belize|British Honduras|3
Guyana|British Guiana|3
Suriname|Dutch Guiana|3
Indonesia|Dutch East Indies|3
Vanuatu|New Hebrides|3
Tuvalu|Ellice Islands|4
Kiribati|Gilbert Islands|4
Djibouti|French Somaliland (French Territory of the Afars and the Issas)|4
Mali|French Sudan|4
Central African Republic|Ubangi-Shari|4
Ireland|Irish Free State|3
North Macedonia|Republic of Macedonia (FYROM)|2
Czechia|Czech Republic (part of Czechoslovakia until 1993)|9
Turkey (official English name)|Türkiye|9
Iraq|Mesopotamia|9
""", 3)
for now, old, d in former:
    if d == "9":
        continue
    n = now.split(" (")[0]
    g.add("Former Country Names", int(d), f"What was the former name of {n}?" if n != "Tanzania" else "What was mainland Tanzania called before uniting with Zanzibar?", old)
    o = old.split(" (")[0]
    g.add("Former Country Names", int(d), f"Which present-day country was formerly known as {o}?", n if n != "Tanzania" else "Tanzania")

cities = table("""
Mumbai|Bombay|1
Chennai|Madras|2
Kolkata|Calcutta|2
Beijing|Peking|1
Ho Chi Minh City|Saigon|1
Istanbul|Constantinople|1
Oslo|Christiania|3
Tokyo|Edo|2
Jakarta|Batavia|3
Kinshasa|Léopoldville|4
Harare|Salisbury|3
Yangon|Rangoon|2
St Petersburg|Leningrad (and Petrograd)|2
Volgograd|Stalingrad|2
Nizhny Novgorod|Gorky|4
Yekaterinburg|Sverdlovsk|4
Gdańsk|Danzig|2
Kaliningrad|Königsberg|3
Bratislava|Pressburg|4
Ljubljana|Laibach|4
Dhaka|Dacca|3
Maputo|Lourenço Marques|4
New York City|New Amsterdam|1
Astana|Nur-Sultan (and Akmola, Tselinograd)|9
""", 3)
for now, old, d in cities:
    if d == "9":
        continue
    g.add("Former City Names", int(d), f"What was the former name of the city now called {now}?", old)
    g.add("Former City Names", int(d), f"Which city was formerly known as {old.split(' (')[0]}?", now)
g.write()

gk = Bank("currency_gaps_former.csv", "General Knowledge")
eur = table("""
France|French franc|1
Germany|Deutsche Mark|1
Italy|Italian lira|1
Spain|Spanish peseta|1
Portugal|Portuguese escudo|2
Netherlands|Dutch guilder|2
Belgium|Belgian franc|2
Austria|Austrian schilling|2
Ireland|Irish pound (punt)|2
Greece|Greek drachma|2
Finland|Finnish markka|3
Luxembourg|Luxembourg franc|3
Slovenia|Slovenian tolar|3
Cyprus|Cypriot pound|3
Malta|Maltese lira|3
Slovakia|Slovak koruna|3
Estonia|Estonian kroon|3
Latvia|Latvian lats|3
Lithuania|Lithuanian litas|3
Croatia|Croatian kuna|3
""", 3)
for c, cur, d in eur:
    gk.add("Former Currencies", int(d), f"What was the currency of {c} before it adopted the euro?", cur)
    gk.add("Former Currencies", int(d) + (1 if int(d) < 4 else 0), f"Which country used the {cur.split(' (')[0]} before switching to the euro?", c)
years = table("""
Croatia|2023
Lithuania|2015
Latvia|2014
Estonia|2011
Slovakia|2009
Malta|2008
Cyprus|2008
Slovenia|2007
Greece|2001
""", 2)
for c, y in years:
    gk.add("Former Currencies", 3, f"In what year did {c} adopt the euro?", y)
misc = table("""
Former Currencies|1|In what year did euro notes and coins enter circulation?|2002
Former Currencies|2|In what year was the euro introduced as an electronic currency?|1999
Former Currencies|2|In what year did the UK switch to decimal currency?|1971
Former Currencies|2|What was the date of UK decimalisation, known as "Decimal Day"?|15 February 1971
Former Currencies|2|How many old pence were in a pre-decimal British shilling?|12
Former Currencies|2|How many shillings were in a pre-decimal pound?|20
Former Currencies|2|How many old pence were in a pre-decimal pound?|240
Former Currencies|2|How much was a guinea worth in pre-decimal money?|21 shillings (£1 1s)
Former Currencies|2|What was a pre-decimal British coin worth a quarter of a penny called?|Farthing
Former Currencies|2|What was a pre-decimal British coin worth two shillings called?|Florin
Former Currencies|2|What was a pre-decimal British coin worth two shillings and sixpence called?|Half a crown
Former Currencies|2|How much was a crown worth in pre-decimal British money?|Five shillings
Former Currencies|2|What was a threepenny coin commonly called?|Thruppenny bit
Former Currencies|2|What was the slang name for a pre-decimal sixpence?|Tanner
Former Currencies|2|What was the slang name for a shilling?|Bob
Former Currencies|2|What does the "d" stand for in the pre-decimal "£sd"?|Denarius (pence)
Former Currencies|2|When was the £1 note replaced by a coin in England?|1983 (coin introduced)
Former Currencies|2|In what year did the 12-sided £1 coin enter circulation?|2017
Former Currencies|2|What was the currency of the Soviet Union?|Soviet rouble
Former Currencies|2|What was the currency of East Germany?|East German mark
Former Currencies|2|What was the currency of Yugoslavia?|Yugoslav dinar
Former Currencies|2|What was the currency of Czechoslovakia?|Czechoslovak koruna
Former Currencies|3|What was Brazil's currency before the real was introduced in 1994?|Cruzeiro real
Former Currencies|3|What was Ghana's currency called before 1965?|Ghanaian pound
Former Currencies|3|What was Mexico's currency renamed in 1993 when three zeros were removed?|New peso (nuevo peso)
Former Currencies|3|What was Turkey's currency renamed in 2005 when six zeros were removed?|New Turkish lira
Former Currencies|3|What was Zimbabwe's dollar notorious for in the late 2000s?|Hyperinflation (a 100-trillion-dollar note)
Former Currencies|3|What was Australia's currency before the Australian dollar in 1966?|Australian pound
Former Currencies|3|What was New Zealand's currency before the New Zealand dollar in 1967?|New Zealand pound
Former Currencies|3|What was South Africa's currency before the rand in 1961?|South African pound
Former Currencies|3|What was India's currency unit divided into before decimalisation in 1957?|16 annas (per rupee)
Former Currencies|3|What was the currency of Ecuador before it adopted the US dollar in 2000?|Sucre
Former Currencies|3|What was the currency of El Salvador before it adopted the US dollar in 2001?|Colón
Former Currencies|3|What was the currency of Peru before the sol (1991–2015 name "nuevo sol")?|Inti
Former Currencies|3|What was the currency of Argentina before the peso in 1992?|Austral
Former Currencies|3|What currency did Montenegro use before adopting the euro unilaterally?|Deutsche Mark
Former Currencies|3|What was the Spanish coin famous as "pieces of eight"?|Spanish dollar (real de a ocho)
Former Currencies|3|What was the gold coin of the Venetian Republic called?|Ducat
Former Currencies|3|What was the silver coin of ancient Rome called?|Denarius
Former Currencies|3|What was the gold coin of ancient Rome introduced by Augustus called?|Aureus
Former Currencies|3|What was the gold coin of the Byzantine Empire called?|Solidus (bezant)
Former Currencies|3|What was the silver coin of ancient Athens called?|Drachma
Former Currencies|3|What was the currency of Florence in the Middle Ages, a gold coin?|Florin
""", 4)
for sub, d, q, a in misc:
    if "(coin introduced)" in a:
        continue
    gk.add(sub, int(d), q, a)
gk.write()
