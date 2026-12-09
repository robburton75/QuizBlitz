import json
from qlib import Bank, table

m = Bank("mythology_expansion.csv", "Mythology")

gods = table("""
Zeus|Jupiter|king of the gods and god of the sky and thunder|1
Hera|Juno|queen of the gods and goddess of marriage|1
Poseidon|Neptune|god of the sea|1
Hades|Pluto|god of the underworld|1
Ares|Mars|god of war|1
Aphrodite|Venus|goddess of love and beauty|1
Athena|Minerva|goddess of wisdom and strategic warfare|1
Apollo|Apollo|god of the sun, music and prophecy|2
Artemis|Diana|goddess of the hunt and the moon|1
Hermes|Mercury|messenger of the gods|1
Hephaestus|Vulcan|god of fire and metalworking|2
Dionysus|Bacchus|god of wine and revelry|1
Demeter|Ceres|goddess of agriculture and the harvest|2
Hestia|Vesta|goddess of the hearth|2
Eros|Cupid|god of desire and love|1
Persephone|Proserpina|queen of the underworld|2
Cronus|Saturn|leader of the Titans and father of Zeus|2
Gaia|Terra|personification of the Earth|3
Nike|Victoria|goddess of victory|2
Eos|Aurora|goddess of the dawn|3
Helios|Sol|personification of the sun|3
Selene|Luna|personification of the moon|3
Tyche|Fortuna|goddess of fortune|3
Hypnos|Somnus|god of sleep|3
Thanatos|Mors|personification of death|4
Pan|Faunus|god of the wild and shepherds|2
Uranus|Caelus|primordial god of the sky|3
Rhea|Ops|Titaness mother of the Olympians|4
Asclepius|Aesculapius|god of medicine|3
Nemesis|Invidia|goddess of retribution|9
""", 4)
for g, r, role, d in gods:
    if d == "9":
        continue
    m.add("Greek & Roman", int(d), f"Who was the Greek {role}?", g)
    if g != r:
        m.add("Greek & Roman", min(4, int(d) + 1), f"What is the Roman name for the Greek god {g}?" if g not in ("Hera", "Aphrodite", "Athena", "Artemis", "Demeter", "Hestia", "Persephone", "Gaia", "Nike", "Eos", "Selene", "Tyche", "Rhea") else f"What is the Roman name for the Greek goddess {g}?", r)
        m.add("Greek & Roman", min(4, int(d) + 1), f"Which Greek deity is the Roman {r} equivalent to?", g)

