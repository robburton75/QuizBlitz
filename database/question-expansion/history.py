from qlib import Bank, table

b = Bank("history_expansion.csv", "History")

pres = table("""
1|George Washington|1789|Independent (no party)
2|John Adams|1797|Federalist
3|Thomas Jefferson|1801|Democratic-Republican
4|James Madison|1809|Democratic-Republican
5|James Monroe|1817|Democratic-Republican
6|John Quincy Adams|1825|Democratic-Republican
7|Andrew Jackson|1829|Democratic
8|Martin Van Buren|1837|Democratic
9|William Henry Harrison|1841|Whig
10|John Tyler|1841|Whig
11|James K. Polk|1845|Democratic
12|Zachary Taylor|1849|Whig
13|Millard Fillmore|1850|Whig
14|Franklin Pierce|1853|Democratic
15|James Buchanan|1857|Democratic
16|Abraham Lincoln|1861|Republican
17|Andrew Johnson|1865|National Union
18|Ulysses S. Grant|1869|Republican
19|Rutherford B. Hayes|1877|Republican
20|James A. Garfield|1881|Republican
21|Chester A. Arthur|1881|Republican
22|Grover Cleveland|1885|Democratic
23|Benjamin Harrison|1889|Republican
25|William McKinley|1897|Republican
26|Theodore Roosevelt|1901|Republican
27|William Howard Taft|1909|Republican
28|Woodrow Wilson|1913|Democratic
29|Warren G. Harding|1921|Republican
30|Calvin Coolidge|1923|Republican
31|Herbert Hoover|1929|Republican
32|Franklin D. Roosevelt|1933|Democratic
33|Harry S. Truman|1945|Democratic
34|Dwight D. Eisenhower|1953|Republican
35|John F. Kennedy|1961|Democratic
36|Lyndon B. Johnson|1963|Democratic
37|Richard Nixon|1969|Republican
38|Gerald Ford|1974|Republican
39|Jimmy Carter|1977|Democratic
40|Ronald Reagan|1981|Republican
41|George H. W. Bush|1989|Republican
42|Bill Clinton|1993|Democratic
43|George W. Bush|2001|Republican
44|Barack Obama|2009|Democratic
46|Joe Biden|2021|Democratic
""", 4)
def ordn(n):
    n = int(n)
    suf = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suf}"
famous = {"George Washington", "Abraham Lincoln", "John F. Kennedy", "Barack Obama", "Thomas Jefferson", "John Adams", "Franklin D. Roosevelt", "Joe Biden", "George W. Bush", "Bill Clinton", "Ronald Reagan", "Richard Nixon", "Theodore Roosevelt"}
for n, name, yr, party in pres:
    d = 2 if name in famous else 3 if int(n) > 25 else 4
    b.add("US Presidents", d, f"Who was the {ordn(n)} President of the United States?", name)
    b.add("US Presidents", min(4, d + 1), f"In what year did {name} first take office as US President?", yr)
    if party not in ("National Union",):
        b.add("US Presidents", 3 if d < 3 else 4, f"Which political party did US President {name} belong to?", party)
b.add("US Presidents", 3, "Which president served two non-consecutive terms as the 22nd and 24th President of the United States?", "Grover Cleveland")
b.add("US Presidents", 3, "Which US President was in office for only 31 days, dying of illness in 1841?", "William Henry Harrison")
for vp_of, vp in table("""
John Adams|Thomas Jefferson
George Washington|John Adams
Dwight D. Eisenhower|Richard Nixon
John F. Kennedy|Lyndon B. Johnson
Lyndon B. Johnson|Hubert Humphrey
Gerald Ford|Nelson Rockefeller
Jimmy Carter|Walter Mondale
Ronald Reagan|George H. W. Bush
George H. W. Bush|Dan Quayle
Bill Clinton|Al Gore
George W. Bush|Dick Cheney
Barack Obama|Joe Biden
Joe Biden|Kamala Harris
Warren G. Harding|Calvin Coolidge
Herbert Hoover|Charles Curtis
Woodrow Wilson|Thomas R. Marshall
William Howard Taft|James S. Sherman
""", 2):
    b.add("US Presidents", 3 if vp_of in famous else 4, f"Who served as Vice President under {vp_of}?", vp)

pms = table("""
Arthur Balfour|1902|Conservative|Henry Campbell-Bannerman
Henry Campbell-Bannerman|1905|Liberal|H. H. Asquith
H. H. Asquith|1908|Liberal|David Lloyd George
David Lloyd George|1916|Liberal|Bonar Law
Bonar Law|1922|Conservative|Stanley Baldwin
Ramsay MacDonald|1924|Labour|-
Neville Chamberlain|1937|Conservative|Winston Churchill
Clement Attlee|1945|Labour|Winston Churchill
Anthony Eden|1955|Conservative|Harold Macmillan
Harold Macmillan|1957|Conservative|Alec Douglas-Home
Alec Douglas-Home|1963|Conservative|Harold Wilson
Edward Heath|1970|Conservative|Harold Wilson
James Callaghan|1976|Labour|Margaret Thatcher
Margaret Thatcher|1979|Conservative|John Major
John Major|1990|Conservative|Tony Blair
Tony Blair|1997|Labour|Gordon Brown
Gordon Brown|2007|Labour|David Cameron
David Cameron|2010|Conservative|Theresa May
Theresa May|2016|Conservative|Boris Johnson
Boris Johnson|2019|Conservative|Liz Truss
Liz Truss|2022|Conservative|Rishi Sunak
Rishi Sunak|2022|Conservative|Keir Starmer
""", 4)
for name, yr, party, succ in pms:
    famous_pm = name in ("Margaret Thatcher", "Tony Blair", "David Cameron", "Theresa May", "Boris Johnson", "Gordon Brown", "John Major")
    d = 2 if famous_pm else 3 if int(yr) >= 1940 else 4
    b.add("UK Prime Ministers", d, f"In what year did {name} become UK Prime Minister?", yr)
    if succ != "-":
        b.add("UK Prime Ministers", d, f"Who succeeded {name} as UK Prime Minister?", succ)
    b.add("UK Prime Ministers", min(4, d + 1) if not famous_pm else 2, f"Which party did UK Prime Minister {name} lead?", party)

