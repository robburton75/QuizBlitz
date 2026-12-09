from qlib import Bank, table

b = Bank("geography_expansion.csv", "Geography")

# Major non-capital cities -> country
cities = table("""
New York|United States|1
Los Angeles|United States|1
Chicago|United States|1
Houston|United States|2
San Francisco|United States|1
Seattle|United States|1
Miami|United States|1
Boston|United States|1
Las Vegas|United States|1
New Orleans|United States|1
Philadelphia|United States|2
Detroit|United States|2
Denver|United States|2
Atlanta|United States|2
Dallas|United States|2
San Diego|United States|2
Toronto|Canada|1
Vancouver|Canada|1
Montreal|Canada|1
Calgary|Canada|2
Quebec City|Canada|2
Winnipeg|Canada|3
Edmonton|Canada|3
Halifax|Canada|3
Guadalajara|Mexico|2
Monterrey|Mexico|2
Cancún|Mexico|1
Acapulco|Mexico|2
Tijuana|Mexico|2
Puebla|Mexico|3
São Paulo|Brazil|1
Rio de Janeiro|Brazil|1
Salvador|Brazil|3
Recife|Brazil|3
Manaus|Brazil|3
Porto Alegre|Brazil|3
Belo Horizonte|Brazil|3
Fortaleza|Brazil|3
Córdoba|Argentina|3
Rosario|Argentina|3
Mendoza|Argentina|3
Ushuaia|Argentina|3
Valparaíso|Chile|3
Punta Arenas|Chile|4
Medellín|Colombia|2
Cartagena|Colombia|2
Cali|Colombia|3
Guayaquil|Ecuador|3
Cusco|Peru|2
Arequipa|Peru|3
Santa Cruz de la Sierra|Bolivia|4
Maracaibo|Venezuela|3
Punta del Este|Uruguay|4
Manchester|United Kingdom|1
Liverpool|United Kingdom|1
Birmingham|United Kingdom|1
Glasgow|United Kingdom|1
Edinburgh|United Kingdom|1
Leeds|United Kingdom|1
Bristol|United Kingdom|1
Cork|Ireland|2
Galway|Ireland|2
Limerick|Ireland|2
Marseille|France|1
Lyon|France|1
Nice|France|1
Bordeaux|France|1
Toulouse|France|2
Strasbourg|France|2
Lille|France|2
Nantes|France|2
Montpellier|France|3
Cannes|France|1
Grenoble|France|3
Barcelona|Spain|1
Seville|Spain|1
Valencia|Spain|1
Málaga|Spain|2
Bilbao|Spain|2
Granada|Spain|2
Zaragoza|Spain|3
Palma|Spain|2
San Sebastián|Spain|2
Salamanca|Spain|3
Porto|Portugal|1
Faro|Portugal|2
Coimbra|Portugal|3
Braga|Portugal|3
Milan|Italy|1
Venice|Italy|1
Florence|Italy|1
Naples|Italy|1
Turin|Italy|1
Pisa|Italy|1
Bologna|Italy|2
Verona|Italy|2
Genoa|Italy|2
Palermo|Italy|2
Bari|Italy|3
Siena|Italy|2
Catania|Italy|3
Munich|Germany|1
Hamburg|Germany|1
Frankfurt|Germany|1
Cologne|Germany|1
Stuttgart|Germany|2
Düsseldorf|Germany|2
Dresden|Germany|2
Leipzig|Germany|2
Nuremberg|Germany|2
Hanover|Germany|2
Bremen|Germany|2
Dortmund|Germany|2
Heidelberg|Germany|3
Bonn|Germany|2
Salzburg|Austria|1
Innsbruck|Austria|2
Graz|Austria|3
Linz|Austria|3
Zurich|Switzerland|1
Geneva|Switzerland|1
Basel|Switzerland|2
Lausanne|Switzerland|2
Lucerne|Switzerland|2
Rotterdam|Netherlands|1
The Hague|Netherlands|2
Utrecht|Netherlands|2
Eindhoven|Netherlands|2
Antwerp|Belgium|1
Bruges|Belgium|1
Ghent|Belgium|2
Liège|Belgium|3
Aarhus|Denmark|2
Odense|Denmark|3
Gothenburg|Sweden|2
Malmö|Sweden|2
Uppsala|Sweden|3
Bergen|Norway|2
Trondheim|Norway|3
Stavanger|Norway|3
Tromsø|Norway|3
Turku|Finland|3
Tampere|Finland|3
Kraków|Poland|1
Gdańsk|Poland|2
Wrocław|Poland|2
Poznań|Poland|3
Łódź|Poland|3
Brno|Czech Republic|3
Košice|Slovakia|4
Debrecen|Hungary|4
Thessaloniki|Greece|2
Heraklion|Greece|3
Istanbul|Turkey|1
Izmir|Turkey|2
Antalya|Turkey|2
Bursa|Turkey|3
St Petersburg|Russia|1
Vladivostok|Russia|2
Novosibirsk|Russia|3
Yekaterinburg|Russia|3
Kazan|Russia|3
Sochi|Russia|2
Murmansk|Russia|3
Odesa|Ukraine|2
Kharkiv|Ukraine|2
Lviv|Ukraine|2
Split|Croatia|2
Dubrovnik|Croatia|1
Cluj-Napoca|Romania|3
Plovdiv|Bulgaria|3
Varna|Bulgaria|3
Novi Sad|Serbia|3
Mostar|Bosnia and Herzegovina|3
Kaunas|Lithuania|3
Tartu|Estonia|4
Alexandria|Egypt|1
Luxor|Egypt|2
Aswan|Egypt|2
Giza|Egypt|1
Casablanca|Morocco|1
Marrakesh|Morocco|1
Fez|Morocco|2
Tangier|Morocco|2
Lagos|Nigeria|1
Kano|Nigeria|3
Ibadan|Nigeria|3
Johannesburg|South Africa|1
Cape Town|South Africa|1
Durban|South Africa|1
Port Elizabeth (Gqeberha)|South Africa|3
Mombasa|Kenya|2
Zanzibar City|Tanzania|2
Dar es Salaam|Tanzania|2
Timbuktu|Mali|2
Benghazi|Libya|3
Kumasi|Ghana|3
Douala|Cameroon|3
Lubumbashi|Democratic Republic of the Congo|4
Bulawayo|Zimbabwe|3
Victoria Falls|Zimbabwe|3
Livingstone|Zambia|3
Mumbai|India|1
Kolkata|India|1
Chennai|India|2
Bengaluru|India|2
Hyderabad|India|2
Jaipur|India|2
Agra|India|1
Varanasi|India|2
Amritsar|India|2
Karachi|Pakistan|1
Lahore|Pakistan|2
Chittagong|Bangladesh|3
Kandy|Sri Lanka|3
Shanghai|China|1
Hong Kong|China|1
Guangzhou|China|2
Shenzhen|China|2
Chengdu|China|2
Wuhan|China|2
Xi'an|China|2
Chongqing|China|2
Harbin|China|3
Macau|China|2
Osaka|Japan|1
Kyoto|Japan|1
Hiroshima|Japan|1
Nagasaki|Japan|2
Yokohama|Japan|2
Sapporo|Japan|2
Nagoya|Japan|2
Kobe|Japan|2
Fukuoka|Japan|3
Busan|South Korea|2
Incheon|South Korea|2
Daegu|South Korea|3
Kaohsiung|Taiwan|3
Ho Chi Minh City|Vietnam|1
Da Nang|Vietnam|3
Hoi An|Vietnam|3
Chiang Mai|Thailand|2
Phuket|Thailand|2
Pattaya|Thailand|2
Siem Reap|Cambodia|2
Mandalay|Myanmar|3
Yangon|Myanmar|2
Penang (George Town)|Malaysia|3
Surabaya|Indonesia|3
Denpasar|Indonesia|3
Cebu City|Philippines|3
Dubai|United Arab Emirates|1
Sharjah|United Arab Emirates|2
Jeddah|Saudi Arabia|2
Mecca|Saudi Arabia|1
Medina|Saudi Arabia|2
Basra|Iraq|2
Mosul|Iraq|3
Isfahan|Iran|3
Shiraz|Iran|3
Tabriz|Iran|4
Aleppo|Syria|2
Homs|Syria|3
Tel Aviv|Israel|1
Haifa|Israel|2
Eilat|Israel|3
Aqaba|Jordan|3
Samarkand|Uzbekistan|3
Bukhara|Uzbekistan|3
Almaty|Kazakhstan|2
Kandahar|Afghanistan|3
Herat|Afghanistan|3
Sydney|Australia|1
Melbourne|Australia|1
Brisbane|Australia|1
Perth|Australia|1
Adelaide|Australia|1
Darwin|Australia|2
Hobart|Australia|2
Cairns|Australia|2
Alice Springs|Australia|2
Gold Coast|Australia|2
Auckland|New Zealand|1
Christchurch|New Zealand|2
Queenstown|New Zealand|2
Dunedin|New Zealand|3
Rotorua|New Zealand|3
Honolulu|United States|1
Anchorage|United States|2
""", 3)
for city, country, d in cities:
    b.add("Cities", int(d), f"In which country is the city of {city}?", country)