rows = table("""
Norse|1|Who is the Norse god of thunder?|Thor
Norse|1|What is the name of Thor's hammer?|Mjölnir
Norse|1|Who is the chief of the Norse gods?|Odin
Norse|2|Which Norse trickster god is a shape-shifter?|Loki
Norse|2|Who is the Norse goddess of love and fertility, who rides a chariot pulled by cats?|Freyja
Norse|2|Who is Odin's wife in Norse mythology?|Frigg
Norse|2|Which Norse god was killed by mistletoe?|Baldr
Norse|2|What is the name of the great hall where slain warriors go in Norse myth?|Valhalla
Norse|2|What is the name of the female figures who choose the slain in battle?|Valkyries
Norse|2|What is the name of the Norse world tree?|Yggdrasil
Norse|2|What is the name of the rainbow bridge in Norse mythology?|Bifröst
Norse|2|What is the name of the home of the Norse gods?|Asgard
Norse|2|What is the name of the world of humans in Norse mythology?|Midgard
Norse|2|What is the name for the Norse end-of-the-world battle?|Ragnarök
Norse|2|What is the name of Odin's eight-legged horse?|Sleipnir
Norse|2|What are the names of Odin's two ravens?|Huginn and Muninn
Norse|2|Which giant wolf, son of Loki, will kill Odin at Ragnarök?|Fenrir
Norse|2|Which sea serpent encircles Midgard?|Jörmungandr
Norse|2|Which Norse goddess rules the realm of the dead?|Hel
Norse|2|Which Norse god guards the Bifröst bridge?|Heimdallr
Norse|2|Which Norse god lost a hand to Fenrir?|Týr
Norse|2|Which day of the week is named after Odin (Woden)?|Wednesday
Norse|2|Which day of the week is named after Thor?|Thursday
Norse|2|Which day of the week is named after Frigg?|Friday
Norse|2|Which day of the week is named after Týr?|Tuesday
Norse|2|Which Roman god is Saturday named after?|Saturn
Norse|3|Which Icelandic author compiled the Prose Edda?|Snorri Sturluson
Egyptian|1|Who is the Egyptian sun god?|Ra
Egyptian|2|Which Egyptian god of the dead has the head of a jackal?|Anubis
Egyptian|2|Which Egyptian god is the ruler of the underworld, killed by his brother Set?|Osiris
Egyptian|2|Which Egyptian goddess was the wife of Osiris and mother of Horus?|Isis
Egyptian|2|Which falcon-headed Egyptian god is the son of Osiris?|Horus
Egyptian|2|Which Egyptian god of chaos killed Osiris?|Set
Egyptian|2|Which ibis-headed Egyptian god is associated with writing and wisdom?|Thoth
Egyptian|2|Which cat-headed Egyptian goddess protected the home?|Bastet
Egyptian|2|Which lioness-headed Egyptian goddess was a fierce warrior?|Sekhmet
Egyptian|2|Which cow-associated Egyptian goddess represented joy and music?|Hathor
Egyptian|2|Which Egyptian god is depicted as a scarab beetle?|Khepri
Egyptian|2|Which crocodile-headed Egyptian god was associated with the Nile?|Sobek
Egyptian|2|Which Egyptian pharaoh tried to make the sun disc Aten the sole god?|Akhenaten
Egyptian|2|What was weighed against a feather in the Egyptian afterlife judgement?|The heart
Egyptian|2|Whose feather was the heart weighed against in Egyptian myth?|Ma'at
Egyptian|2|Which mythical creature has a lion's body and human head, guarding Giza?|Sphinx
Egyptian|2|What is the name of the Egyptian "Eye" symbol of protection?|Eye of Horus
Egyptian|2|What is the name of the Egyptian symbol of life shaped like a looped cross?|Ankh
Creatures|1|Which mythical creature has the upper body of a man and the body of a horse?|Centaur
Creatures|1|Which winged horse sprang from Medusa's blood?|Pegasus
Creatures|1|Which mythical bird is reborn from its own ashes?|Phoenix
Creatures|1|Which mythical creature is half woman and half fish?|Mermaid
Creatures|1|Which mythical creature has a single horn on its forehead?|Unicorn
Creatures|1|What is Scotland's national animal?|Unicorn
Creatures|2|Which mythical creature has the head and wings of an eagle and the body of a lion?|Griffin
Creatures|2|Which mythical creature is half bull, half man?|Minotaur
Creatures|2|Which Greek monster had snakes for hair and turned people to stone?|Medusa
Creatures|2|Which many-headed serpent grew two heads for each one cut off?|Hydra
Creatures|2|Which three-headed dog guards the gates of the underworld?|Cerberus
Creatures|2|Which one-eyed giants forged Zeus's thunderbolts?|Cyclopes
Creatures|2|Which fire-breathing monster had a lion's head, goat's body and serpent's tail?|Chimera
Creatures|2|Which creatures lured sailors with enchanting songs?|Sirens
Creatures|2|Which six-headed sea monster faced Odysseus opposite Charybdis?|Scylla
Creatures|2|Which whirlpool monster sat opposite Scylla?|Charybdis
Creatures|2|Which half-man, half-goat creatures followed Dionysus?|Satyrs
Creatures|2|Which bird-women monsters snatched food in Greek myth?|Harpies
Creatures|2|Which serpent-like creature can kill with its gaze, "king of serpents"?|Basilisk
Creatures|2|Which Scandinavian sea monster is a giant squid-like creature?|Kraken
Creatures|2|Which Scottish lake monster is nicknamed "Nessie"?|Loch Ness Monster
Creatures|2|Which Scottish water spirit is a shape-shifting horse?|Kelpie
Creatures|2|Which Irish female spirit wails to foretell a death?|Banshee
Creatures|2|Which Irish fairy cobbler hides a pot of gold?|Leprechaun
Creatures|2|Which Jewish folklore creature is made of clay and brought to life?|Golem
Creatures|2|Which Arabian spirit grants wishes, popularised in Aladdin?|Genie (jinn)
Creatures|2|Which Himalayan ape-like creature is also called the Abominable Snowman?|Yeti
Creatures|2|Which ape-like creature is said to roam the forests of North America?|Bigfoot (Sasquatch)
Creatures|2|Which Latin American creature is said to drink the blood of goats?|Chupacabra
Creatures|2|Which Japanese folklore creature is a shape-shifting fox?|Kitsune
Creatures|2|Which Slavic witch lives in a hut on chicken legs?|Baba Yaga
Creatures|2|What is the name of the Welsh red dragon in legend?|Y Ddraig Goch
Creatures|2|Which creatures in folklore turn to stone in sunlight?|Trolls
Heroes|1|Which Greek hero performed twelve labours?|Heracles (Hercules)
Heroes|2|Which hero killed the Minotaur?|Theseus
Heroes|2|Who gave Theseus a ball of thread to escape the labyrinth?|Ariadne
Heroes|2|Who designed the labyrinth for King Minos?|Daedalus
Heroes|2|Who flew too close to the sun on wax wings?|Icarus
Heroes|2|Which hero beheaded Medusa?|Perseus
Heroes|2|Which hero led the Argonauts to find the Golden Fleece?|Jason
Heroes|2|What was the name of Jason's ship?|Argo
Heroes|2|Which sorceress helped Jason and later killed her children?|Medea
Heroes|2|Which Greek hero was vulnerable only in his heel?|Achilles
Heroes|2|Who dipped Achilles in the River Styx?|Thetis
Heroes|2|Who killed Achilles with an arrow?|Paris
Heroes|2|Which Trojan prince's abduction of Helen started the Trojan War?|Paris
Heroes|2|Which Spartan queen was "the face that launched a thousand ships"?|Helen of Troy
Heroes|2|Which Trojan hero was killed by Achilles and dragged behind his chariot?|Hector
Heroes|2|Which Greek king led the Greek forces at Troy?|Agamemnon
Heroes|2|Who devised the Trojan Horse?|Odysseus
Heroes|2|How many years did Odysseus take to return home after the Trojan War?|10
Heroes|2|What was the name of Odysseus's faithful wife?|Penelope
Heroes|2|What was the name of Odysseus's son?|Telemachus
Heroes|2|What was the name of Odysseus's dog, who recognised him on his return?|Argos
Heroes|2|Which island was Odysseus's home?|Ithaca
Heroes|2|Which sorceress turned Odysseus's men into pigs?|Circe
Heroes|2|Which Cyclops did Odysseus blind?|Polyphemus
Heroes|2|Which Trojan prophetess was cursed never to be believed?|Cassandra
Heroes|2|Which Trojan hero escaped to found the Roman people?|Aeneas
Heroes|2|Which twins were suckled by a she-wolf and founded Rome?|Romulus and Remus
Heroes|2|Which Titan stole fire from the gods for humanity?|Prometheus
Heroes|2|Which Titan was condemned to hold up the sky?|Atlas
Heroes|2|Who opened a jar releasing evils into the world?|Pandora
Heroes|2|What remained in Pandora's jar after the evils escaped?|Hope
Heroes|2|Which youth fell in love with his own reflection?|Narcissus
Heroes|2|Which nymph could only repeat the words of others?|Echo
Heroes|2|Which king was cursed so that everything he touched turned to gold?|Midas
Heroes|2|Which king was condemned to roll a boulder uphill forever?|Sisyphus
Heroes|2|Which king was punished with food and water forever out of reach?|Tantalus
Heroes|2|Which musician travelled to the underworld to rescue Eurydice?|Orpheus
Heroes|2|Which ferryman carries souls across the River Styx?|Charon
Heroes|2|Which river in the underworld causes forgetfulness?|Lethe
Heroes|2|Which mortal woman was loved by Eros and became a goddess?|Psyche
Heroes|2|Which Theban king unknowingly killed his father and married his mother?|Oedipus
Heroes|2|What riddle-posing monster did Oedipus defeat?|The Sphinx
Heroes|2|Which hunter was turned into a stag by Artemis after seeing her bathe?|Actaeon
Heroes|2|Which sculptor fell in love with his own statue, Galatea?|Pygmalion
Heroes|2|Which Amazon queen's girdle did Heracles fetch?|Hippolyta
Heroes|2|Which mountain was the home of the Greek gods?|Mount Olympus
Heroes|2|What was the food of the Greek gods?|Ambrosia
Heroes|2|What was the drink of the Greek gods?|Nectar
Heroes|2|What fluid ran in the veins of the Greek gods?|Ichor
Heroes|2|How many Muses were there in Greek mythology?|Nine
Heroes|2|Which Muse presided over epic poetry?|Calliope
Heroes|2|Which Muse presided over history?|Clio
Heroes|2|Which Muse presided over astronomy?|Urania
Heroes|2|Which Muse presided over dance?|Terpsichore
Heroes|2|How many Fates were there in Greek mythology?|Three
Heroes|2|Which Fate cut the thread of life?|Atropos
Heroes|2|What was Heracles's first labour?|Slaying the Nemean lion
Heroes|2|Which labour required Heracles to clean stables in a day?|The Augean stables
Heroes|2|Which golden fruit did Heracles fetch from a garden?|Apples of the Hesperides
Heroes|2|Which three-headed dog did Heracles bring up from the underworld?|Cerberus
Heroes|2|Which hero of Irish myth is the "Hound of Ulster"?|Cú Chulainn
Heroes|2|Which Irish giant supposedly built the Giant's Causeway?|Finn McCool (Fionn mac Cumhaill)
Heroes|2|Which Babylonian epic is one of the oldest surviving works of literature?|Epic of Gilgamesh
Heroes|2|Which Hindu epic tells of Prince Rama rescuing Sita?|Ramayana
Heroes|2|Which Hindu monkey god helped Rama?|Hanuman
Heroes|2|Which Hindu god has the head of an elephant?|Ganesha
Heroes|2|Which Hindu god is "the Destroyer" in the Trimurti?|Shiva
Heroes|2|Which Hindu god is "the Preserver" in the Trimurti?|Vishnu
Heroes|2|Which Hindu god is "the Creator" in the Trimurti?|Brahma
Heroes|2|Which Hindu goddess of wealth is honoured at Diwali?|Lakshmi
Heroes|2|Which Aztec feathered serpent god was associated with wind and learning?|Quetzalcoatl
Heroes|2|Which Aztec sun and war god demanded human sacrifice?|Huitzilopochtli
Heroes|2|Which Polynesian demigod pulled up islands with his fish-hook?|Māui
Heroes|2|Which Japanese sun goddess is ancestor of the imperial family?|Amaterasu
Heroes|2|Which Mesopotamian goddess of love and war was also called Inanna?|Ishtar
Arthurian|1|What is the name of King Arthur's sword, given by the Lady of the Lake?|Excalibur
Arthurian|2|What is the name of King Arthur's court?|Camelot
Arthurian|2|Who was King Arthur's wizard advisor?|Merlin
Arthurian|2|Who was King Arthur's queen?|Guinevere
Arthurian|2|Which knight had an affair with Guinevere?|Sir Lancelot
Arthurian|2|Which knight achieved the Holy Grail?|Sir Galahad
Arthurian|2|Which knight beheaded the Green Knight?|Sir Gawain
Arthurian|2|Who mortally wounded King Arthur at the Battle of Camlann?|Mordred
Arthurian|2|Which enchantress was Arthur's half-sister?|Morgan le Fay
Arthurian|2|To which island was Arthur taken after his final battle?|Avalon
Arthurian|2|Which knight threw Excalibur back into the lake?|Sir Bedivere
Arthurian|2|What is the name of the vessel sought by Arthur's knights?|The Holy Grail
Arthurian|2|Which Somerset hill is linked to legends of Avalon?|Glastonbury Tor
Arthurian|2|Which Cornish castle is linked to Arthur's conception?|Tintagel
Arthurian|2|Which 15th-century author wrote Le Morte d'Arthur?|Sir Thomas Malory
Folklore|2|Which outlaw lived in Sherwood Forest?|Robin Hood
Folklore|2|Who was Robin Hood's sweetheart?|Maid Marian
Folklore|2|Which giant member of Robin Hood's band had an ironic name?|Little John
Folklore|2|Robin Hood's enemy was the Sheriff of which town?|Nottingham
Folklore|2|Which Swiss folk hero shot an apple from his son's head?|William Tell
Folklore|2|From which German town did the Pied Piper lead away the children?|Hamelin
Folklore|2|Which lady rode naked through Coventry in legend?|Lady Godiva
Folklore|2|What name is given to the tailor said to have spied on Lady Godiva?|Peeping Tom
Folklore|2|Which lord mayor of London had a famous cat in legend?|Dick Whittington
Folklore|2|Which Welsh prince is said to have discovered America in 1170?|Madoc
Folklore|2|Which English saint slew a dragon?|St George
Folklore|2|Which Irish saint is said to have driven the snakes from Ireland?|St Patrick
Folklore|2|Which Scottish king, in legend, was inspired by a spider to keep trying?|Robert the Bruce
Folklore|2|Which German legend involves a scholar selling his soul to the devil?|Faust
Folklore|2|Which ghost ship is doomed to sail forever?|The Flying Dutchman
Folklore|2|Which Transylvanian prince inspired the name of Dracula?|Vlad the Impaler (Vlad III)
""", 4)
for sub, d, q, a in rows:
    if a == "-":
        continue
    m.add(sub, int(d), q, a)