mons = table("""
William I|1066|Norman
William II|1087|Norman
Henry I|1100|Norman
Stephen|1135|Blois
Henry II|1154|Plantagenet
Richard I|1189|Plantagenet
John|1199|Plantagenet
Henry III|1216|Plantagenet
Edward I|1272|Plantagenet
Edward II|1307|Plantagenet
Edward III|1327|Plantagenet
Richard II|1377|Plantagenet
Henry IV|1399|Lancaster
Henry V|1413|Lancaster
Henry VI|1422|Lancaster
Edward IV|1461|York
Edward V|1483|York
Richard III|1483|York
Henry VII|1485|Tudor
Henry VIII|1509|Tudor
Edward VI|1547|Tudor
Mary I|1553|Tudor
Elizabeth I|1558|Tudor
James I|1603|Stuart
Charles I|1625|Stuart
Charles II|1660|Stuart
James II|1685|Stuart
Anne|1702|Stuart
George I|1714|Hanover
George II|1727|Hanover
George III|1760|Hanover
George IV|1820|Hanover
William IV|1830|Hanover
Victoria|1837|Hanover
Edward VII|1901|Saxe-Coburg and Gotha
George VI|1936|Windsor
Elizabeth II|1952|Windsor
Charles III|2022|Windsor
""", 3)
order = [m[0] for m in mons]
for i, (name, yr, house) in enumerate(mons):
    d = 2 if name in ("Henry VIII", "Elizabeth I", "Victoria", "Elizabeth II", "William I", "Charles III") else 3
    nm = "King " + name if name not in ("Mary I", "Elizabeth I", "Anne", "Victoria", "Elizabeth II") else "Queen " + name
    b.add("British Monarchs", d, f"In what year did {nm} come to the English or British throne?", yr)
    b.add("British Monarchs", d, f"To which royal house did {nm} belong?", f"House of {house}")
    if i + 1 < len(order) and name not in ("James II", "George V", "Edward VI"):
        nxt = order[i + 1]
        if name == "Edward VII":
            nxt = "George V"
        if name == "Charles I":
            continue
        b.add("British Monarchs", d + (1 if d < 4 else 0), f"Who succeeded {nm} on the throne?", nxt)

events = table("""
1066|the Battle of Hastings|1
1215|the signing of Magna Carta|1
1492|Christopher Columbus's first voyage to the Americas|1
1588|the defeat of the Spanish Armada|2
1605|the Gunpowder Plot|2
1666|the Great Fire of London|1
1776|the US Declaration of Independence|1
1789|the storming of the Bastille|2
1805|the Battle of Trafalgar|2
1815|the Battle of Waterloo|1
1912|the sinking of the Titanic|1
1914|the start of World War I|1
1918|the end of World War I|1
1939|the start of World War II|1
1945|the end of World War II|1
1969|the first Moon landing|1
1989|the fall of the Berlin Wall|1
1963|the assassination of John F. Kennedy|2
1865|the assassination of Abraham Lincoln|2
1917|the Russian Revolution|2
1929|the Wall Street Crash|2
1941|the attack on Pearl Harbor|2
1944|the D-Day landings in Normandy|2
1961|the construction of the Berlin Wall|2
1990|the reunification of Germany|2
1991|the dissolution of the Soviet Union|2
1997|the handover of Hong Kong to China|2
1986|the Chernobyl nuclear disaster|2
1347|the Black Death's arrival in Europe|3
1381|the Peasants' Revolt in England|3
1415|the Battle of Agincourt|2
1453|the fall of Constantinople to the Ottomans|3
1485|the Battle of Bosworth Field|2
1517|Martin Luther's Ninety-five Theses|3
1534|the Act of Supremacy making Henry VIII head of the Church of England|3
1620|the Mayflower's voyage to America|2
1642|the start of the English Civil War|3
1649|the execution of Charles I|2
1660|the Restoration of the English monarchy|3
1665|the Great Plague of London|2
1688|the Glorious Revolution|3
1707|the Acts of Union between England and Scotland|3
1746|the Battle of Culloden|3
1773|the Boston Tea Party|2
1783|the Treaty of Paris ending the American War of Independence|3
1801|the Act of Union creating the United Kingdom of Great Britain and Ireland|4
1804|Napoleon's coronation as Emperor of the French|3
1807|the abolition of the slave trade in the British Empire|3
1812|Napoleon's invasion of Russia|3
1833|the Slavery Abolition Act in the British Empire|3
1837|Queen Victoria's accession|2
1848|the publication of The Communist Manifesto|3
1854|the Charge of the Light Brigade|3
1859|the publication of Darwin's On the Origin of Species|3
1861|the start of the American Civil War|2
1867|the Canadian Confederation|3
1869|the opening of the Suez Canal|3
1871|the unification of Germany|3
1876|Alexander Graham Bell's telephone patent|3
1886|the dedication of the Statue of Liberty|3
1889|the opening of the Eiffel Tower|3
1901|the death of Queen Victoria|2
1903|the Wright brothers' first powered flight|2
1906|the San Francisco earthquake|3
1911|Roald Amundsen reaching the South Pole|3
1916|the Easter Rising in Dublin|3
1919|the Treaty of Versailles|2
1920|the founding of the League of Nations|3
1922|the discovery of Tutankhamun's tomb|2
1926|the UK General Strike|3
1928|the discovery of penicillin|2
1933|Adolf Hitler becoming Chancellor of Germany|3
1936|the abdication of Edward VIII|3
1938|the Munich Agreement|3
1940|the Dunkirk evacuation|3
1947|the independence and partition of India|2
1948|the founding of the State of Israel|2
1949|the founding of the People's Republic of China|3
1950|the start of the Korean War|3
1953|the coronation of Elizabeth II|2
1955|Rosa Parks's arrest in Montgomery|3
1957|the launch of Sputnik 1|3
1962|the Cuban Missile Crisis|2
1966|England winning the FIFA World Cup|1
1968|the assassination of Martin Luther King Jr.|2
1973|the UK joining the European Economic Community|3
1979|the Iranian Revolution|3
1982|the Falklands War|2
1984|the Bhopal gas disaster|3
1994|the end of apartheid with South Africa's first multiracial election|3
1994|the opening of the Channel Tunnel|2
1998|the Good Friday Agreement|3
2001|the September 11 attacks|1
2004|the Indian Ocean tsunami|2
2008|the collapse of Lehman Brothers|3
2016|the UK's Brexit referendum|1
2020|the UK formally leaving the European Union|2
1095|the call for the First Crusade|4
1170|the murder of Thomas Becket|4
1314|the Battle of Bannockburn|4
1346|the Battle of Crécy|4
1431|the execution of Joan of Arc|3
1455|the start of the Wars of the Roses|4
1497|John Cabot's voyage to North America|4
1519|the start of Magellan's circumnavigation voyage|4
1521|the fall of the Aztec capital Tenochtitlan|4
1536|the execution of Anne Boleyn|3
1572|the St Bartholomew's Day Massacre|4
1587|the execution of Mary, Queen of Scots|3
1603|the Union of the Crowns|3
1618|the start of the Thirty Years' War|4
1648|the Peace of Westphalia|4
1690|the Battle of the Boyne|3
1692|the Salem witch trials|3
1720|the South Sea Bubble|4
1755|the Lisbon earthquake|4
1770|James Cook's landing at Botany Bay|3
1788|the arrival of the First Fleet in Australia|3
1798|the Irish Rebellion|4
1819|the Peterloo Massacre|4
1825|the opening of the Stockton and Darlington Railway|4
1832|the Great Reform Act|4
1845|the start of the Great Irish Famine|3
1857|the Indian Rebellion (Indian Mutiny)|4
1863|the Gettysburg Address|3
1879|the Battle of Isandlwana|4
1884|the Berlin Conference on Africa|4
1899|the start of the Second Boer War|4
1905|Einstein's "miracle year" papers|4
1913|Emily Davison's death at the Epsom Derby|4
1915|the Gallipoli landings|3
1916|the Battle of the Somme|3
1918|women over 30 gaining the vote in the UK|3
1928|equal voting rights for women in the UK|4
1932|the opening of the Sydney Harbour Bridge|4
1937|the Hindenburg disaster|3
1943|the Battle of Stalingrad ending|4
1946|the first meeting of the UN General Assembly|4
1948|the founding of the NHS|2
1952|the Great Smog of London|4
1954|Roger Bannister's sub-four-minute mile|3
1956|the Suez Crisis|3
1960|the Sharpeville massacre|4
1965|the death of Winston Churchill|3
1967|the Six-Day War|3
1970|the Apollo 13 mission|3
1972|Bloody Sunday in Derry|3
1975|the fall of Saigon|3
1981|the wedding of Prince Charles and Lady Diana Spencer|2
1984|the start of the UK miners' strike|3
1985|the Live Aid concerts|2
1990|Nelson Mandela's release from prison|2
1991|the Gulf War (Operation Desert Storm)|3
1992|the Maastricht Treaty|4
1995|the Srebrenica massacre|4
1997|the death of Diana, Princess of Wales|2
1999|the euro's launch as an electronic currency|3
2002|euro notes and coins entering circulation|3
2003|the start of the Iraq War|2
2005|the 7/7 London bombings|3
2011|the Fukushima nuclear disaster|3
""", 3)
for yr, ev, d in events:
    b.add("Dates", int(d), f"What year saw {ev}?", yr)