# US states: abbreviations and nicknames
states = table("""
Alabama|AL|Yellowhammer State|-
Alaska|AK|The Last Frontier|Anchorage
Arizona|AZ|Grand Canyon State|Phoenix
Arkansas|AR|The Natural State|Little Rock
California|CA|Golden State|Los Angeles
Colorado|CO|Centennial State|Denver
Connecticut|CT|Constitution State|Bridgeport
Delaware|DE|First State|Wilmington
Florida|FL|Sunshine State|Jacksonville
Georgia|GA|Peach State|Atlanta
Hawaii|HI|Aloha State|Honolulu
Idaho|ID|Gem State|Boise
Illinois|IL|Prairie State|Chicago
Indiana|IN|Hoosier State|Indianapolis
Iowa|IA|Hawkeye State|Des Moines
Kansas|KS|Sunflower State|Wichita
Kentucky|KY|Bluegrass State|Louisville
Louisiana|LA|Pelican State|New Orleans
Maine|ME|Pine Tree State|Portland
Maryland|MD|Old Line State|Baltimore
Massachusetts|MA|Bay State|Boston
Michigan|MI|Great Lakes State|Detroit
Minnesota|MN|North Star State|Minneapolis
Mississippi|MS|Magnolia State|Jackson
Missouri|MO|Show-Me State|Kansas City
Montana|MT|Treasure State|Billings
Nebraska|NE|Cornhusker State|Omaha
Nevada|NV|Silver State|Las Vegas
New Hampshire|NH|Granite State|Manchester
New Jersey|NJ|Garden State|Newark
New Mexico|NM|Land of Enchantment|Albuquerque
New York|NY|Empire State|New York City
North Carolina|NC|Tar Heel State|Charlotte
North Dakota|ND|Peace Garden State|Fargo
Ohio|OH|Buckeye State|Columbus
Oklahoma|OK|Sooner State|Oklahoma City
Oregon|OR|Beaver State|Portland
Pennsylvania|PA|Keystone State|Philadelphia
Rhode Island|RI|Ocean State|Providence
South Carolina|SC|Palmetto State|-
South Dakota|SD|Mount Rushmore State|Sioux Falls
Tennessee|TN|Volunteer State|Nashville
Texas|TX|Lone Star State|Houston
Utah|UT|Beehive State|Salt Lake City
Vermont|VT|Green Mountain State|Burlington
Virginia|VA|Old Dominion|Virginia Beach
Washington|WA|Evergreen State|Seattle
West Virginia|WV|Mountain State|Charleston
Wisconsin|WI|Badger State|Milwaukee
Wyoming|WY|Equality State|Cheyenne
""", 4)
easy_nick = {"California", "Florida", "Texas", "New York", "Georgia", "Hawaii", "Arizona", "Alaska"}
for st, ab, nick, big in states:
    b.add("US States", 2 if ab in ("CA", "TX", "NY", "FL") else 3, f"Which US state has the postal abbreviation {ab}?", st)
    b.add("US States", 2 if st in easy_nick else 3 if nick not in ("Old Line State", "Equality State", "Peace Garden State", "Treasure State") else 4,
          f"Which US state is nicknamed the {nick}?" if not nick.startswith(("The ", "Land", "Old Dominion")) else f"Which US state is nicknamed '{nick}'?", st)
    if big != "-": b.add("US States", 3 if st not in ("New York", "California", "Texas", "Illinois") else 2, f"What is the largest city in the US state of {st}?", big)

demonyms = table("""
Afghanistan|Afghan|2
Argentina|Argentine (Argentinian)|2
Bangladesh|Bangladeshi|2
Belgium|Belgian|1
Brazil|Brazilian|1
Cyprus|Cypriot|2
Czech Republic|Czech|1
Denmark|Dane (Danish)|1
Ecuador|Ecuadorian|2
Finland|Finn (Finnish)|1
Ghana|Ghanaian|2
Iceland|Icelander|2
Iraq|Iraqi|1
Madagascar|Malagasy|3
Monaco|Monégasque|4
Morocco|Moroccan|1
Netherlands|Dutch|1
New Zealand|New Zealander (Kiwi)|1
Norway|Norwegian|1
Philippines|Filipino|2
Poland|Pole (Polish)|1
Portugal|Portuguese|1
Spain|Spaniard (Spanish)|1
Sri Lanka|Sri Lankan|1
Sweden|Swede (Swedish)|1
Switzerland|Swiss|1
Thailand|Thai|1
Turkey|Turk (Turkish)|1
Yemen|Yemeni|2
Lesotho|Mosotho (plural Basotho)|4
Botswana|Motswana (plural Batswana)|4
Comoros|Comorian|3
Guam|Guamanian|3
Liechtenstein|Liechtensteiner|3
Luxembourg|Luxembourger|3
Kyrgyzstan|Kyrgyz|3
Laos|Lao (Laotian)|3
Myanmar|Burmese|3
Papua New Guinea|Papua New Guinean|2
Seychelles|Seychellois|4
Solomon Islands|Solomon Islander|3
Tajikistan|Tajik|3
Uzbekistan|Uzbek|3
Turkmenistan|Turkmen|3
Kazakhstan|Kazakh (Kazakhstani)|3
Andorra|Andorran|3
San Marino|Sammarinese|4
Bahrain|Bahraini|3
Qatar|Qatari|2
Oman|Omani|2
Kuwait|Kuwaiti|2
Saudi Arabia|Saudi|1
Israel|Israeli|1
Lebanon|Lebanese|1
Jordan|Jordanian|1
Syria|Syrian|1
Cameroon|Cameroonian|2
Ivory Coast|Ivorian|3
Burkina Faso|Burkinabé|4
Niger|Nigerien|3
Nigeria|Nigerian|1
Chad|Chadian|3
Mali|Malian|2
Malawi|Malawian|2
Malta|Maltese|1
Mauritius|Mauritian|2
Togo|Togolese|3
Benin|Beninese|3
Senegal|Senegalese|2
Guinea-Bissau|Bissau-Guinean|4
Cape Verde|Cape Verdean|3
Fiji|Fijian|2
Samoa|Samoan|2
Tonga|Tongan|2
Vanuatu|Ni-Vanuatu|4
Kiribati|I-Kiribati|4
Nauru|Nauruan|3
Tuvalu|Tuvaluan|3
Marshall Islands|Marshallese|3
Haiti|Haitian|2
Jamaica|Jamaican|1
Barbados|Barbadian (Bajan)|3
Trinidad and Tobago|Trinidadian (Trinbagonian)|3
Guyana|Guyanese|2
Suriname|Surinamese|3
Paraguay|Paraguayan|2
Uruguay|Uruguayan|2
Venezuela|Venezuelan|1
El Salvador|Salvadoran|3
Costa Rica|Costa Rican|2
Panama|Panamanian|2
Nicaragua|Nicaraguan|2
Honduras|Honduran|2
Guatemala|Guatemalan|2
Belize|Belizean|2
Greece|Greek|1
Croatia|Croatian (Croat)|1
Slovenia|Slovene (Slovenian)|2
Slovakia|Slovak|2
Bosnia and Herzegovina|Bosnian|2
Montenegro|Montenegrin|2
Albania|Albanian|2
Kosovo|Kosovar|3
Moldova|Moldovan|3
Belarus|Belarusian|2
Estonia|Estonian|2
Latvia|Latvian|2
Lithuania|Lithuanian|2
Armenia|Armenian|2
Azerbaijan|Azerbaijani|2
Georgia|Georgian|2
Mongolia|Mongolian|2
Nepal|Nepali (Nepalese)|2
Bhutan|Bhutanese|2
Maldives|Maldivian|2
Brunei|Bruneian|3
East Timor|Timorese|3
Djibouti|Djiboutian|3
Eritrea|Eritrean|3
Somalia|Somali|2
Ethiopia|Ethiopian|1
Rwanda|Rwandan|2
Burundi|Burundian|3
Zimbabwe|Zimbabwean|2
Zambia|Zambian|2
Namibia|Namibian|2
Angola|Angolan|2
Mozambique|Mozambican|2
Eswatini|Swazi|3
Sierra Leone|Sierra Leonean|3
Liberia|Liberian|2
Gambia|Gambian|2
Mauritania|Mauritanian|3
Libya|Libyan|2
Tunisia|Tunisian|2
Algeria|Algerian|2
Sudan|Sudanese|2
""", 3)
for c, dem, d in demonyms:
    b.add("Demonyms", int(d), f"What is the name for a person from {c}?", dem)