m.write()

g = Bank("general_knowledge_expansion.csv", "General Knowledge")

zodiac = table("""
Aries|Ram|21 March – 19 April|Fire
Taurus|Bull|20 April – 20 May|Earth
Gemini|Twins|21 May – 20 June|Air
Cancer|Crab|21 June – 22 July|Water
Leo|Lion|23 July – 22 August|Fire
Virgo|Maiden|23 August – 22 September|Earth
Libra|Scales|23 September – 22 October|Air
Scorpio|Scorpion|23 October – 21 November|Water
Sagittarius|Archer|22 November – 21 December|Fire
Capricorn|Goat (sea-goat)|22 December – 19 January|Earth
Aquarius|Water-bearer|20 January – 18 February|Air
Pisces|Fish|19 February – 20 March|Water
""", 4)
for s, sym, dates, el in zodiac:
    g.add("Zodiac", 1, f"Which star sign is represented by the {sym.split(' (')[0].lower()}?", s)
    g.add("Zodiac", 2, f"What is the symbol of the star sign {s}?", sym)
    g.add("Zodiac", 3, f"Which element is associated with the star sign {s}?", el)
chinese = ["Rat", "Ox", "Tiger", "Rabbit", "Dragon", "Snake", "Horse", "Goat", "Monkey", "Rooster", "Dog", "Pig"]
for i, a in enumerate(chinese):
    g.add("Zodiac", 3, f"Which animal is number {i + 1} of the 12 in the Chinese zodiac cycle?", a)