inv = table("""
the telephone|Alexander Graham Bell|1
the light bulb (practical incandescent)|Thomas Edison|1
the World Wide Web|Tim Berners-Lee|1
the printing press with movable type in Europe|Johannes Gutenberg|1
the steam engine improved with a separate condenser|James Watt|2
the television (first working demonstration)|John Logie Baird|2
the aeroplane (first powered flight)|The Wright brothers|1
dynamite|Alfred Nobel|2
the phonograph|Thomas Edison|2
the radio (wireless telegraphy)|Guglielmo Marconi|2
the cotton gin|Eli Whitney|3
the spinning jenny|James Hargreaves|3
the spinning mule|Samuel Crompton|4
the water frame|Richard Arkwright|4
the flying shuttle|John Kay|4
the seed drill|Jethro Tull|3
the Rocket locomotive|George Stephenson|2
the jet engine (British)|Frank Whittle|3
the hovercraft|Christopher Cockerell|3
the bouncing bomb|Barnes Wallis|3
the cat's eye road reflector|Percy Shaw|3
the Davy safety lamp|Humphry Davy|3
the lightning rod|Benjamin Franklin|2
bifocal glasses|Benjamin Franklin|3
the mercury thermometer|Daniel Gabriel Fahrenheit|3
the polio vaccine (injected)|Jonas Salk|3
the smallpox vaccine|Edward Jenner|2
the stethoscope|René Laennec|4
the safety razor|King C. Gillette|3
the revolver|Samuel Colt|3
the machine gun (first fully automatic)|Hiram Maxim|4
the Morse code telegraph system|Samuel Morse|2
the alternating-current induction motor|Nikola Tesla|3
the diesel engine|Rudolf Diesel|2
the first practical petrol-powered car|Karl Benz|2
the moving assembly line for cars|Henry Ford|2
the pneumatic tyre (first practical)|John Boyd Dunlop|3
the vulcanisation of rubber|Charles Goodyear|3
the waterproof raincoat material|Charles Macintosh|3
the electric battery (voltaic pile)|Alessandro Volta|3
the first practical sewing machine with lockstitch in the USA|Elias Howe|4
the Kodak roll-film camera|George Eastman|3
the cinematograph|The Lumière brothers|3
the Braille reading system|Louis Braille|2
the periodic table|Dmitri Mendeleev|2
the theory of general relativity|Albert Einstein|1
the laws of motion|Isaac Newton|1
the theory of evolution by natural selection|Charles Darwin (with Alfred Russel Wallace)|1
the barometer|Evangelista Torricelli|3
the Analytical Engine design|Charles Babbage|3
the first published computer algorithm|Ada Lovelace|3
the Enigma code-breaking Bombe design|Alan Turing|3
the first programmable electronic computer, Colossus|Tommy Flowers|4
the ballpoint pen|László Bíró|3
the zip fastener (modern)|Gideon Sundback|4
the Post-it Note adhesive|Spencer Silver|4
the microwave oven|Percy Spencer|3
the Rubik's Cube|Ernő Rubik|2
the Walkman|Sony|3
the mobile phone (first handheld call)|Martin Cooper|4
the first commercial lithium-ion battery|Sony|4
the polygraph lie detector|John Augustus Larson|4
the hot-air balloon (first manned flight)|The Montgolfier brothers|3
the helicopter (first practical mass-produced)|Igor Sikorsky|3
the steam turbine|Charles Parsons|4
the electric motor (first demonstration of rotation)|Michael Faraday|3
the dynamo (electromagnetic induction)|Michael Faraday|3
the pasteurisation process|Louis Pasteur|2
the Bunsen burner|Robert Bunsen|2
the Geiger counter|Hans Geiger|2
the Celsius temperature scale|Anders Celsius|2
the Richter scale|Charles Richter|2
the Fahrenheit temperature scale|Daniel Gabriel Fahrenheit|2
the Kelvin temperature scale|Lord Kelvin|2
the saxophone|Adolphe Sax|2
the Ferris wheel|George Washington Gale Ferris Jr.|3
the Jacuzzi whirlpool bath|The Jacuzzi brothers|4
the sandwich (according to legend)|The Earl of Sandwich|2
the cardigan (named after)|The Earl of Cardigan|3
the guillotine (named after)|Joseph-Ignace Guillotin|3
the ophthalmoscope|Hermann von Helmholtz|4
the X-ray discovery|Wilhelm Röntgen|2
the discovery of radium and polonium|Marie and Pierre Curie|2
the discovery of insulin|Frederick Banting and Charles Best|3
the discovery of the structure of DNA|James Watson and Francis Crick|2
the discovery of the electron|J. J. Thomson|3
the discovery of the neutron|James Chadwick|4
the discovery of the atomic nucleus|Ernest Rutherford|3
the discovery of oxygen (published first)|Joseph Priestley|4
the discovery of hydrogen as an element|Henry Cavendish|4
the discovery of Neptune by observation|Johann Galle|4
the discovery of Pluto|Clyde Tombaugh|3
the discovery of Uranus|William Herschel|3
the discovery of Jupiter's four largest moons|Galileo Galilei|2
the heliocentric model of the Solar System|Nicolaus Copernicus|2
the three laws of planetary motion|Johannes Kepler|3
the first vaccine for rabies|Louis Pasteur|3
the cholera source traced to a water pump in London|John Snow|3
the antiseptic surgery techniques|Joseph Lister|3
the blood circulation theory|William Harvey|3
the first successful human heart transplant|Christiaan Barnard|3
the first IVF baby's treatment|Robert Edwards and Patrick Steptoe|4
Dolly the sheep's cloning|Ian Wilmut and Keith Campbell|4
""", 3)
SPECIAL = {
    "the first published computer algorithm": "Who wrote what is often called the first published computer algorithm?",
    "the cholera source traced to a water pump in London": "Who traced the source of an 1854 London cholera outbreak to a water pump?",
    "the first successful human heart transplant": "Who performed the first successful human-to-human heart transplant in 1967?",
    "the first IVF baby's treatment": "Which two British pioneers of IVF made possible the first 'test-tube baby' in 1978?",
    "Dolly the sheep's cloning": "Which scientists led the team that cloned Dolly the sheep?",
    "the Walkman": "Which company launched the Walkman portable cassette player in 1979?",
    "the first commercial lithium-ion battery": "Which company released the first commercial lithium-ion battery in 1991?",
    "the sandwich (according to legend)": "Who is the sandwich traditionally named after?",
}
DEV = ("the theory", "the laws", "the three laws", "the heliocentric", "the periodic", "the pasteurisation", "the blood",
       "the antiseptic", "the vulcanisation", "the first vaccine", "the smallpox", "the polio", "the Celsius", "the Kelvin",
       "the Fahrenheit", "the Richter", "the Braille")