landmarks = table("""
Eiffel Tower|Paris|France|1
Colosseum|Rome|Italy|1
Leaning Tower of Pisa|Pisa|Italy|1
Big Ben|London|United Kingdom|1
Statue of Liberty|New York|United States|1
Sydney Opera House|Sydney|Australia|1
Taj Mahal|Agra|India|1
Christ the Redeemer|Rio de Janeiro|Brazil|1
Sagrada Família|Barcelona|Spain|1
Brandenburg Gate|Berlin|Germany|1
Acropolis|Athens|Greece|1
Burj Khalifa|Dubai|United Arab Emirates|1
Golden Gate Bridge|San Francisco|United States|1
Petronas Towers|Kuala Lumpur|Malaysia|2
Forbidden City|Beijing|China|2
Red Square|Moscow|Russia|1
St Basil's Cathedral|Moscow|Russia|2
Hagia Sophia|Istanbul|Turkey|2
Blue Mosque|Istanbul|Turkey|2
Alhambra|Granada|Spain|2
Arc de Triomphe|Paris|France|1
Louvre Museum|Paris|France|1
Notre-Dame Cathedral|Paris|France|1
Sacré-Cœur Basilica|Paris|France|2
Trevi Fountain|Rome|Italy|1
Pantheon|Rome|Italy|2
Rialto Bridge|Venice|Italy|2
Doge's Palace|Venice|Italy|2
Ponte Vecchio|Florence|Italy|2
Charles Bridge|Prague|Czech Republic|2
Neuschwanstein Castle|Schwangau|Germany|2
Atomium|Brussels|Belgium|2
Manneken Pis|Brussels|Belgium|2
Little Mermaid statue|Copenhagen|Denmark|2
Tivoli Gardens|Copenhagen|Denmark|2
Anne Frank House|Amsterdam|Netherlands|2
Rijksmuseum|Amsterdam|Netherlands|2
Prado Museum|Madrid|Spain|2
Guggenheim Museum Bilbao|Bilbao|Spain|3
Belém Tower|Lisbon|Portugal|3
Schönbrunn Palace|Vienna|Austria|2
Chain Bridge (Széchenyi)|Budapest|Hungary|3
Kremlin|Moscow|Russia|1
Hermitage Museum|St Petersburg|Russia|2
Space Needle|Seattle|United States|2
Hollywood Sign|Los Angeles|United States|1
Gateway Arch|St Louis|United States|3
Willis Tower|Chicago|United States|3
CN Tower|Toronto|Canada|1
Machu Picchu|Cusco Region|Peru|1
Chichen Itza|Yucatán|Mexico|2
Teotihuacan|Mexico City area|Mexico|3
Angkor Wat|Siem Reap|Cambodia|1
Borobudur|Central Java|Indonesia|3
Petra|Ma'an Governorate|Jordan|1
Great Pyramid of Giza|Giza|Egypt|1
Sphinx|Giza|Egypt|1
Abu Simbel|Aswan Governorate|Egypt|3
Valley of the Kings|Luxor|Egypt|2
Table Mountain|Cape Town|South Africa|1
Robben Island|Cape Town|South Africa|2
Uluru|Northern Territory|Australia|1
Great Barrier Reef|Queensland|Australia|1
Mount Fuji|Honshu|Japan|1
Fushimi Inari Shrine|Kyoto|Japan|2
Golden Pavilion (Kinkaku-ji)|Kyoto|Japan|3
Potala Palace|Lhasa|China|3
Terracotta Army|Xi'an|China|2
Shwedagon Pagoda|Yangon|Myanmar|3
Wat Arun|Bangkok|Thailand|3
Marina Bay Sands|Singapore|Singapore|2
Western Wall|Jerusalem|Israel|2
Dome of the Rock|Jerusalem|Israel|2
Stonehenge|Wiltshire|United Kingdom|1
Edinburgh Castle|Edinburgh|United Kingdom|1
Giant's Causeway|County Antrim|United Kingdom|2
Cliffs of Moher|County Clare|Ireland|2
Blarney Castle|County Cork|Ireland|2
Matterhorn|Valais|Switzerland|1
Mount Kilimanjaro|Kilimanjaro Region|Tanzania|1
Victoria Falls|Zambia/Zimbabwe border|Zambia and Zimbabwe|2
Iguazu Falls|Argentina/Brazil border|Argentina and Brazil|2
Angel Falls|Bolívar State|Venezuela|2
Moai statues|Easter Island|Chile|2
Galápagos Islands|Galápagos Province|Ecuador|1
Ha Long Bay|Quảng Ninh|Vietnam|2
Bran Castle|Transylvania|Romania|2
Meteora monasteries|Thessaly|Greece|3
Pamukkale|Denizli|Turkey|3
Cappadocia|Central Anatolia|Turkey|2
Mont-Saint-Michel|Normandy|France|2
Lake Bled|Upper Carniola|Slovenia|3
Plitvice Lakes|Lika-Senj|Croatia|3
Kinderdijk windmills|South Holland|Netherlands|3
Banff National Park|Alberta|Canada|2
Mount Rushmore|South Dakota|United States|1
Grand Canyon|Arizona|United States|1
Yellowstone National Park|Wyoming|United States|1
Niagara Falls|New York/Ontario border|United States and Canada|1
Sugarloaf Mountain|Rio de Janeiro|Brazil|2
Salar de Uyuni|Potosí|Bolivia|2
Torres del Paine|Patagonia|Chile|3
Perito Moreno Glacier|Santa Cruz Province|Argentina|3
Milford Sound|Fiordland|New Zealand|2
Bora Bora|Society Islands|French Polynesia|2
Serengeti|Mara and Simiyu|Tanzania|2
Okavango Delta|North-West District|Botswana|3
Lalibela rock-hewn churches|Amhara|Ethiopia|4
Great Mosque of Djenné|Djenné|Mali|4
Sheikh Zayed Grand Mosque|Abu Dhabi|United Arab Emirates|2
Gardens by the Bay|Singapore|Singapore|2
Tiananmen Square|Beijing|China|1
Gyeongbokgung Palace|Seoul|South Korea|3
Golden Temple|Amritsar|India|2
Gateway of India|Mumbai|India|2
India Gate|New Delhi|India|2
Sigiriya rock fortress|Central Province|Sri Lanka|3
Bagan temples|Mandalay Region|Myanmar|3
Persepolis|Fars Province|Iran|3
Ephesus|İzmir Province|Turkey|3
Delphi|Phocis|Greece|3
Pompeii|Campania|Italy|1
Alcatraz Island|San Francisco|United States|1
Times Square|New York|United States|1
Empire State Building|New York|United States|1
Buckingham Palace|London|United Kingdom|1
Tower Bridge|London|United Kingdom|1
""", 4)
NO_THE = {"Machu Picchu", "Chichen Itza", "Teotihuacan", "Angkor Wat", "Borobudur", "Petra", "Uluru", "Stonehenge",
          "Pompeii", "Persepolis", "Ephesus", "Delphi", "Cappadocia", "Pamukkale", "Bran Castle", "Mont-Saint-Michel",
          "Yellowstone National Park", "Banff National Park", "Milford Sound", "Bora Bora", "Salar de Uyuni", "Torres del Paine",
          "Edinburgh Castle", "Neuschwanstein Castle", "Robben Island", "Alcatraz Island", "Times Square", "Buckingham Palace",
          "Big Ben", "Red Square", "St Basil's Cathedral", "Blarney Castle", "Hagia Sophia", "Charles Bridge", "Schönbrunn Palace",
          "Plitvice Lakes", "Ha Long Bay", "Gyeongbokgung Palace", "Tiananmen Square", "Sugarloaf Mountain", "Table Mountain",
          "Wat Arun", "Marina Bay Sands", "Gardens by the Bay", "Mount Fuji", "Mount Kilimanjaro", "Mount Rushmore", "Lake Bled",
          "Tivoli Gardens", "Manneken Pis", "Sigiriya rock fortress", "Abu Simbel", "Fushimi Inari Shrine", "Angel Falls",
          "Iguazu Falls", "Niagara Falls", "Victoria Falls", "Perito Moreno Glacier", "Kinderdijk windmills", "Notre-Dame Cathedral",
          "Sacré-Cœur Basilica", "Christ the Redeemer", "Lalibela rock-hewn churches", "Bagan temples", "Meteora monasteries",
          "Moai statues", "Okavango Delta"}