g.add("Zodiac", 2, "How many animals are in the Chinese zodiac?", "12")

stones = ["Garnet", "Amethyst", "Aquamarine", "Diamond", "Emerald", "Pearl", "Ruby", "Peridot", "Sapphire", "Opal", "Topaz", "Turquoise"]
months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
for mo, st in zip(months, stones):
    g.add("Birthstones", 2, f"What is the traditional birthstone for {mo}?", st)
    g.add("Birthstones", 3, f"Which month's traditional birthstone is {st.lower()}?", mo)

anniv = table("""
1|Paper
2|Cotton
3|Leather
4|Linen (or fruit and flowers)
5|Wood
6|Iron (or sugar)
7|Wool (or copper)
8|Bronze
9|Pottery (or willow)
10|Tin (or aluminium)
12|Silk
13|Lace
15|Crystal
20|China
25|Silver
30|Pearl
35|Coral
40|Ruby
45|Sapphire
50|Gold
55|Emerald
60|Diamond
65|Blue sapphire
70|Platinum
""", 2)
for yr, mat in anniv:
    g.add("Anniversaries", 2 if yr in ("1", "25", "40", "50", "60") else 3, f"What is the traditional gift for a {yr}{'st' if yr == '1' else 'nd' if yr == '2' else 'rd' if yr == '3' else 'th'} wedding anniversary?", mat)
    if mat.split(" (")[0] in ("Paper", "Silver", "Ruby", "Gold", "Diamond", "Pearl", "Crystal", "China", "Tin", "Wood", "Platinum", "Coral", "Sapphire", "Emerald", "Lace", "Silk", "Leather", "Cotton"):
        g.add("Anniversaries", 2, f"Which wedding anniversary is traditionally the {mat.split(' (')[0].lower()} anniversary?", f"{yr}{'st' if yr == '1' else 'nd' if yr == '2' else 'rd' if yr == '3' else 'th'}")

numerals = [(1, "I"), (5, "V"), (10, "X"), (50, "L"), (100, "C"), (500, "D"), (1000, "M")]
for v, r in numerals:
    g.add("Roman Numerals", 1 if v <= 10 else 2, f"What number does the Roman numeral {r} represent?", str(v))
def roman(n):
    vals = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    s = ""
    for v, r in vals:
        while n >= v:
            s += r
            n -= v
    return s