for thing, who, d in inv:
    if thing in SPECIAL:
        q = SPECIAL[thing]
    elif thing.startswith("the discovery"):
        q = f"Who is credited with {thing}?"
    elif "(named after)" in thing:
        q = f"Who is {thing.replace(' (named after)', '')} named after?"
    elif thing.startswith(DEV):
        q = f"Who developed {thing}?"
    else:
        q = f"Who is credited with inventing {thing}?"
    b.add("Inventions & Discoveries", int(d), q, who)

misc = table("""
Ancient History|1|Which ancient civilisation built the pyramids at Giza?|Ancient Egyptians
Ancient History|2|Which Egyptian pharaoh's tomb was discovered almost intact by Howard Carter?|Tutankhamun
Ancient History|2|Which Macedonian king conquered an empire stretching from Greece to India?|Alexander the Great
Ancient History|2|Which Roman general crossed the Rubicon in 49 BC?|Julius Caesar
Ancient History|2|On what date was Julius Caesar assassinated?|15 March 44 BC (the Ides of March)
Ancient History|2|Who was the first Roman emperor?|Augustus
Ancient History|2|Which Carthaginian general crossed the Alps with elephants?|Hannibal
Ancient History|2|Which Roman emperor is said to have "fiddled while Rome burned"?|Nero
Ancient History|2|Which Roman emperor built a wall across northern England?|Hadrian
Ancient History|2|Which queen of the Iceni led a revolt against the Romans in AD 60-61?|Boudica
Ancient History|2|What was the Roman name for London?|Londinium
Ancient History|2|Which famous Egyptian queen had relationships with Julius Caesar and Mark Antony?|Cleopatra
Ancient History|2|Which ancient wonder stood in the harbour of Rhodes?|Colossus of Rhodes
Ancient History|2|Which is the only one of the Seven Wonders of the Ancient World still standing?|Great Pyramid of Giza
Ancient History|3|Which ancient wonder was in Babylon?|Hanging Gardens of Babylon
Ancient History|3|Which ancient wonder stood in Alexandria's harbour?|Lighthouse of Alexandria
Ancient History|3|Which ancient wonder was at Olympia?|Statue of Zeus
Ancient History|3|Which ancient wonder was in Ephesus?|Temple of Artemis
Ancient History|3|Which ancient wonder was in Halicarnassus?|Mausoleum at Halicarnassus
Ancient History|3|Which Roman emperor made Christianity legal with the Edict of Milan?|Constantine the Great
Ancient History|3|Which Roman emperor appointed his horse Incitatus as a priest, according to legend?|Caligula
Ancient History|3|Which Roman emperor was the last of the "Five Good Emperors" and wrote Meditations?|Marcus Aurelius
Ancient History|3|Which Roman emperor completed the Colosseum in AD 80?|Titus
Ancient History|3|Who was the Roman emperor when Jesus was born?|Augustus
Ancient History|3|What was the Roman name for Scotland?|Caledonia
Ancient History|3|What was the Roman name for Wales?|Cambria
Ancient History|3|What was the Roman name for Ireland?|Hibernia
Ancient History|3|What was the Roman name for Britain?|Britannia
Ancient History|3|What was the Roman name for France?|Gaul
Ancient History|3|What was the Roman name for Spain and Portugal?|Hispania
Ancient History|3|What was the Roman name for Bath?|Aquae Sulis
Ancient History|3|What was the Roman name for York?|Eboracum
Ancient History|3|In which year did the Western Roman Empire traditionally fall?|AD 476
Ancient History|3|Which Germanic chieftain deposed the last Western Roman emperor?|Odoacer
Ancient History|3|Which volcano buried Herculaneum along with Pompeii?|Mount Vesuvius
Ancient History|3|Which Greek city-state was famous for its warrior society?|Sparta
Ancient History|3|At which battle did 300 Spartans make a famous stand in 480 BC?|Battle of Thermopylae
Ancient History|3|Which battle in 490 BC gave its name to a long-distance running race?|Battle of Marathon
Ancient History|3|Which Athenian statesman gave his name to Athens' golden age in the 5th century BC?|Pericles
Ancient History|3|Which Persian king was defeated at Marathon?|Darius I
Ancient History|3|Which Persian king led the invasion defeated at Salamis?|Xerxes I
Ancient History|3|Which Greek philosopher was sentenced to death by drinking hemlock?|Socrates
Ancient History|3|Who was Alexander the Great's tutor?|Aristotle
Ancient History|3|Which ancient city was home to the famous library founded by the Ptolemies?|Alexandria
Ancient History|3|What writing system did the ancient Egyptians use?|Hieroglyphics
Ancient History|3|Which stone helped scholars decipher Egyptian hieroglyphs?|Rosetta Stone
Ancient History|3|Who deciphered Egyptian hieroglyphs in 1822?|Jean-François Champollion
Ancient History|3|What writing system, made of wedge-shaped marks, was used in Mesopotamia?|Cuneiform
Ancient History|3|Which Babylonian king created one of the earliest written law codes?|Hammurabi
Ancient History|3|Which pharaoh built the Great Pyramid of Giza?|Khufu
Ancient History|3|Which female pharaoh ruled Egypt in the 15th century BC?|Hatshepsut
Ancient History|3|Which pharaoh introduced worship of the sun disc Aten?|Akhenaten
Ancient History|3|Which pharaoh, called "the Great", built Abu Simbel?|Ramesses II
Ancient History|3|Which Chinese emperor was buried with the Terracotta Army?|Qin Shi Huang
Ancient History|3|Which Chinese dynasty gave its name to the main ethnic group in China?|Han dynasty
Ancient History|3|Which trade route linked China with the Mediterranean?|Silk Road
Ancient History|3|Which Indian emperor converted to Buddhism after the Kalinga War?|Ashoka
Ancient History|3|In which modern country was the ancient city of Troy?|Turkey
Ancient History|3|Who excavated the site believed to be Troy in the 1870s?|Heinrich Schliemann
Ancient History|3|Which ancient civilisation built Machu Picchu?|Inca
Ancient History|3|Which civilisation built the city of Tenochtitlan?|Aztecs
Ancient History|3|Which civilisation built Chichen Itza?|Maya
Ancient History|3|Which Spanish conquistador defeated the Aztec Empire?|Hernán Cortés
Ancient History|3|Which Spanish conquistador defeated the Inca Empire?|Francisco Pizarro
Ancient History|3|Who was the last Aztec emperor to rule before the Spanish conquest, meeting Cortés?|Moctezuma II
Ancient History|4|Who was the last Inca emperor, executed by Pizarro in 1533?|Atahualpa
Ancient History|4|What was the capital of the Inca Empire?|Cusco
Ancient History|4|Which Phoenician city founded Carthage?|Tyre
Ancient History|4|Which war ended with the destruction of Carthage in 146 BC?|Third Punic War
Ancient History|4|Which Roman general defeated Hannibal at Zama?|Scipio Africanus
Ancient History|4|Which slave led a major revolt against Rome in 73-71 BC?|Spartacus
Ancient History|4|Which three men formed the First Triumvirate?|Julius Caesar, Pompey and Crassus
Ancient History|4|Which battle in 31 BC saw Octavian defeat Antony and Cleopatra?|Battle of Actium
Ancient History|4|Which Roman emperor divided the empire into East and West administrations?|Diocletian
Ancient History|4|What was the capital of the Eastern Roman (Byzantine) Empire?|Constantinople
Ancient History|4|Which Byzantine emperor built the Hagia Sophia as it stands today?|Justinian I
Ancient History|4|Which Roman wall in Scotland lies north of Hadrian's Wall?|Antonine Wall
Ancient History|4|Which Roman emperor led the invasion of Britain in AD 43?|Claudius
Ancient History|4|Which Hunnic ruler was known as the "Scourge of God"?|Attila
Ancient History|4|Which Germanic people sacked Rome in AD 410?|Visigoths
Ancient History|4|Which Germanic people sacked Rome in AD 455?|Vandals
Medieval History|2|Which king of Wessex is the only English king called "the Great"?|Alfred the Great
Medieval History|2|Which king won the Battle of Hastings?|William the Conqueror
Medieval History|2|Which king was killed at the Battle of Hastings?|Harold II (Harold Godwinson)
Medieval History|2|What great survey of England was completed in 1086?|Domesday Book
Medieval History|2|Which English king was known as "the Lionheart"?|Richard I
Medieval History|2|Which English king signed Magna Carta?|King John
Medieval History|2|Which Scottish knight led resistance against Edward I and was executed in 1305?|William Wallace
Medieval History|2|Which Scottish king won the Battle of Bannockburn?|Robert the Bruce
Medieval History|2|Which French heroine led troops at the siege of Orléans?|Joan of Arc
Medieval History|2|What plague killed a third or more of Europe's population in the 14th century?|Black Death
Medieval History|2|Which conflict between England and France lasted from 1337 to 1453?|Hundred Years' War
Medieval History|2|Which civil wars were fought between the Houses of Lancaster and York?|Wars of the Roses
Medieval History|2|Which Mongol leader founded the largest contiguous land empire in history?|Genghis Khan
Medieval History|2|Which Venetian merchant travelled to the court of Kublai Khan?|Marco Polo
Medieval History|3|Which Archbishop of Canterbury was murdered in his cathedral in 1170?|Thomas Becket
Medieval History|3|Which King of the Franks was crowned Emperor of the Romans in AD 800?|Charlemagne
Medieval History|3|Which Viking was said to be the first European to reach North America, around AD 1000?|Leif Erikson
Medieval History|3|Which English king was known as "Longshanks"?|Edward I
Medieval History|3|Which English king was known as "the Confessor"?|Edward the Confessor
Medieval History|3|Which king was known as "Lackland"?|King John
Medieval History|3|Which English king led the victory at Agincourt?|Henry V
Medieval History|3|Which king was found buried under a car park in Leicester in 2012?|Richard III
Medieval History|3|Which two princes disappeared in the Tower of London in 1483?|Edward V and Richard of Shrewsbury
Medieval History|3|Who led the English Peasants' Revolt of 1381?|Wat Tyler
Medieval History|3|Which Mongol ruler founded the Yuan dynasty in China?|Kublai Khan
Medieval History|3|Which Muslim leader recaptured Jerusalem from the Crusaders in 1187?|Saladin
Medieval History|3|Which military order of knights was founded to protect pilgrims and was suppressed in 1312?|Knights Templar
Medieval History|3|In which year did the Norman invasion of England take place?|1066
Medieval History|3|Which tapestry depicts the Norman conquest of England?|Bayeux Tapestry
Medieval History|3|Which Anglo-Saxon ship burial was discovered in Suffolk in 1939?|Sutton Hoo
Medieval History|3|Which monastery on Lindisfarne was raided by Vikings in 793?|Lindisfarne Priory
Medieval History|3|What was the name for the area of England under Viking control?|Danelaw
Medieval History|3|Which Danish king ruled England, Denmark and Norway in the 11th century?|Cnut the Great
Medieval History|3|Which English king was known as "the Unready"?|Æthelred II
Medieval History|3|Who wrote The Canterbury Tales?|Geoffrey Chaucer
Medieval History|4|Which Spanish monarchs completed the Reconquista by taking Granada in 1492?|Ferdinand and Isabella
Medieval History|4|Which English king, aged just 14, faced the Peasants' Revolt in 1381?|Richard II
Medieval History|4|Which Welsh prince led a revolt against English rule beginning in 1400?|Owain Glyndŵr
Medieval History|4|Which battle in 1265 saw Simon de Montfort killed?|Battle of Evesham
Medieval History|4|What was the name of the Viking settlement at York?|Jorvik
Medieval History|4|Which Ottoman sultan captured Constantinople in 1453?|Mehmed II
Medieval History|4|Which Italian city was ruled by the Medici family?|Florence
Medieval History|4|What was the name of the Mongol-ruled state that controlled Russia for over two centuries?|Golden Horde
Early Modern History|1|How many wives did Henry VIII have?|Six
Early Modern History|2|Who was Henry VIII's first wife?|Catherine of Aragon
Early Modern History|2|Which of Henry VIII's wives was the mother of Elizabeth I?|Anne Boleyn
Early Modern History|2|Which of Henry VIII's wives gave birth to Edward VI?|Jane Seymour
Early Modern History|2|Which of Henry VIII's wives outlived him?|Catherine Parr
Early Modern History|3|Which of Henry VIII's wives did he call the "Flanders Mare"?|Anne of Cleves
Early Modern History|3|Which of Henry VIII's wives was executed in 1542 and was a cousin of Anne Boleyn?|Catherine Howard
Early Modern History|2|Who was known as the "Nine Days' Queen"?|Lady Jane Grey
Early Modern History|2|Which queen was known as "Bloody Mary"?|Mary I
Early Modern History|2|Which queen was known as the "Virgin Queen"?|Elizabeth I
Early Modern History|2|Who led the Gunpowder Plot?|Robert Catesby
Early Modern History|2|Which conspirator was caught guarding the gunpowder in 1605?|Guy Fawkes
Early Modern History|2|Who led the Parliamentarian forces and became Lord Protector?|Oliver Cromwell
Early Modern History|2|Which English sea captain was the first Englishman to circumnavigate the globe?|Francis Drake
Early Modern History|2|Which navigator's expedition completed the first circumnavigation of the globe?|Ferdinand Magellan
Early Modern History|2|Which Portuguese explorer was the first European to sail to India by sea?|Vasco da Gama
Early Modern History|3|Which Portuguese explorer first sailed around the Cape of Good Hope in 1488?|Bartolomeu Dias
Early Modern History|3|Who led the first circumnavigation of the globe to completion after Magellan's death?|Juan Sebastián Elcano
Early Modern History|3|Which Italian explorer gave his name to the Americas?|Amerigo Vespucci
Early Modern History|3|Which English explorer founded the "lost colony" of Roanoke under Elizabeth I's patent?|Walter Raleigh
Early Modern History|3|What were the names of Columbus's three ships on his first voyage?|Niña, Pinta and Santa María
Early Modern History|3|Which ship carried the Pilgrims to America in 1620?|Mayflower
Early Modern History|3|Which ship was Henry VIII's flagship that sank in 1545 and was raised in 1982?|Mary Rose
Early Modern History|3|Which ship did Francis Drake sail around the world?|Golden Hind
Early Modern History|3|Which German monk started the Protestant Reformation?|Martin Luther
Early Modern History|3|Which French Protestant reformer was based in Geneva?|John Calvin
Early Modern History|3|Which English chancellor was executed for refusing to accept Henry VIII as head of the Church?|Thomas More
Early Modern History|3|Which chief minister to Henry VIII oversaw the Dissolution of the Monasteries?|Thomas Cromwell
Early Modern History|3|Which cardinal was Henry VIII's chief minister before Thomas Cromwell?|Thomas Wolsey
Early Modern History|3|Which battle in 1645 was a decisive Parliamentarian victory in the English Civil War?|Battle of Naseby
Early Modern History|3|What were the Royalist supporters called in the English Civil War?|Cavaliers
Early Modern History|3|What were the Parliamentarian supporters called in the English Civil War?|Roundheads
Early Modern History|3|What was the name of Oliver Cromwell's army?|New Model Army
Early Modern History|3|Who succeeded Oliver Cromwell as Lord Protector?|Richard Cromwell
Early Modern History|3|Which diarist recorded the Great Fire of London?|Samuel Pepys
Early Modern History|3|Which architect rebuilt St Paul's Cathedral after the Great Fire?|Christopher Wren
Early Modern History|3|On which London street did the Great Fire start?|Pudding Lane
Early Modern History|3|Which Dutch prince became King William III of England?|William of Orange
Early Modern History|3|Who was known as "Bonnie Prince Charlie"?|Charles Edward Stuart
Early Modern History|3|Which French king was known as the "Sun King"?|Louis XIV
Early Modern History|3|Which palace near Paris was built by Louis XIV?|Palace of Versailles
Early Modern History|3|Which Russian tsar founded St Petersburg?|Peter the Great
Early Modern History|3|Which Russian empress was known as "the Great" and ruled from 1762 to 1796?|Catherine the Great
Early Modern History|3|Which Mughal emperor built the Taj Mahal?|Shah Jahan
Early Modern History|3|For whom was the Taj Mahal built as a mausoleum?|Mumtaz Mahal
Early Modern History|4|Which Prussian king was known as "the Great" and ruled from 1740 to 1786?|Frederick II
Early Modern History|4|Which treaty ended the Thirty Years' War?|Peace of Westphalia
Early Modern History|4|Which English admiral led the fleet against the Spanish Armada?|Lord Howard of Effingham
Early Modern History|4|Who was the Spanish king who sent the Armada in 1588?|Philip II
Early Modern History|4|Which Ottoman sultan was known as "the Magnificent"?|Suleiman I
Early Modern History|4|Which Japanese shogunate ruled from 1603 to 1868?|Tokugawa shogunate
Early Modern History|4|Which battle in 1690 saw William III defeat James II in Ireland?|Battle of the Boyne
Early Modern History|4|Which battle in 1746 was the last pitched battle on British soil?|Battle of Culloden
Early Modern History|4|Which massacre of 1692 saw members of Clan MacDonald killed by government troops?|Massacre of Glencoe
Modern History|2|Who wrote the Declaration of Independence's main draft?|Thomas Jefferson
Modern History|2|Who was the first President of the United States?|George Washington
Modern History|2|Which French general crowned himself emperor in 1804?|Napoleon Bonaparte
Modern History|2|To which island was Napoleon finally exiled?|Saint Helena
Modern History|2|Which British admiral was killed at the Battle of Trafalgar?|Horatio Nelson
Modern History|2|Which British general defeated Napoleon at Waterloo?|Duke of Wellington
Modern History|2|In which modern country is Waterloo?|Belgium
Modern History|2|Which French queen is famous (perhaps wrongly) for saying "Let them eat cake"?|Marie Antoinette
Modern History|2|Which device was used for executions during the French Revolution?|Guillotine
Modern History|2|Which nurse was known as "the Lady with the Lamp"?|Florence Nightingale
Modern History|2|In which war did Florence Nightingale become famous?|Crimean War
Modern History|2|Which Jamaican-British nurse ran the British Hotel during the Crimean War?|Mary Seacole
Modern History|2|Who led the suffragette movement in Britain and founded the WSPU?|Emmeline Pankhurst
Modern History|2|Whose assassination in Sarajevo in 1914 triggered World War I?|Archduke Franz Ferdinand
Modern History|2|Who assassinated Archduke Franz Ferdinand?|Gavrilo Princip
Modern History|2|Who was British Prime Minister for most of World War II?|Winston Churchill
Modern History|2|Who led the Soviet Union during World War II?|Joseph Stalin
Modern History|2|Who was US President when the atomic bombs were dropped on Japan?|Harry S. Truman
Modern History|2|Which two Japanese cities were hit by atomic bombs in 1945?|Hiroshima and Nagasaki
Modern History|2|What was the code name for the D-Day invasion?|Operation Overlord
Modern History|2|What was the code name for the German invasion of the Soviet Union?|Operation Barbarossa
Modern History|2|What was the German air force called in World War II?|Luftwaffe
Modern History|2|Which aerial battle over Britain took place in 1940?|Battle of Britain
Modern History|2|Which Jewish teenager's diary describes hiding in Amsterdam during World War II?|Anne Frank
Modern History|2|Which civil rights leader gave the "I Have a Dream" speech?|Martin Luther King Jr.
Modern History|2|Who was South Africa's first black president?|Nelson Mandela
Modern History|2|On which island was Nelson Mandela imprisoned for 18 years?|Robben Island
Modern History|2|Which leader of Indian independence promoted non-violent resistance?|Mahatma Gandhi
Modern History|2|Who was the first Prime Minister of independent India?|Jawaharlal Nehru
Modern History|2|Who was the first female Prime Minister of the United Kingdom?|Margaret Thatcher
Modern History|2|Who was the Soviet leader who introduced glasnost and perestroika?|Mikhail Gorbachev
Modern History|2|Which wall divided a German city from 1961 to 1989?|Berlin Wall
Modern History|2|What was the name of the military alliance of communist states formed in 1955?|Warsaw Pact
Modern History|2|Which military alliance was founded in 1949 by the USA, Canada and Western European states?|NATO
Modern History|2|Which organisation replaced the League of Nations in 1945?|United Nations
Modern History|2|Who was the leader of Communist China from 1949 until 1976?|Mao Zedong
Modern History|2|Who led the Cuban Revolution and ruled Cuba for decades?|Fidel Castro
Modern History|2|What was the code name for the US project to build the atomic bomb?|Manhattan Project
Modern History|3|Which battle in 1916 was the largest naval battle of World War I?|Battle of Jutland
Modern History|3|What was the name of the 1918 flu pandemic?|Spanish flu
Modern History|3|Which treaty formally ended World War I with Germany?|Treaty of Versailles
Modern History|3|Which British PM promised "peace for our time" in 1938?|Neville Chamberlain
Modern History|3|Which German battleship was sunk in May 1941 after sinking HMS Hood?|Bismarck
Modern History|3|Which 1942 battle in Egypt was a turning point in North Africa?|Second Battle of El Alamein
Modern History|3|Which 1942 naval battle was a turning point in the Pacific War?|Battle of Midway
Modern History|3|Which German field marshal was nicknamed "the Desert Fox"?|Erwin Rommel
Modern History|3|Which British general commanded the Eighth Army at El Alamein?|Bernard Montgomery
Modern History|3|Which US general was Supreme Allied Commander for D-Day?|Dwight D. Eisenhower
Modern History|3|Which American general famously said "I shall return" about the Philippines?|Douglas MacArthur
Modern History|3|On which Normandy beach did US forces suffer the heaviest D-Day casualties?|Omaha Beach
Modern History|3|What were the five D-Day landing beaches?|Utah, Omaha, Gold, Juno and Sword
Modern History|3|Which battle in the winter of 1944-45 was Germany's last major offensive in the west?|Battle of the Bulge
Modern History|3|Which conference in February 1945 brought together Churchill, Roosevelt and Stalin in Crimea?|Yalta Conference
Modern History|3|Where was the British code-breaking centre during World War II?|Bletchley Park
Modern History|3|What name was given to the 1948-49 operation to supply West Berlin by air?|Berlin Airlift
Modern History|3|Which US plan provided aid to rebuild Western Europe after World War II?|Marshall Plan
Modern History|3|Which Soviet leader denounced Stalin in a "secret speech" in 1956?|Nikita Khrushchev
Modern History|3|Which uprising in 1956 was crushed by Soviet troops?|Hungarian Revolution
Modern History|3|Which 1968 reform movement in Czechoslovakia was ended by Warsaw Pact invasion?|Prague Spring
Modern History|3|Which Polish trade union, led by Lech Wałęsa, challenged communist rule?|Solidarity
Modern History|3|Which 1989 revolution in Czechoslovakia was named for its peaceful nature?|Velvet Revolution
Modern History|3|Who was the Romanian communist dictator executed in December 1989?|Nicolae Ceaușescu
Modern History|3|Which US President resigned over the Watergate scandal?|Richard Nixon
Modern History|3|Which US President was assassinated in Dallas?|John F. Kennedy
Modern History|3|Who was accused of assassinating John F. Kennedy?|Lee Harvey Oswald
Modern History|3|Which Black American woman refused to give up her bus seat in Montgomery in 1955?|Rosa Parks
Modern History|3|Which US Supreme Court case of 1954 ruled school segregation unconstitutional?|Brown v. Board of Education
Modern History|3|Who was the first woman to be elected prime minister of any country, in Sri Lanka in 1960?|Sirimavo Bandaranaike
Modern History|3|Who was Israel's first female Prime Minister?|Golda Meir
Modern History|3|Who was India's first female Prime Minister?|Indira Gandhi
Modern History|3|Who was Pakistan's first female Prime Minister?|Benazir Bhutto
Modern History|3|Who was the first president of the Republic of Turkey?|Mustafa Kemal Atatürk
Modern History|3|Who was the first President of Kenya?|Jomo Kenyatta
Modern History|3|Who was the first President of Ghana?|Kwame Nkrumah
Modern History|3|Who was the first President of Tanzania?|Julius Nyerere
Modern History|3|Who was the first Prime Minister of Israel?|David Ben-Gurion
Modern History|3|Who was the founder of Pakistan?|Muhammad Ali Jinnah
Modern History|3|Who led North Vietnam during the Vietnam War until his death in 1969?|Ho Chi Minh
Modern History|3|Which Khmer Rouge leader ruled Cambodia from 1975 to 1979?|Pol Pot
Modern History|3|Which Argentine-born revolutionary fought alongside Fidel Castro?|Che Guevara
Modern History|3|Which Chilean president died during the 1973 coup led by Augusto Pinochet?|Salvador Allende
Modern History|3|What was the name of the 1917 document in which Britain supported a Jewish homeland in Palestine?|Balfour Declaration
Modern History|3|Which ship's sinking by a German U-boat in 1915 influenced US opinion against Germany?|RMS Lusitania
Modern History|3|What was the name of the German telegram proposing an alliance with Mexico in 1917?|Zimmermann Telegram
Modern History|3|Which last Russian tsar was executed with his family in 1918?|Nicholas II
Modern History|3|Who led the Bolsheviks in the October Revolution of 1917?|Vladimir Lenin
Modern History|3|Who founded the Red Army and was later exiled by Stalin?|Leon Trotsky
Modern History|3|What was the name of the Nazi secret police?|Gestapo
Modern History|3|What was the name of the 1938 Nazi pogrom against Jews across Germany?|Kristallnacht
Modern History|3|What was the name of the German parliament building set on fire in 1933?|Reichstag
Modern History|3|Which Italian fascist dictator was known as "Il Duce"?|Benito Mussolini
Modern History|3|Which Spanish general ruled Spain as dictator from 1939 to 1975?|Francisco Franco
Modern History|3|Which Basque town was bombed in 1937, inspiring a Picasso painting?|Guernica
Modern History|3|Which Portuguese dictator ruled from 1932 to 1968?|António de Oliveira Salazar
Modern History|3|Which 1974 Portuguese revolution was named after a flower?|Carnation Revolution
Modern History|4|Which German admiral became head of state after Hitler's death?|Karl Dönitz
Modern History|4|What was the name of the plot to assassinate Hitler in July 1944?|Operation Valkyrie
Modern History|4|Which German officer planted the bomb in the July 1944 plot against Hitler?|Claus von Stauffenberg
Modern History|4|What was the code name for the 1944 airborne operation that included the Battle of Arnhem?|Operation Market Garden
Modern History|4|What was the code name for the Allied invasion of Sicily in 1943?|Operation Husky
Modern History|4|What was the code name for the Allied invasion of French North Africa in 1942?|Operation Torch
Modern History|4|What was the code name for the evacuation from Dunkirk?|Operation Dynamo
Modern History|4|What was the code name for the planned German invasion of Britain?|Operation Sea Lion
Modern History|4|Which Japanese admiral planned the attack on Pearl Harbor?|Isoroku Yamamoto
Modern History|4|Which Pacific island battle in 1945 produced a famous flag-raising photograph?|Iwo Jima
Modern History|4|Which British PM led the government during the Suez Crisis?|Anthony Eden
Modern History|4|Which 1960s US programme sought to put a man on the Moon?|Apollo programme
Modern History|4|Which 1968 offensive in Vietnam turned US opinion against the war?|Tet Offensive
Modern History|4|Which US national security adviser shared the 1973 Nobel Peace Prize for Vietnam ceasefire talks?|Henry Kissinger
Modern History|4|Which Egyptian president signed the Camp David Accords with Israel in 1978?|Anwar Sadat
Modern History|4|Which Israeli prime minister signed the Camp David Accords?|Menachem Begin
Modern History|4|Which Israeli prime minister was assassinated in 1995?|Yitzhak Rabin
Modern History|4|Which South African president released Nelson Mandela and shared the Nobel Peace Prize with him?|F. W. de Klerk
Modern History|4|Which archbishop chaired South Africa's Truth and Reconciliation Commission?|Desmond Tutu
Modern History|4|Which Burmese pro-democracy leader won the 1991 Nobel Peace Prize?|Aung San Suu Kyi
Modern History|4|What was the name of the 1989 protests in Beijing crushed by the army?|Tiananmen Square protests
Modern History|4|Which Chinese leader launched economic reforms from 1978?|Deng Xiaoping
Modern History|4|Which Chinese campaign of 1958-62 aimed at rapid industrialisation and caused a famine?|Great Leap Forward
Modern History|4|Which 1966-76 movement in China was launched by Mao Zedong?|Cultural Revolution
Modern History|4|What was the Soviet policy of "openness" introduced by Gorbachev called?|Glasnost
Modern History|4|What was the name of the 1991 Soviet coup attempt's opponent who stood on a tank in Moscow?|Boris Yeltsin
Modern History|4|Which 1979 Soviet military intervention lasted nearly ten years?|Soviet-Afghan War
Modern History|4|Which 1980s US scandal involved secret arms sales to Iran?|Iran-Contra affair
""", 4)
for sub, d, q, a in misc:
    b.add(sub, int(d), q, a)

b.write()