for name, city, country, d in landmarks:
    if " and " in country:
        b.add("Landmarks", int(d), f"{name} lie on the border of which two countries?", country)
        continue
    thing = name if name in NO_THE else "the " + name
    if name == "Christ the Redeemer":
        thing = "the Christ the Redeemer statue"
    if name == "Bora Bora":
        country = "France (French Polynesia)"
    PL = {"Moai statues", "Petronas Towers", "Plitvice Lakes", "Kinderdijk windmills", "Lalibela rock-hewn churches", "Bagan temples",
          "Meteora monasteries", "Gardens by the Bay", "Tivoli Gardens", "Galápagos Islands", "Cliffs of Moher"}
    b.add("Landmarks", int(d), f"In which country {'are' if name in PL else 'is'} {thing}?", country)

geo = table("""
Rivers|1|What is the longest river in Africa?|Nile
Rivers|2|What is the longest river in South America?|Amazon
Rivers|2|What is the longest river in Europe?|Volga
Rivers|2|What is the longest river in Asia?|Yangtze
Rivers|2|What is the longest river in North America?|Missouri
Rivers|2|What is the longest river in Australia?|Murray
Rivers|2|What is the longest river in the United Kingdom?|Severn
Rivers|2|What is the longest river in France?|Loire
Rivers|2|Which river flows through Paris?|Seine
Rivers|1|Which river flows through London?|Thames
Rivers|2|Which river flows through Rome?|Tiber
Rivers|2|Which river flows through Vienna, Budapest and Belgrade?|Danube
Rivers|2|Which river flows through Cairo?|Nile
Rivers|2|Which river flows through Baghdad?|Tigris
Rivers|3|Which river flows through Lisbon?|Tagus
Rivers|3|Which river flows through Prague?|Vltava
Rivers|3|Which river flows through Warsaw?|Vistula
Rivers|3|Which river flows through Florence?|Arno
Rivers|3|Which river flows through Dublin?|Liffey
Rivers|3|Which river flows through Moscow?|Moskva
Rivers|3|Which river flows through St Petersburg?|Neva
Rivers|3|Which river flows through Seville?|Guadalquivir
Rivers|3|Which river flows through Cologne and Düsseldorf?|Rhine
Rivers|3|Which river flows through Hamburg and Dresden?|Elbe
Rivers|3|Which river flows through Lyon along with the Saône?|Rhône
Rivers|3|Which river flows through Glasgow?|Clyde
Rivers|3|Which river flows through Newcastle upon Tyne?|Tyne
Rivers|3|Which river flows through Liverpool?|Mersey
Rivers|3|Which river flows through Bangkok?|Chao Phraya
Rivers|3|Which river flows through Phnom Penh and Vientiane?|Mekong
Rivers|3|Which river flows through Buenos Aires into the Atlantic?|Río de la Plata
Rivers|3|Which river flows through Kyiv?|Dnieper
Rivers|2|Which river forms much of the border between the USA and Mexico?|Rio Grande
Rivers|2|Which river is sacred to Hindus and flows past Varanasi?|Ganges
Rivers|2|Which river carved out the Grand Canyon?|Colorado River
Rivers|2|Which river has the largest discharge of water in the world?|Amazon
Rivers|3|Which two rivers meet at Khartoum to form the Nile?|Blue Nile and White Nile
Rivers|3|Which river flows over Victoria Falls?|Zambezi
Rivers|3|Which river flows over Niagara Falls?|Niagara River
Rivers|3|Which river is known in China as the Huang He?|Yellow River
Rivers|3|Which river is known in China as the Chang Jiang?|Yangtze
Rivers|3|Which two rivers define ancient Mesopotamia?|Tigris and Euphrates
Rivers|3|Which river flows into the Caspian Sea and is Europe's longest?|Volga
Rivers|3|Which major river flows through Montreal and Quebec City?|St Lawrence River
Rivers|3|Into which sea does the Danube flow?|Black Sea
Rivers|3|Into which sea does the Nile flow?|Mediterranean Sea
Rivers|3|Into which body of water does the Mississippi River flow?|Gulf of Mexico
Rivers|4|Which river is the main tributary of the Mississippi and the longest in North America?|Missouri River
Rivers|4|What is the longest river on the Iberian Peninsula?|Tagus
Rivers|4|Which major river flows across Venezuela into the Atlantic?|Orinoco
Rivers|4|Which Russian river is the longest flowing into the Arctic Ocean?|Yenisei
Rivers|4|Which river passes through Basel, Strasbourg and Rotterdam?|Rhine
Rivers|4|Which river runs through Stratford-upon-Avon?|Avon
Rivers|4|Which river flows through Belfast?|Lagan
Rivers|4|Which river flows through Cardiff?|Taff
Rivers|4|Which river flows through Oxford, where it is called the Isis?|Thames
Rivers|4|Which river flows through Cambridge?|Cam
Rivers|4|Which river flows through York?|Ouse
Rivers|4|Which river flows through Bristol?|Avon
Rivers|4|Which river flows through Edinburgh's port of Leith?|Water of Leith
Rivers|4|Which river flows through Bordeaux?|Garonne
Rivers|4|Which river flows through Turin?|Po
Rivers|4|Which river flows through Bern?|Aare
Rivers|4|Which river flows through Munich?|Isar
Rivers|4|Which river flows through Frankfurt?|Main
Rivers|4|Which river flows through Madrid?|Manzanares
Rivers|4|Which river flows through Porto?|Douro
Rivers|4|Which river flows through Delhi?|Yamuna
Rivers|4|Which river flows through Shanghai into the Yangtze estuary?|Huangpu
Rivers|4|Which river flows through Seoul?|Han River
Rivers|4|Which river flows through Brisbane?|Brisbane River
Rivers|4|Which river flows through Perth, Western Australia?|Swan River
Rivers|4|Which river flows through Washington, D.C.?|Potomac
Rivers|4|Which river flows through Pittsburgh along with the Allegheny and Monongahela?|Ohio River
Mountains|1|What is the highest mountain in the world?|Mount Everest
Mountains|2|What is the second highest mountain in the world?|K2
Mountains|2|What is the highest mountain in Africa?|Mount Kilimanjaro
Mountains|2|What is the highest mountain in South America?|Aconcagua
Mountains|2|What is the highest mountain in North America?|Denali
Mountains|2|What is the highest mountain in Western Europe?|Mont Blanc
Mountains|2|What is the highest mountain in Japan?|Mount Fuji
Mountains|2|What is the highest mountain in the United Kingdom?|Ben Nevis
Mountains|2|What is the highest mountain in Wales?|Snowdon (Yr Wyddfa)
Mountains|2|What is the highest mountain in England?|Scafell Pike
Mountains|3|What is the highest mountain in Northern Ireland?|Slieve Donard
Mountains|3|What is the highest mountain in Ireland?|Carrauntoohil
Mountains|3|What is the highest mountain in Antarctica?|Mount Vinson
Mountains|3|What is the highest mountain in Australia's mainland?|Mount Kosciuszko
Mountains|3|What is the highest mountain in New Zealand?|Aoraki / Mount Cook
Mountains|3|What is the highest mountain in Spain, on Tenerife?|Mount Teide
Mountains|3|What is the highest mountain in Greece?|Mount Olympus
Mountains|3|What is the highest mountain in Turkey?|Mount Ararat
Mountains|3|What is the highest mountain in Canada?|Mount Logan
Mountains|3|What is the highest mountain in the contiguous United States?|Mount Whitney
Mountains|3|What is the highest mountain in Germany?|Zugspitze
Mountains|3|What is the highest mountain in Russia and Europe?|Mount Elbrus
Mountains|3|What is the highest mountain in Mexico?|Pico de Orizaba
Mountains|3|What is the highest active volcano in Europe?|Mount Etna
Mountains|2|Which volcano destroyed Pompeii in AD 79?|Mount Vesuvius
Mountains|3|Which US volcano erupted catastrophically in 1980?|Mount St Helens
Mountains|3|Which Indonesian volcano's 1883 eruption was heard thousands of kilometres away?|Krakatoa
Mountains|3|Which Indonesian volcano's 1815 eruption caused the "Year Without a Summer"?|Mount Tambora
Mountains|3|Which Icelandic volcano disrupted European air travel in 2010?|Eyjafjallajökull
Mountains|3|Which Philippine volcano had a huge eruption in 1991?|Mount Pinatubo
Mountains|2|Which mountain range contains Mount Everest?|Himalayas
Mountains|2|Which mountain range runs down the western side of South America?|Andes
Mountains|2|Which mountain range separates Europe from Asia in Russia?|Ural Mountains
Mountains|2|Which mountain range forms the border between France and Spain?|Pyrenees
Mountains|2|Which mountain range runs through Switzerland, Austria and northern Italy?|Alps
Mountains|2|Which mountain range runs down the spine of Italy?|Apennines
Mountains|3|Which mountain range runs through Morocco, Algeria and Tunisia?|Atlas Mountains
Mountains|3|Which mountain range curves through Romania, Ukraine and Slovakia?|Carpathians
Mountains|3|Which mountain range runs along the eastern USA?|Appalachian Mountains
Mountains|3|Which mountain range lies between the Black and Caspian Seas?|Caucasus
Mountains|3|Which mountain range runs through Norway and Sweden?|Scandinavian Mountains
Mountains|3|Which mountain range is often called the "backbone of England"?|Pennines
Mountains|3|Which mountain range in Scotland contains Ben Macdui?|Cairngorms
Mountains|3|Which mountain range in Western Asia includes K2?|Karakoram
Mountains|3|Which mountain range runs along eastern Australia?|Great Dividing Range
Mountains|3|Which mountain range in California includes Yosemite?|Sierra Nevada
Mountains|3|In which mountain range is the Matterhorn?|Alps
Mountains|3|On the border of which two countries is Mount Everest?|Nepal and China
Mountains|3|On the border of which two countries is K2?|Pakistan and China
Mountains|3|On the border of which two countries is Mont Blanc?|France and Italy
Mountains|3|On which Italian island is Mount Etna?|Sicily
Mountains|4|What is the highest mountain in Switzerland?|Dufourspitze (Monte Rosa)
Mountains|4|What is the third highest mountain in the world?|Kangchenjunga
Mountains|4|What is the highest mountain in Iran?|Mount Damavand
Mountains|4|What is the highest mountain in Austria?|Grossglockner
Mountains|4|What is the highest mountain in Africa's Atlas range?|Toubkal
Mountains|4|What is the highest mountain in Ethiopia?|Ras Dashen
Mountains|4|What is the second highest mountain in Africa?|Mount Kenya
Mountains|4|What is the highest point in the Netherlands' European territory?|Vaalserberg
Mountains|4|What is the highest mountain in Brazil?|Pico da Neblina
Mountains|4|What is the highest mountain in Malaysia, on Borneo?|Mount Kinabalu
Mountains|4|What is the highest mountain in Hawaii, measured from sea level?|Mauna Kea
Mountains|4|Which mountain, measured from its base on the ocean floor, is taller than Everest?|Mauna Kea
Lakes|1|What is the largest lake in the world by area?|Caspian Sea
Lakes|2|What is the largest freshwater lake by surface area?|Lake Superior
Lakes|2|What is the deepest lake in the world?|Lake Baikal
Lakes|2|What is the largest lake in Africa?|Lake Victoria
Lakes|2|What is the largest lake in the United Kingdom?|Lough Neagh
Lakes|3|Which lake is the highest navigable lake in the world, on the Peru-Bolivia border?|Lake Titicaca
Lakes|2|Which loch in Scotland is famous for a legendary monster?|Loch Ness
Lakes|3|What is the largest lake in England?|Windermere
Lakes|3|What is the largest lake in Wales?|Llyn Tegid (Bala Lake)
Lakes|3|What is the largest lake in Scotland by surface area?|Loch Lomond
Lakes|3|What is the largest lake in Italy?|Lake Garda
Lakes|3|What is the largest lake in Central Europe, in Hungary?|Lake Balaton
Lakes|3|Which lake is shared by Switzerland and France and has a city of the same name in English?|Lake Geneva
Lakes|3|Which lake borders Germany, Austria and Switzerland?|Lake Constance
Lakes|3|Which of the Great Lakes is entirely within the United States?|Lake Michigan
Lakes|3|What are the five Great Lakes?|Superior, Michigan, Huron, Erie and Ontario
Lakes|3|Which is the smallest of the Great Lakes by area?|Lake Ontario
Lakes|3|Which salt lake in Utah gives its name to the state capital?|Great Salt Lake
Lakes|3|Which lake on the Israel-Jordan border is the lowest point on land?|Dead Sea
Lakes|3|Which Central Asian lake shrank dramatically due to Soviet irrigation projects?|Aral Sea
Lakes|3|Which lake in Africa is the source of the White Nile?|Lake Victoria
Lakes|3|What is the largest lake in Australia, usually dry?|Kati Thanda-Lake Eyre
Lakes|3|What is the largest lake in Canada entirely within the country?|Great Bear Lake
Lakes|4|Which African lake is the longest freshwater lake in the world?|Lake Tanganyika
Lakes|4|Which lake in Malawi, Mozambique and Tanzania has more fish species than any other?|Lake Malawi
Lakes|4|Which Italian lake is famous for the town of Bellagio?|Lake Como
Lakes|4|Which Siberian lake holds about a fifth of Earth's unfrozen surface fresh water?|Lake Baikal
Lakes|4|What is the largest lake in Ireland's Republic?|Lough Corrib
Lakes|4|What is the largest lake in Sweden?|Vänern
Lakes|4|What is the largest lake in Europe?|Lake Ladoga
Islands|1|What is the largest island in the world?|Greenland
Islands|2|What is the second largest island in the world?|New Guinea
Islands|2|What is the largest island in the Mediterranean Sea?|Sicily
Islands|2|To which country does the island of Sardinia belong?|Italy
Islands|2|To which country does the island of Corsica belong?|France
Islands|2|To which country does Crete belong?|Greece
Islands|2|To which country do the Canary Islands belong?|Spain
Islands|2|To which country do the Balearic Islands belong?|Spain
Islands|2|To which country does Madeira belong?|Portugal
Islands|2|To which country do the Azores belong?|Portugal
Islands|2|To which country does Greenland belong?|Denmark
Islands|2|To which country do the Faroe Islands belong?|Denmark
Islands|2|To which country does Tasmania belong?|Australia
Islands|2|To which country does Bali belong?|Indonesia
Islands|2|To which country does Sumatra belong?|Indonesia
Islands|2|To which country does Hokkaido belong?|Japan
Islands|2|To which country does Sicily belong?|Italy
Islands|2|To which country do the Galápagos Islands belong?|Ecuador
Islands|2|To which country does Easter Island belong?|Chile
Islands|2|To which country does Hainan belong?|China
Islands|2|To which country does Svalbard belong?|Norway
Islands|2|To which country does Gotland belong?|Sweden
Islands|3|To which country does Jeju Island belong?|South Korea
Islands|3|To which country does Rhodes belong?|Greece
Islands|3|To which country does Santorini belong?|Greece
Islands|3|To which country does Mykonos belong?|Greece
Islands|3|To which country does Ibiza belong?|Spain
Islands|3|To which country does Tenerife belong?|Spain
Islands|3|To which country does Capri belong?|Italy
Islands|3|To which country does Lampedusa belong?|Italy
Islands|3|To which country does Bornholm belong?|Denmark
Islands|3|To which country does Zanzibar belong?|Tanzania
Islands|3|To which country does Socotra belong?|Yemen
Islands|3|To which country does Sakhalin belong?|Russia
Islands|3|To which country do the Lofoten Islands belong?|Norway
Islands|3|To which country does Phuket belong?|Thailand
Islands|3|To which country does Mindanao belong?|Philippines
Islands|3|To which country does Luzon belong?|Philippines
Islands|3|To which country does Java belong?|Indonesia
Islands|3|To which country does Honshu belong?|Japan
Islands|3|To which country does Okinawa belong?|Japan
Islands|3|To which country does Vancouver Island belong?|Canada
Islands|3|To which country does Prince Edward Island belong?|Canada
Islands|3|To which country does Newfoundland belong?|Canada
Islands|3|Which three countries share the island of Borneo?|Indonesia, Malaysia and Brunei
Islands|3|Which two countries share the island of Hispaniola?|Haiti and the Dominican Republic
Islands|3|Which two countries share the island of Ireland?|Ireland and the United Kingdom
Islands|3|Which two countries share the island of Timor?|Indonesia and East Timor
Islands|3|Which two countries share the island of New Guinea?|Indonesia and Papua New Guinea
Islands|3|Which two countries share the Caribbean island of Saint Martin?|France and the Netherlands
Islands|3|What is the largest island in the Caribbean?|Cuba
Islands|3|What is the largest island in Japan?|Honshu
Islands|3|What is the largest island of Hawaii?|Hawaii (the Big Island)
Islands|3|What is the largest island in Scotland?|Lewis and Harris
Islands|3|What is the largest island in England?|Isle of Wight
Islands|3|What is the largest Greek island?|Crete
Islands|3|What is the largest island in the Baltic Sea?|Gotland
Islands|3|Which island in the Atlantic is the UK overseas territory where Napoleon died?|Saint Helena
Islands|3|Which island did Napoleon escape from in 1815?|Elba
Islands|3|Which Indonesian island is home to wild Komodo dragons along with Rinca?|Komodo
Islands|3|Which African island nation is home to lemurs?|Madagascar
Islands|3|Which island group is home to Charles Darwin's famous finches?|Galápagos Islands
Islands|3|What is the name of the island in New York Harbor that was the main immigration station?|Ellis Island
Islands|3|Which island nation lies off the southern tip of India?|Sri Lanka
Islands|3|Which British Crown Dependency in the Irish Sea is famous for its TT motorcycle races?|Isle of Man
Islands|3|What is the largest of the Channel Islands?|Jersey
Islands|4|Which Scottish island group includes Mainland, Hoy and South Ronaldsay?|Orkney
Islands|4|What is the northernmost inhabited island group of the UK?|Shetland
Islands|4|Which Welsh island is connected to the mainland by the Menai Bridge?|Anglesey
Islands|4|What is the most populous island in the world?|Java
Islands|4|What is the largest island in the Mediterranean that is an independent country?|Cyprus
Islands|4|What is the largest island of New Zealand?|South Island
Islands|4|What is the largest island in Canada?|Baffin Island
Islands|4|Which island is the largest in the Indian Ocean?|Madagascar
Islands|4|Which island is the largest of the Philippines?|Luzon
Islands|4|Which Norwegian island is the site of the Global Seed Vault?|Spitsbergen
Islands|4|Which Pacific island chain includes Guam?|Mariana Islands
Islands|4|Which ocean island group is home to the Mauna Loa volcano?|Hawaii
Oceans & Seas|1|What is the largest ocean on Earth?|Pacific Ocean
Oceans & Seas|1|What is the smallest ocean on Earth?|Arctic Ocean
Oceans & Seas|2|What is the second largest ocean on Earth?|Atlantic Ocean
Oceans & Seas|2|What is the deepest point in the oceans?|Challenger Deep (Mariana Trench)
Oceans & Seas|2|Which ocean surrounds Antarctica?|Southern Ocean
Oceans & Seas|2|Which sea lies between Europe and Africa?|Mediterranean Sea
Oceans & Seas|2|Which sea lies between Saudi Arabia and Africa?|Red Sea
Oceans & Seas|2|Which sea lies between Italy and the Balkans?|Adriatic Sea
Oceans & Seas|2|Which sea lies between Greece and Turkey?|Aegean Sea
Oceans & Seas|2|Which sea lies between Scandinavia and the Baltic states?|Baltic Sea
Oceans & Seas|2|Which sea lies between Great Britain and Ireland?|Irish Sea
Oceans & Seas|2|Which sea lies between Great Britain and Scandinavia?|North Sea
Oceans & Seas|2|What is the narrow strait between England and France called in English?|Strait of Dover
Oceans & Seas|2|What is the narrow strait between Spain and Morocco called?|Strait of Gibraltar
Oceans & Seas|3|Which strait separates Asia from North America?|Bering Strait
Oceans & Seas|3|Which strait in Istanbul connects the Black Sea to the Sea of Marmara?|Bosphorus
Oceans & Seas|3|Which strait separates Australia's mainland from Tasmania?|Bass Strait
Oceans & Seas|3|Which strait separates New Zealand's North and South Islands?|Cook Strait
Oceans & Seas|3|Which strait links the Persian Gulf to the Gulf of Oman?|Strait of Hormuz
Oceans & Seas|3|Which strait separates Sicily from mainland Italy?|Strait of Messina
Oceans & Seas|3|Which strait lies between Malaysia and Sumatra?|Strait of Malacca
Oceans & Seas|3|Which strait at the tip of South America connects the Atlantic and Pacific?|Strait of Magellan
Oceans & Seas|3|Which passage lies between Cape Horn and Antarctica?|Drake Passage
Oceans & Seas|3|Which canal connects the Mediterranean Sea and the Red Sea?|Suez Canal
Oceans & Seas|3|Which canal connects the Atlantic and Pacific Oceans through Central America?|Panama Canal
Oceans & Seas|3|Which canal in Greece cuts through a narrow isthmus to the Peloponnese?|Corinth Canal
Oceans & Seas|3|Which sea has no coastline and is bounded by ocean currents in the North Atlantic?|Sargasso Sea
Oceans & Seas|3|Which sea is bordered by Ukraine, Russia, Turkey, Romania, Bulgaria and Georgia?|Black Sea
Oceans & Seas|3|Which sea separates the Korean Peninsula from Japan?|Sea of Japan (East Sea)
Oceans & Seas|3|Which sea lies between Vietnam and the Philippines?|South China Sea
Oceans & Seas|3|Which body of water lies between Iran and the Arabian Peninsula?|Persian Gulf
Oceans & Seas|3|Which bay off western France and northern Spain is famous for rough seas?|Bay of Biscay
Oceans & Seas|3|What is the largest bay in the world?|Bay of Bengal
Oceans & Seas|3|Which huge bay in Canada is connected to the Atlantic via Hudson Strait?|Hudson Bay
Oceans & Seas|3|Which sea lies between Australia and New Zealand?|Tasman Sea
Oceans & Seas|3|Which sea lies off the east coast of Australia and contains the Great Barrier Reef?|Coral Sea
Oceans & Seas|3|Which sea lies between Sweden and Finland in the northern Baltic?|Gulf of Bothnia
Oceans & Seas|4|Which sea lies between Crimea and Russia, connected to the Black Sea by the Kerch Strait?|Sea of Azov
Oceans & Seas|4|Which sea lies between Italy's west coast and Corsica, Sardinia and Sicily?|Tyrrhenian Sea
Oceans & Seas|4|Which sea lies between Greece's west coast and southern Italy?|Ionian Sea
Oceans & Seas|4|Which strait separates Denmark's Zealand from Sweden?|Øresund
Oceans & Seas|4|Which ocean current brings warm water from the Gulf of Mexico across the Atlantic towards Europe?|Gulf Stream
Oceans & Seas|4|What is the name of the cold current flowing north along the west coast of South America?|Humboldt Current
Oceans & Seas|4|Which Arctic sea route runs along the north coast of Russia?|Northern Sea Route
Oceans & Seas|4|Which Arctic sea route runs through the Canadian archipelago?|Northwest Passage
Deserts|1|What is the largest hot desert in the world?|Sahara
Deserts|2|What is the largest desert in the world, including cold deserts?|Antarctic Desert
Deserts|2|What is the driest non-polar desert in the world, in Chile?|Atacama Desert
Deserts|2|Which desert covers much of Mongolia and northern China?|Gobi Desert
Deserts|2|Which desert covers much of Botswana?|Kalahari Desert
Deserts|3|Which coastal desert in southern Africa is thought to be the oldest in the world?|Namib Desert
Deserts|3|Which desert lies between India and Pakistan?|Thar Desert
Deserts|3|Which huge sand desert covers much of southern Saudi Arabia?|Rub' al Khali (Empty Quarter)
Deserts|3|Which desert is home to Death Valley?|Mojave Desert
Deserts|3|Which desert spans southern Arizona and northern Mexico and is famous for saguaro cacti?|Sonoran Desert
Deserts|3|Which desert in north-west China has a name sometimes translated as "place of no return"?|Taklamakan Desert
Deserts|3|What is the largest desert in Australia?|Great Victoria Desert
Deserts|4|Which desert in Australia is famous for its long red sand dunes and lies in central Australia?|Simpson Desert
Deserts|4|Which desert covers much of Jordan's south and was used for filming Lawrence of Arabia?|Wadi Rum
Deserts|4|Which desert in Iran is known as the Dasht-e Kavir?|Great Salt Desert
Deserts|4|What is the term for a fertile area in a desert with a water source?|Oasis
Deserts|4|What is the name for a crescent-shaped sand dune?|Barchan
Physical Geography|1|What is the name for a large mass of slowly moving ice?|Glacier
Physical Geography|2|What is the name for a narrow inlet of the sea between high cliffs, common in Norway?|Fjord
Physical Geography|2|What is the name for a piece of land almost surrounded by water?|Peninsula
Physical Geography|2|What is the name for a narrow strip of land connecting two larger land areas?|Isthmus
Physical Geography|2|What is the name for a ring-shaped coral reef enclosing a lagoon?|Atoll
Physical Geography|2|What is the name for the area of land where a river splits before reaching the sea?|Delta
Physical Geography|2|What is the name for the wide mouth of a river where it meets the sea?|Estuary
Physical Geography|2|What is the name for the bend in a river?|Meander
Physical Geography|2|What is the name for a lake formed when a meander is cut off?|Oxbow lake
Physical Geography|2|What is the name for the start of a river?|Source
Physical Geography|2|What is the name for the place where a river meets the sea?|Mouth
Physical Geography|2|What is the name for the area of land drained by a river?|Drainage basin
Physical Geography|2|What is the name for a flat-topped hill with steep sides?|Mesa
Physical Geography|2|What is the name for a large, flat, elevated area of land?|Plateau
Physical Geography|2|What is the name for a deep, narrow valley with steep sides, often carved by a river?|Canyon (gorge)
Physical Geography|2|What is the imaginary line around the middle of the Earth called?|Equator
Physical Geography|2|What is the name for the line of latitude at about 23.4° north?|Tropic of Cancer
Physical Geography|2|What is the name for the line of latitude at about 23.4° south?|Tropic of Capricorn
Physical Geography|2|What is the line of longitude at 0° called?|Prime Meridian
Physical Geography|2|Through which London district does the Prime Meridian pass?|Greenwich
Physical Geography|3|What is the name for the line of latitude at about 66.5° north?|Arctic Circle
Physical Geography|3|What is the name for the line roughly following 180° longitude where the date changes?|International Date Line
Physical Geography|3|What is the name for the boundary between two tectonic plates moving apart?|Divergent boundary
Physical Geography|3|What is the name for the supercontinent that existed about 300 million years ago?|Pangaea
Physical Geography|3|What is the name for the ring of volcanoes and earthquakes around the Pacific?|Ring of Fire
Physical Geography|3|What is the name for the point on the surface directly above an earthquake's origin?|Epicentre
Physical Geography|3|What is the name for permanently frozen ground?|Permafrost
Physical Geography|3|What is the name for the treeless Arctic biome?|Tundra
Physical Geography|3|What is the name for the vast coniferous forest across Russia and Canada?|Taiga (boreal forest)
Physical Geography|3|What is the name for the grassland of Argentina?|Pampas
Physical Geography|3|What is the name for the grassland of Russia and Central Asia?|Steppe
Physical Geography|3|What is the name for the grassland of East Africa?|Savanna
Physical Geography|3|What is the name for the grassland of North America?|Prairie
Physical Geography|3|What is the name for the grassland of South Africa?|Veld
Physical Geography|3|What is the name for a seasonal wind bringing heavy rain to South Asia?|Monsoon
Physical Geography|3|What is the name for a tropical storm in the Atlantic?|Hurricane
Physical Geography|3|What is the name for a tropical storm in the western Pacific?|Typhoon
Physical Geography|3|What is the name for a tropical storm in the Indian Ocean?|Cyclone
Physical Geography|3|What is the name for a large sea wave caused by an earthquake?|Tsunami
Physical Geography|3|What is the name for a column of sand or rock left standing in the sea after erosion?|Sea stack
Physical Geography|3|What is the name for a long ridge of sand or shingle extending from the coast?|Spit
Physical Geography|3|What is the name for a hollow in a mountainside carved by a glacier?|Corrie (cirque)
Physical Geography|3|What is the name for a pile of rock debris left by a glacier?|Moraine
Physical Geography|3|What is the name for a hot spring that periodically shoots water into the air?|Geyser
Physical Geography|3|What is the name for a hole in the ground formed when the surface collapses?|Sinkhole
Physical Geography|3|What is the name for an icicle-shaped deposit hanging from a cave ceiling?|Stalactite
Physical Geography|3|What is the name for a deposit rising from a cave floor?|Stalagmite
Physical Geography|4|What is the name for a sharp mountain ridge between two corries?|Arête
Physical Geography|4|What is the name for a large isolated rock hill rising from a plain, like Uluru?|Inselberg
Physical Geography|4|What is the name for limestone scenery with caves, sinkholes and underground rivers?|Karst
Physical Geography|4|What is the name for a valley drowned by rising sea level, common in Cornwall?|Ria
Physical Geography|4|What is the name for the boundary between the Earth's crust and mantle?|Mohorovičić discontinuity (Moho)
Physical Geography|4|What is the name for a warming of Pacific waters that disrupts global weather?|El Niño
Physical Geography|4|What is the name for the dry, warm wind descending the lee side of the Alps?|Föhn
Physical Geography|4|What is the name for the cold north wind that blows down the Rhône valley?|Mistral
Physical Geography|4|What is the name for the hot dusty wind blowing from the Sahara into southern Europe?|Sirocco
Physical Geography|4|What is the name for the warm wind on the eastern side of the Rocky Mountains?|Chinook
Countries|1|Which is the largest country in the world by area?|Russia
Countries|2|What is the second largest country in the world by area?|Canada
Countries|2|What is the smallest country in the world?|Vatican City
Countries|2|What is the smallest country in Africa by area?|Seychelles
Countries|2|What is the largest country in Africa by area?|Algeria
Countries|2|What is the largest country in South America?|Brazil
Countries|2|What is the largest country in Europe entirely within the continent?|Ukraine
Countries|2|Which country is shaped like a boot?|Italy
Countries|2|Which country has the longest coastline in the world?|Canada
Countries|2|Which country has the most natural lakes?|Canada
Countries|2|Which two countries share the longest international border?|Canada and the United States
Countries|2|Which country is known as the Land of the Rising Sun?|Japan
Countries|2|Which country is known as the Land of a Thousand Lakes?|Finland
Countries|2|Which country is known as the Emerald Isle?|Ireland
Countries|2|Which country is known as the Land of Fire and Ice?|Iceland
Countries|3|Which country is known as the Land of the Thunder Dragon?|Bhutan
Countries|3|Which country is known as the Pearl of Africa?|Uganda
Countries|3|Which country is known as the Land of Smiles?|Thailand
Countries|3|Which country is known as the Land of the Long White Cloud?|New Zealand
Countries|3|Which country is called Hellas by its people?|Greece
Countries|3|Which country is called Nippon by its people?|Japan
Countries|3|Which country is called Suomi by its people?|Finland
Countries|3|Which country is called Hrvatska by its people?|Croatia
Countries|3|Which country is called Magyarország by its people?|Hungary
Countries|3|Which country is called Shqipëria by its people?|Albania
Countries|3|Which country is called Sakartvelo by its people?|Georgia
Countries|3|Which country is called Hayastan by its people?|Armenia
Countries|3|Which country is called Druk Yul by its people?|Bhutan
Countries|3|Which country is called Cymru in its own language?|Wales
Countries|3|Which country is called Éire in Irish?|Ireland
Countries|3|Which country was formerly known as Siam?|Thailand
Countries|3|Which country was formerly known as Persia?|Iran
Countries|3|Which country was formerly known as Ceylon?|Sri Lanka
Countries|3|Which country was formerly known as Burma?|Myanmar
Countries|3|Which country was formerly known as Abyssinia?|Ethiopia
Countries|3|Which country was formerly known as Rhodesia (Southern Rhodesia)?|Zimbabwe
Countries|3|Which country was formerly known as Northern Rhodesia?|Zambia
Countries|3|Which country was formerly known as the Gold Coast?|Ghana
Countries|3|Which country was formerly known as Kampuchea?|Cambodia
Countries|3|Which country was formerly known as Zaire?|Democratic Republic of the Congo
Countries|3|Which country was formerly known as Dahomey?|Benin
Countries|3|Which country was formerly known as Upper Volta?|Burkina Faso
Countries|3|Which country was formerly known as Swaziland?|Eswatini
Countries|3|Which country was formerly known as Tanganyika before uniting with Zanzibar?|Tanzania
Countries|3|Which country was formerly known as Dutch Guiana?|Suriname
Countries|3|Which country was formerly known as British Honduras?|Belize
Countries|3|Which country was formerly known as East Pakistan?|Bangladesh
Countries|3|Which country was formerly known as New Hebrides?|Vanuatu
Countries|3|Which country was formerly known as Nyasaland?|Malawi
Countries|3|Which country was formerly known as Basutoland?|Lesotho
Countries|3|Which country was formerly known as Bechuanaland?|Botswana
Countries|3|Which country was formerly known as South West Africa?|Namibia
Countries|4|Which country was formerly known as Ellice Islands?|Tuvalu
Countries|4|Which country was formerly known as Gilbert Islands?|Kiribati
Countries|4|Which country was formerly known as Malagasy Republic?|Madagascar
Countries|4|Which country was formerly known as Formosa?|Taiwan
Countries|4|Which country was formerly known as Kampuchea and the Khmer Republic?|Cambodia
Countries|3|Which country is completely surrounded by South Africa?|Lesotho
Countries|3|Which two countries are completely surrounded by Italy?|San Marino and Vatican City
Countries|3|Which two countries in the world are doubly landlocked?|Liechtenstein and Uzbekistan
Countries|3|What is the largest landlocked country in the world?|Kazakhstan
Countries|3|What are the only two landlocked countries in South America?|Bolivia and Paraguay
Countries|3|Which country has the most time zones, including overseas territories?|France
Countries|3|Which country spans 11 time zones on its mainland, the most of any contiguous country?|Russia
Countries|3|Which country borders the most other countries, tied with Russia at 14?|China
Countries|3|Which is the only country to have a non-rectangular national flag?|Nepal
Countries|3|Which two countries have square national flags?|Switzerland and Vatican City
Countries|3|What is the only country in the world whose name in English begins with "Q"?|Qatar
Countries|3|Which country is the only one in South America with English as its official language?|Guyana
Countries|3|Which country is the only one in Central America with English as its official language?|Belize
Countries|3|Which is the only country in mainland South America where Dutch is the official language?|Suriname
Countries|3|Which European country has the most islands?|Sweden
Countries|3|Which country is made up of more than 17,000 islands, the most of any country by some counts?|Indonesia
Countries|3|Which African country has the largest population?|Nigeria
Countries|3|Which country lies on both sides of the Bosphorus, in Europe and Asia?|Turkey
Countries|3|Which two continents does Egypt span?|Africa and Asia
Countries|4|Which country is the only one whose flag features a map of the country, besides Kosovo?|Cyprus
Countries|4|Which country has a flag featuring an AK-47 rifle?|Mozambique
Countries|4|Which country's flag features a cedar tree?|Lebanon
Countries|4|Which country's flag features a maple leaf?|Canada
Countries|4|Which country's flag features a dragon?|Bhutan
Countries|4|Which country's flag features an eagle eating a snake on a cactus?|Mexico
Countries|4|Which country's flag features a red maple leaf on a white square with red bands?|Canada
Countries|4|Which country's flag features the Southern Cross and the Union Jack with a large seven-pointed star?|Australia
Countries|4|Which country's flag has a red disc on a white background?|Japan
Countries|4|Which country's flag has a red disc on a green background?|Bangladesh
Countries|4|Which country's flag features a blue wheel called the Ashoka Chakra?|India
Countries|4|Which country's flag features a red dragon?|Wales
Countries|4|Which country's flag features a double-headed black eagle on red?|Albania
Countries|4|Which country's flag features a yin-yang symbol and four trigrams?|South Korea
Countries|4|Which country's flag features a Star of David?|Israel
Countries|4|Which country's flag features a green globe with a band reading "Ordem e Progresso"?|Brazil
Countries|4|Which country's flag features a sun with a face, called the Sun of May, along with Uruguay?|Argentina
Countries|4|Which country's flag features a crescent moon and a single star on a red background?|Turkey
Countries|4|Which country's flag features a cross of St Andrew, a white saltire on blue?|Scotland
Countries|4|Which country's flag is the oldest continuously used national flag, the Dannebrog?|Denmark
Countries|4|Which country's flag features a black, red and gold horizontal tricolour?|Germany
Countries|4|Which country's flag is a green, white and orange vertical tricolour?|Ireland
Countries|4|Which country's flag is a green, white and red vertical tricolour?|Italy
Countries|4|Which country's flag is a blue, white and red vertical tricolour?|France
Countries|4|Which country's flag is a red, white and blue horizontal tricolour, the oldest tricolour in use?|Netherlands
Countries|4|Which country's flag is a white, blue and red horizontal tricolour?|Russia
Countries|4|Which country's flag is a black, yellow and red vertical tricolour?|Belgium
Countries|4|Which country's flag is a white and red horizontal bicolour?|Poland
Countries|4|Which country's flag is a blue and yellow horizontal bicolour?|Ukraine
Countries|4|Which country's flag features a white cross on red?|Switzerland
Countries|4|Which country's flag features a yellow Nordic cross on blue?|Sweden
Countries|4|Which country's flag features a blue Nordic cross on white?|Finland
Countries|4|Which country's flag features a red Nordic cross outlined in white on blue?|Iceland
Countries|4|Which country's flag features a blue Nordic cross outlined in white on red?|Norway
Countries|4|Which country's flag is plain red with a yellow star in the centre?|Vietnam
Countries|4|Which country's flag features a black stripe, a gold stripe with a black star and green stripes in the Pan-African colours?|Ghana
Countries|4|Which country's flag features a Maasai shield and spears?|Kenya
Countries|4|Which country's flag features a crowned crane?|Uganda
Countries|4|Which country's flag features a parrot, the sisserou?|Dominica
Countries|4|Which country's flag features a bird of paradise?|Papua New Guinea
""", 4)
for sub, d, q, a in geo:
    b.add(sub, int(d), q, a)

b.write()