for n in (4, 9, 14, 19, 24, 40, 44, 49, 90, 99, 400, 900, 1066, 1666, 1815, 1914, 1945, 1966, 1990, 1999, 2000, 2012, 2024):
    g.add("Roman Numerals", 2 if n < 100 else 3, f"What number is {roman(n)} in Roman numerals?", str(n))
    g.add("Roman Numerals", 2 if n < 100 else 3, f"How is {n} written in Roman numerals?", roman(n))

d = json.load(open("data/annexare_countries.json"))
CUR = {"GBP": "Pound sterling", "EUR": "Euro", "USD": "US dollar", "JPY": "Yen", "CNY": "Renminbi (yuan)", "INR": "Indian rupee", "RUB": "Russian rouble", "CHF": "Swiss franc", "SEK": "Swedish krona", "NOK": "Norwegian krone", "DKK": "Danish krone", "PLN": "Złoty", "CZK": "Czech koruna", "HUF": "Forint", "TRY": "Turkish lira", "BRL": "Real", "MXN": "Mexican peso", "ARS": "Argentine peso", "ZAR": "Rand", "NGN": "Naira", "KES": "Kenyan shilling", "EGP": "Egyptian pound", "ILS": "Shekel (new shekel)", "SAR": "Saudi riyal", "AED": "UAE dirham", "THB": "Baht", "VND": "Đồng", "KRW": "South Korean won", "IDR": "Indonesian rupiah", "MYR": "Ringgit", "PHP": "Philippine peso", "AUD": "Australian dollar", "NZD": "New Zealand dollar", "CAD": "Canadian dollar", "ISK": "Icelandic króna", "UAH": "Hryvnia", "RON": "Romanian leu", "BGN": "Lev", "PKR": "Pakistani rupee", "BDT": "Taka", "LKR": "Sri Lankan rupee", "NPR": "Nepalese rupee", "IRR": "Rial", "MAD": "Moroccan dirham", "GHS": "Cedi", "ETB": "Birr", "PEN": "Sol", "CLP": "Chilean peso", "COP": "Colombian peso", "VES": "Bolívar", "GEL": "Lari", "AMD": "Dram", "AZN": "Manat", "KZT": "Tenge", "MNT": "Tögrög (tugrik)", "BWP": "Pula", "ZMW": "Kwacha", "MWK": "Kwacha", "QAR": "Qatari riyal", "KWD": "Kuwaiti dinar", "JOD": "Jordanian dinar", "TND": "Tunisian dinar", "DZD": "Algerian dinar", "SGD": "Singapore dollar", "HKD": "Hong Kong dollar", "JMD": "Jamaican dollar", "CUP": "Cuban peso", "PYG": "Guaraní", "GTQ": "Quetzal", "CRC": "Colón", "PAB": "Balboa (and US dollar)", "HNL": "Lempira", "NIO": "Córdoba", "LAK": "Kip", "KHR": "Riel", "MMK": "Kyat", "AFN": "Afghani", "UZS": "Soʻm", "TZS": "Tanzanian shilling", "UGX": "Ugandan shilling", "AOA": "Kwanza", "MZN": "Metical", "RSD": "Serbian dinar", "MKD": "Denar", "ALL": "Lek", "MDL": "Moldovan leu", "BYN": "Belarusian rouble", "BAM": "Convertible mark"}
FAMOUS = {"United Kingdom", "Japan", "China", "India", "Russia", "Switzerland", "Sweden", "Poland", "Turkey", "Brazil", "Mexico", "South Africa", "Thailand", "South Korea", "Australia", "Canada", "Israel", "Hungary", "Denmark", "Norway"}
skip = {"PS", "XK", "EH"}
seen = set()
for code, c in d.items():
    if code in skip or c.get("partOf"):
        continue
    cur = c.get("currency") or []
    if len(cur) != 1 or cur[0] not in CUR or cur[0] in ("EUR", "USD"):
        continue
    name = c["name"]
    if name in seen:
        continue
    seen.add(name)
    g.add("Currencies", 1 if name in FAMOUS else 3, f"What is the currency of {name}?", CUR[cur[0]])

misc = table("""
Symbols|1|What does a red cross on a white background symbolise?|Medical aid (the Red Cross)
Symbols|2|Which symbol is used for the chemical element gold?|Au
Symbols|2|What does the "©" symbol mean?|Copyright
Symbols|2|What does the "®" symbol mean?|Registered trademark
Symbols|2|What is the "§" symbol called?|Section sign
Symbols|2|What is the "¶" symbol called?|Pilcrow (paragraph mark)
Symbols|2|What is the "@" symbol called?|At sign
Symbols|2|What is the "~" symbol called?|Tilde
Symbols|2|What is the "^" symbol called?|Caret
Symbols|2|What is the "*" symbol called?|Asterisk
Symbols|2|What is the "†" symbol called?|Dagger (obelisk)
Symbols|2|What is the name of the "⚕" symbol of medicine, a staff with one snake?|Rod of Asclepius
Symbols|2|What is the name of the symbol of a staff with two snakes and wings, often confused with medicine?|Caduceus
Symbols|2|What does a white flag symbolise?|Surrender (truce)
Symbols|2|What does a skull and crossbones flag represent?|Pirates (the Jolly Roger)
Symbols|2|What is the name for the pirate flag with a skull and crossbones?|Jolly Roger
Symbols|2|Which flower is a symbol of remembrance for fallen soldiers in the UK?|Poppy
Symbols|2|Which bird is a symbol of peace?|Dove
Symbols|2|Which plant branch is a symbol of peace?|Olive branch
Symbols|2|Which emblem of five interlocking rings represents the Olympics?|The Olympic rings
Symbols|2|How many rings are on the Olympic flag?|Five
Symbols|2|What colour is the background of the Olympic flag?|White
Symbols|2|Which animal is the symbol of the WWF?|Giant panda
Symbols|2|Which animal is the symbol of the US Democratic Party?|Donkey
Symbols|2|Which animal is the symbol of the US Republican Party?|Elephant
Symbols|2|Which flower is the national emblem of England?|Rose (Tudor rose)
Symbols|2|Which plant is the national emblem of Scotland?|Thistle
Symbols|2|Which plant is the national emblem of Wales?|Leek (and daffodil)
Symbols|2|Which plant is the national emblem of Ireland?|Shamrock
Symbols|2|Which leaf appears on Canada's flag?|Maple leaf
Symbols|2|Which national animal of Australia appears on its coat of arms with the emu?|Kangaroo
Symbols|2|Which bird is New Zealand's national symbol?|Kiwi
Symbols|2|Which bird is the national symbol of the USA?|Bald eagle
Symbols|2|Which bird is a national symbol of France?|Gallic rooster
Symbols|2|Which animal is the national symbol of Wales on its flag?|Red dragon
Symbols|2|Who is the patron saint of England?|St George
Symbols|2|Who is the patron saint of Scotland?|St Andrew
Symbols|2|Who is the patron saint of Wales?|St David
Symbols|2|Who is the patron saint of Ireland?|St Patrick
Symbols|2|On what date is St George's Day?|23 April
Symbols|2|On what date is St Andrew's Day?|30 November
Symbols|2|On what date is St David's Day?|1 March
Symbols|2|On what date is St Patrick's Day?|17 March
Symbols|2|On what date is Burns Night?|25 January
Symbols|2|On what date is Bonfire Night in the UK?|5 November
Symbols|2|On what date is Halloween?|31 October
Symbols|2|On what date is Valentine's Day?|14 February
Symbols|2|On what date is Independence Day in the USA?|4 July
Symbols|2|On what date is Bastille Day?|14 July
Symbols|2|On what date is Armistice Day?|11 November
Symbols|2|On what date is Boxing Day?|26 December
Symbols|2|On what date is Twelfth Night traditionally?|5 January
Symbols|2|On what date is Hogmanay?|31 December
Symbols|2|On what date is All Saints' Day?|1 November
Symbols|2|On what date is April Fools' Day?|1 April
Symbols|2|On what date is International Women's Day?|8 March
Symbols|2|On what date is Australia Day?|26 January
Symbols|2|On what date is Canada Day?|1 July
Symbols|2|On which day of the week is Thanksgiving celebrated in the USA?|Thursday (the fourth in November)
Symbols|2|Which Christian festival celebrates the resurrection of Jesus?|Easter
Symbols|2|Which day marks the start of Lent?|Ash Wednesday
Symbols|2|What is the day before Lent begins commonly called in the UK?|Shrove Tuesday (Pancake Day)
Symbols|2|How many days does Lent last, excluding Sundays?|40
Symbols|2|Which Jewish festival of lights lasts eight days?|Hanukkah
Symbols|2|Which Hindu festival of lights is celebrated in autumn?|Diwali
Symbols|2|Which Muslim festival marks the end of Ramadan?|Eid al-Fitr
Symbols|2|Which Hindu spring festival is known as the festival of colours?|Holi
Symbols|2|Which Mexican festival honours deceased loved ones?|Día de los Muertos (Day of the Dead)
Symbols|2|Which Jewish holiday is the Day of Atonement?|Yom Kippur
Symbols|2|Which Jewish festival commemorates the Exodus from Egypt?|Passover (Pesach)
Symbols|2|Which Sikh festival celebrates the founding of the Khalsa?|Vaisakhi
Symbols|2|Which Scottish festival of fire is held in Lerwick?|Up Helly Aa
Symbols|2|Which Spanish festival involves throwing tomatoes?|La Tomatina
Symbols|2|Which Spanish city holds the Running of the Bulls?|Pamplona
Symbols|2|Which Brazilian city hosts the world's most famous carnival?|Rio de Janeiro
Symbols|2|Which London carnival is Europe's largest street festival?|Notting Hill Carnival
Symbols|2|Which Scottish city hosts the world's largest arts festival, the Fringe?|Edinburgh
Symbols|2|Which Somerset farm hosts the Glastonbury Festival?|Worthy Farm
Symbols|2|Which German city hosts Oktoberfest?|Munich
Games|1|How many squares are on a chessboard?|64
Games|1|Which chess piece can only move diagonally?|Bishop
Games|1|Which chess piece moves in an L-shape?|Knight
Games|2|Which chess piece is the most powerful?|Queen
Games|2|How many pieces does each player start with in chess?|16
Games|2|How many pawns does each player start with in chess?|8
Games|2|What is the name for a move in chess where the king and rook move together?|Castling
Games|2|What is the name for a pawn capturing another pawn that has just moved two squares?|En passant
Games|2|What is the term for a chess position where the king is attacked and cannot escape?|Checkmate
Games|2|What is the term for a chess position where a player has no legal move but is not in check?|Stalemate
Games|2|What does a pawn become when it reaches the far side of the board, usually?|A queen (promotion)
Games|2|Who became world chess champion in 1972 by beating Boris Spassky?|Bobby Fischer
Games|2|Which Norwegian player was world chess champion from 2013 to 2023?|Magnus Carlsen
Games|2|Who was world chess champion from 1985 to 2000?|Garry Kasparov
Games|2|What is the name for the fastest form of chess, with very little time?|Bullet (or blitz) chess
Games|2|How many squares are on a draughts (checkers) board?|64
Games|2|How many pieces does each player start with in draughts?|12
Games|2|How many cards are in a standard deck, excluding jokers?|52
Games|2|How many suits are in a standard deck of cards?|Four
Games|2|Which playing card is nicknamed "the Black Lady" in Hearts?|Queen of spades
Games|2|Which king in a standard deck is the only one without a moustache?|King of hearts
Games|2|Which king is the "suicide king", appearing to stab himself?|King of hearts
Games|2|Which card game is also called "twenty-one"?|Blackjack (pontoon)
Games|2|Which poker hand is the highest possible?|Royal flush
Games|2|Which poker hand consists of three of a kind and a pair?|Full house
Games|2|Which card game uses terms like "fifteen two" and a pegboard?|Cribbage
Games|2|Which card game for four players in partnerships involves bidding tricks, popular with Agatha Christie characters?|Bridge
Games|2|Which solitaire card game came with early versions of Windows?|Klondike (Solitaire)
Games|2|Which board game features properties like Mayfair and Old Kent Road in the UK?|Monopoly
Games|2|Which is the most expensive property on the UK Monopoly board?|Mayfair
Games|2|Which is the cheapest property on the UK Monopoly board?|Old Kent Road
Games|2|How much money do you collect for passing Go in UK Monopoly (classic)?|£200
Games|2|Which board game involves solving a murder at Tudor Mansion?|Cluedo
Games|2|Who is the victim in Cluedo?|Dr Black
Games|2|Which Cluedo character is the red one?|Miss Scarlett
Games|2|Which word game uses letter tiles worth points on a 15x15 board?|Scrabble
Games|2|How many tiles does each player hold in Scrabble?|Seven
Games|2|How many points is the letter Q worth in English Scrabble?|10
Games|2|How many points is the letter Z worth in English Scrabble?|10
Games|2|Which game involves a tower of wooden blocks removed one at a time?|Jenga
Games|2|Which game has players spin to place hands and feet on coloured circles?|Twister
Games|2|Which ancient board game uses black and white stones on a 19x19 grid?|Go
Games|2|Which ancient race board game uses 30 checkers and two dice?|Backgammon
Games|2|Which board game's name means "I play" in Spanish — Parchís? — skip|-
Games|2|Which Indian game was the origin of Ludo?|Pachisi
Games|2|Which tabletop role-playing game was first published in 1974?|Dungeons & Dragons
Games|2|What is the highest number on a standard six-sided die?|6
Games|2|What do the opposite faces of a standard die add up to?|7
Games|2|How many sides does a D20 die have?|20
Games|2|How many dominoes are in a standard double-six set?|28
Games|2|In which game do players shout "Bingo!" on completing a line?|Bingo
Games|2|In bingo calling, what number is "legs eleven"?|11
Games|2|In bingo calling, what number is "two fat ladies"?|88
Games|2|In bingo calling, what number is "key of the door"?|21
Games|2|In bingo calling, what number is "Kelly's eye"?|1
Games|2|In bingo calling, what number is "top of the shop"?|90
Games|2|In bingo calling, what number is "clickety-click"?|66
Games|2|In darts, what is the highest score possible with three darts?|180
Games|2|In snooker, what is the maximum break (without free balls)?|147
Clothing|2|What type of garment is a kilt?|A knee-length pleated skirt (Scottish)
Clothing|2|What is the name for the pouch worn at the front of a kilt?|Sporran
Clothing|2|What is the name of the traditional Japanese robe?|Kimono
Clothing|2|What is the name of the traditional Indian garment of a long draped cloth?|Sari
Clothing|2|What is the name of the traditional Korean dress?|Hanbok
Clothing|2|What is the name of the traditional Bavarian leather shorts?|Lederhosen
Clothing|2|What is the name of the traditional Bavarian women's dress?|Dirndl
Clothing|2|What is the name of the Scottish tartan pattern of a clan?|Tartan
Clothing|2|What is the name of the Mexican wide-brimmed hat?|Sombrero
Clothing|2|What is the name of the Turkish brimless red hat with a tassel?|Fez
Clothing|2|What is the name of the hat worn by Sherlock Holmes in illustrations?|Deerstalker
Clothing|2|What is the name of the round, hard felt hat worn by City gents?|Bowler hat
Clothing|2|What is the name of the tall black hat worn with morning dress?|Top hat
Clothing|2|What is the name of the tall bearskin-like fur hat worn by Guards?|Bearskin
Clothing|2|What is the name of the wide-brimmed straw hat associated with Ecuador?|Panama hat
Clothing|2|In which country are Panama hats traditionally made?|Ecuador
Clothing|2|What is the name for a knitted woollen hat with a fold-up brim?|Beanie
Clothing|2|What is the name for a hooded garment worn in the Arctic, from the Inuit?|Anorak (parka)
Clothing|2|What is the name for a sleeveless garment over a shirt, also called a waistcoat in the UK — in the US?|Vest
Clothing|2|What do Americans call trousers?|Pants
Clothing|2|What do Americans call a jumper?|Sweater
Clothing|2|What do Americans call trainers?|Sneakers
Clothing|2|What is the name for a man's formal evening jacket, called a "tuxedo" in the US?|Dinner jacket
Clothing|2|Which fashion designer created the "little black dress"?|Coco Chanel
Clothing|2|Which fashion designer created the "New Look" in 1947?|Christian Dior
Clothing|2|Which British designer popularised the miniskirt in the 1960s?|Mary Quant
Clothing|2|Which British designer was associated with punk fashion and the King's Road shop SEX?|Vivienne Westwood
Clothing|2|Which fashion house uses a double-G logo?|Gucci
Clothing|2|Which fashion house uses an interlocking LV monogram?|Louis Vuitton
Clothing|2|Which fashion house uses interlocking Cs?|Chanel
Clothing|2|Which British fashion house is famous for its check-pattern trench coats?|Burberry
Clothing|2|Which sportswear brand has a "swoosh" logo?|Nike
Clothing|2|Which sportswear brand has three stripes?|Adidas
Clothing|2|Which German brothers founded Adidas and Puma?|Adolf and Rudolf Dassler
Clothing|2|Which brand of denim jeans was founded by Levi Strauss?|Levi's
Clothing|2|What material is denim made from?|Cotton
Clothing|2|Which French city gave its name to denim?|Nîmes (serge de Nîmes)
Clothing|2|Which Italian city gave its name to "jeans"?|Genoa
Clothing|2|Which animal does cashmere wool come from?|Cashmere goat
Clothing|2|Which animal does mohair come from?|Angora goat
Clothing|2|Which animal does angora wool come from?|Angora rabbit
Clothing|2|Which insect produces silk?|Silkworm (moth caterpillar)
Clothing|2|Which plant is linen made from?|Flax
Clothing|2|Which fabric is named after Damascus?|Damask
Clothing|2|Which fabric is named after the Indian city of Calicut?|Calico
Clothing|2|Which fabric is named after the Iraqi city of Mosul?|Muslin
Clothing|2|Which fabric has a raised pile in lines, also called "cord"?|Corduroy
Clothing|2|Which synthetic fabric was invented by DuPont in 1935?|Nylon
Clothing|2|Which stretchy synthetic fibre is also called spandex?|Lycra (elastane)
Clothing|2|Which waterproof fabric was invented by Charles Macintosh?|Rubberised cloth (the mackintosh)
Clothing|2|What is the name of the shoe with a pointed, very high heel?|Stiletto
Clothing|2|Which Dutch footwear is made of wood?|Clogs (klompen)
Clothing|2|Which Australian sheepskin boots became globally popular?|Uggs
Clothing|2|Which British boots with an air-cushioned sole are made in Northamptonshire?|Dr. Martens
Clothing|2|Which rubber boots are named after a duke?|Wellington boots
Firsts|2|Who was the first person to walk on the Moon?|Neil Armstrong
Firsts|2|Who was the first woman in space?|Valentina Tereshkova
Firsts|2|Who was the first person to reach the summit of Everest with Tenzing Norgay?|Edmund Hillary
Firsts|2|Who was the first person to reach the South Pole?|Roald Amundsen
Firsts|2|Who was the first woman to fly solo across the Atlantic?|Amelia Earhart
Firsts|2|Who was the first person to fly solo non-stop across the Atlantic?|Charles Lindbergh
Firsts|2|Who was the first person to run a mile in under four minutes?|Roger Bannister
Firsts|2|Who was the first woman to win a Nobel Prize?|Marie Curie
Firsts|2|Who was the first female Prime Minister of the UK?|Margaret Thatcher
Firsts|2|Who was the first woman to sit in the House of Commons?|Nancy Astor
Firsts|2|Who was the first woman elected to Parliament (though she did not take her seat)?|Constance Markievicz
Firsts|2|Who was the first female doctor to qualify in Britain?|Elizabeth Garrett Anderson
Firsts|2|Who was the first Black president of South Africa?|Nelson Mandela
Firsts|2|Who was the first African American president of the USA?|Barack Obama
Firsts|2|Who was the first person to circumnavigate the globe solo non-stop?|Robin Knox-Johnston
Firsts|2|Whose expedition was the first to circumnavigate the globe?|Ferdinand Magellan's (completed by Juan Sebastián Elcano)
Firsts|2|Who was the first animal to orbit the Earth?|Laika (a dog)
Firsts|2|Who was the first British astronaut?|Helen Sharman
Firsts|2|Who was the first person to swim the English Channel?|Matthew Webb
Firsts|2|Which was the first cloned mammal, born in 1996?|Dolly the sheep
Firsts|2|Who was the first test-tube baby, born in 1978?|Louise Brown
Firsts|2|Who performed the first human heart transplant in 1967?|Christiaan Barnard
Firsts|2|Who was the first person to break the sound barrier in level flight?|Chuck Yeager
Firsts|2|Which country gave women the vote first nationally, in 1893?|New Zealand
Firsts|2|Who was the first Poet Laureate of the UK, appointed in 1668?|John Dryden
Firsts|2|Who was the first winner of the Nobel Peace Prize alongside Frédéric Passy, in 1901?|Henry Dunant
Firsts|2|What was the first feature-length animated film by Disney?|Snow White and the Seven Dwarfs
Firsts|2|What was the first Bond film?|Dr. No
Firsts|2|What was the first video played on MTV?|"Video Killed the Radio Star"
Firsts|2|What was the first product scanned with a barcode in 1974?|A packet of Wrigley's chewing gum
Firsts|2|What was the first item sold on eBay (then AuctionWeb)?|A broken laser pointer
""", 4)
for sub, dd, q, a in misc:
    if a == "-" or "—" in q:
        continue
    g.add(sub, int(dd), q, a)
g.write()
