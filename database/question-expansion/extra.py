"""Top-up batch: year-indexed winners lists, continents, extra anagrams and vocabulary."""
import json, re
from collections import Counter
from qlib import Bank, table
import wordplay as wp  # reuse scramble/unique helpers (re-running wordplay is harmless)

# ---------------- Film: acting Oscars by ceremony year ----------------
f = Bank("film_expansion_extra.csv", "Film")
actor = table("""
1990|Daniel Day-Lewis|My Left Foot
1991|Jeremy Irons|Reversal of Fortune
1992|Anthony Hopkins|The Silence of the Lambs
1993|Al Pacino|Scent of a Woman
1994|Tom Hanks|Philadelphia
1995|Tom Hanks|Forrest Gump
1996|Nicolas Cage|Leaving Las Vegas
1997|Geoffrey Rush|Shine
1998|Jack Nicholson|As Good as It Gets
1999|Roberto Benigni|Life Is Beautiful
2000|Kevin Spacey|American Beauty
2001|Russell Crowe|Gladiator
2002|Denzel Washington|Training Day
2003|Adrien Brody|The Pianist
2004|Sean Penn|Mystic River
2005|Jamie Foxx|Ray
2006|Philip Seymour Hoffman|Capote
2007|Forest Whitaker|The Last King of Scotland
2008|Daniel Day-Lewis|There Will Be Blood
2009|Sean Penn|Milk
2010|Jeff Bridges|Crazy Heart
2011|Colin Firth|The King's Speech
2012|Jean Dujardin|The Artist
2013|Daniel Day-Lewis|Lincoln
2014|Matthew McConaughey|Dallas Buyers Club
2015|Eddie Redmayne|The Theory of Everything
2016|Leonardo DiCaprio|The Revenant
2017|Casey Affleck|Manchester by the Sea
2018|Gary Oldman|Darkest Hour
2019|Rami Malek|Bohemian Rhapsody
2020|Joaquin Phoenix|Joker
2021|Anthony Hopkins|The Father
2022|Will Smith|King Richard
2023|Brendan Fraser|The Whale
2024|Cillian Murphy|Oppenheimer
2025|Adrien Brody|The Brutalist
""", 3)
actress = table("""
1990|Jessica Tandy|Driving Miss Daisy
1991|Kathy Bates|Misery
1992|Jodie Foster|The Silence of the Lambs
1993|Emma Thompson|Howards End
1994|Holly Hunter|The Piano
1995|Jessica Lange|Blue Sky
1996|Susan Sarandon|Dead Man Walking
1997|Frances McDormand|Fargo
1998|Helen Hunt|As Good as It Gets
1999|Gwyneth Paltrow|Shakespeare in Love
2000|Hilary Swank|Boys Don't Cry
2001|Julia Roberts|Erin Brockovich
2002|Halle Berry|Monster's Ball
2003|Nicole Kidman|The Hours
2004|Charlize Theron|Monster
2005|Hilary Swank|Million Dollar Baby
2006|Reese Witherspoon|Walk the Line
2007|Helen Mirren|The Queen
2008|Marion Cotillard|La Vie en Rose
2009|Kate Winslet|The Reader
2010|Sandra Bullock|The Blind Side
2011|Natalie Portman|Black Swan
2012|Meryl Streep|The Iron Lady
2013|Jennifer Lawrence|Silver Linings Playbook
2014|Cate Blanchett|Blue Jasmine
2015|Julianne Moore|Still Alice
2016|Brie Larson|Room
2017|Emma Stone|La La Land
2018|Frances McDormand|Three Billboards Outside Ebbing, Missouri
2019|Olivia Colman|The Favourite
2020|Renée Zellweger|Judy
2021|Frances McDormand|Nomadland
2022|Jessica Chastain|The Eyes of Tammy Faye
2023|Michelle Yeoh|Everything Everywhere All at Once
2024|Emma Stone|Poor Things
2025|Mikey Madison|Anora
""", 3)
for label, rows in (("Best Actor", actor), ("Best Actress", actress)):
    for yr, who, film in rows:
        d = 2 if int(yr) >= 2005 else 3
        f.add("Oscars", d, f"Who won the Oscar for {label} at the {yr} Academy Awards ceremony?", who)
        f.add("Oscars", d, f"For which film did {who} win {label} at the {yr} Academy Awards ceremony?", film)
f.write()

# ---------------- Music: Eurovision winners ----------------
mu = Bank("music_expansion_extra.csv", "Music")
euro = table("""
1956|Switzerland|Refrain|Lys Assia
1957|Netherlands|Net als toen|Corry Brokken
1958|France|Dors, mon amour|André Claveau
1959|Netherlands|Een beetje|Teddy Scholten
1960|France|Tom Pillibi|Jacqueline Boyer
1961|Luxembourg|Nous les amoureux|Jean-Claude Pascal
1962|France|Un premier amour|Isabelle Aubret
1963|Denmark|Dansevise|Grethe and Jørgen Ingmann
1964|Italy|Non ho l'età|Gigliola Cinquetti
1965|Luxembourg|Poupée de cire, poupée de son|France Gall
1966|Austria|Merci, Chérie|Udo Jürgens
1967|United Kingdom|Puppet on a String|Sandie Shaw
1968|Spain|La, la, la|Massiel
1970|Ireland|All Kinds of Everything|Dana
1971|Monaco|Un banc, un arbre, une rue|Séverine
1972|Luxembourg|Après toi|Vicky Leandros
1973|Luxembourg|Tu te reconnaîtras|Anne-Marie David
1974|Sweden|Waterloo|ABBA
1975|Netherlands|Ding-a-dong|Teach-In
1976|United Kingdom|Save Your Kisses for Me|Brotherhood of Man
1977|France|L'oiseau et l'enfant|Marie Myriam
1978|Israel|A-Ba-Ni-Bi|Izhar Cohen and Alphabeta
1979|Israel|Hallelujah|Milk and Honey
1980|Ireland|What's Another Year|Johnny Logan
1981|United Kingdom|Making Your Mind Up|Bucks Fizz
1982|West Germany|Ein bißchen Frieden|Nicole
1983|Luxembourg|Si la vie est cadeau|Corinne Hermès
1984|Sweden|Diggi-Loo Diggi-Ley|Herreys
1985|Norway|La det swinge|Bobbysocks!
1986|Belgium|J'aime la vie|Sandra Kim
1987|Ireland|Hold Me Now|Johnny Logan
1988|Switzerland|Ne partez pas sans moi|Céline Dion
1989|Yugoslavia|Rock Me|Riva
1990|Italy|Insieme: 1992|Toto Cutugno
1991|Sweden|Fångad av en stormvind|Carola
1992|Ireland|Why Me?|Linda Martin
1993|Ireland|In Your Eyes|Niamh Kavanagh
1994|Ireland|Rock 'n' Roll Kids|Paul Harrington and Charlie McGettigan
1995|Norway|Nocturne|Secret Garden
1996|Ireland|The Voice|Eimear Quinn
1997|United Kingdom|Love Shine a Light|Katrina and the Waves
1998|Israel|Diva|Dana International
1999|Sweden|Take Me to Your Heaven|Charlotte Nilsson
2000|Denmark|Fly on the Wings of Love|Olsen Brothers
2001|Estonia|Everybody|Tanel Padar, Dave Benton and 2XL
2002|Latvia|I Wanna|Marie N
2003|Turkey|Everyway That I Can|Sertab Erener
2004|Ukraine|Wild Dances|Ruslana
2005|Greece|My Number One|Helena Paparizou
2006|Finland|Hard Rock Hallelujah|Lordi
2007|Serbia|Molitva|Marija Šerifović
2008|Russia|Believe|Dima Bilan
2009|Norway|Fairytale|Alexander Rybak
2010|Germany|Satellite|Lena
2011|Azerbaijan|Running Scared|Ell & Nikki
2012|Sweden|Euphoria|Loreen
2013|Denmark|Only Teardrops|Emmelie de Forest
2014|Austria|Rise Like a Phoenix|Conchita Wurst
2015|Sweden|Heroes|Måns Zelmerlöw
2016|Ukraine|1944|Jamala
2017|Portugal|Amar pelos dois|Salvador Sobral
2018|Israel|Toy|Netta
2019|Netherlands|Arcade|Duncan Laurence
2021|Italy|Zitti e buoni|Måneskin
2022|Ukraine|Stefania|Kalush Orchestra
2023|Sweden|Tattoo|Loreen
2024|Switzerland|The Code|Nemo
2025|Austria|Wasted Love|JJ
""", 4)
for yr, country, song, artist in euro:
    y = int(yr)
    famous = song in ("Waterloo", "Puppet on a String", "Save Your Kisses for Me", "Making Your Mind Up", "Love Shine a Light", "Euphoria", "Fairytale", "Hard Rock Hallelujah", "Rise Like a Phoenix", "Zitti e buoni", "Arcade", "Tattoo")
    d = 1 if famous else (2 if y >= 1990 else 3)
    mu.add("Eurovision", d, f"Which country won the Eurovision Song Contest in {yr}?", country)
    mu.add("Eurovision", min(4, d + 1), f"Which song won the Eurovision Song Contest in {yr}?", song)
    mu.add("Eurovision", min(4, d + 1), f"Who performed '{song}', the {yr} Eurovision Song Contest winner?", artist)
mu.write()

# ---------------- Sport: Ballon d'Or, Super Bowl, Rugby & Cricket World Cups ----------------
sp = Bank("sport_expansion_extra.csv", "Sport")
ballon = table("""
1956|Stanley Matthews
1957|Alfredo Di Stéfano
1958|Raymond Kopa
1959|Alfredo Di Stéfano
1960|Luis Suárez (Spain)
1961|Omar Sívori
1962|Josef Masopust
1963|Lev Yashin
1964|Denis Law
1965|Eusébio
1966|Bobby Charlton
1967|Flórián Albert
1968|George Best
1969|Gianni Rivera
1970|Gerd Müller
1971|Johan Cruyff
1972|Franz Beckenbauer
1973|Johan Cruyff
1974|Johan Cruyff
1975|Oleg Blokhin
1976|Franz Beckenbauer
1977|Allan Simonsen
1978|Kevin Keegan
1979|Kevin Keegan
1980|Karl-Heinz Rummenigge
1981|Karl-Heinz Rummenigge
1982|Paolo Rossi
1983|Michel Platini
1984|Michel Platini
1985|Michel Platini
1986|Igor Belanov
1987|Ruud Gullit
1988|Marco van Basten
1989|Marco van Basten
1990|Lothar Matthäus
1991|Jean-Pierre Papin
1992|Marco van Basten
1993|Roberto Baggio
1994|Hristo Stoichkov
1995|George Weah
1996|Matthias Sammer
1997|Ronaldo (Brazil)
1998|Zinedine Zidane
1999|Rivaldo
2000|Luís Figo
2001|Michael Owen
2002|Ronaldo (Brazil)
2003|Pavel Nedvěd
2004|Andriy Shevchenko
2005|Ronaldinho
2006|Fabio Cannavaro
2007|Kaká
2008|Cristiano Ronaldo
2009|Lionel Messi
2010|Lionel Messi
2011|Lionel Messi
2012|Lionel Messi
2013|Cristiano Ronaldo
2014|Cristiano Ronaldo
2015|Lionel Messi
2016|Cristiano Ronaldo
2017|Cristiano Ronaldo
2018|Luka Modrić
2019|Lionel Messi
2021|Lionel Messi
2022|Karim Benzema
2023|Lionel Messi
2024|Rodri
2025|Ousmane Dembélé
""", 2)
for yr, who in ballon:
    y = int(yr)
    d = 2 if y >= 2005 else (3 if y >= 1980 else 4)
    sp.add("Football", d, f"Who won the men's Ballon d'Or in {yr}?", who)

def roman(n):
    vals = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    s = ""
    for v, r in vals:
        while n >= v:
            s += r
            n -= v
    return s
sb = ["Green Bay Packers", "Green Bay Packers", "New York Jets", "Kansas City Chiefs", "Baltimore Colts", "Dallas Cowboys", "Miami Dolphins", "Miami Dolphins", "Pittsburgh Steelers", "Pittsburgh Steelers", "Oakland Raiders", "Dallas Cowboys", "Pittsburgh Steelers", "Pittsburgh Steelers", "Oakland Raiders", "San Francisco 49ers", "Washington Redskins", "Los Angeles Raiders", "San Francisco 49ers", "Chicago Bears", "New York Giants", "Washington Redskins", "San Francisco 49ers", "San Francisco 49ers", "New York Giants", "Washington Redskins", "Dallas Cowboys", "Dallas Cowboys", "San Francisco 49ers", "Dallas Cowboys", "Green Bay Packers", "Denver Broncos", "Denver Broncos", "St. Louis Rams", "Baltimore Ravens", "New England Patriots", "Tampa Bay Buccaneers", "New England Patriots", "New England Patriots", "Pittsburgh Steelers", "Indianapolis Colts", "New York Giants", "Pittsburgh Steelers", "New Orleans Saints", "Green Bay Packers", "New York Giants", "Baltimore Ravens", "Seattle Seahawks", "New England Patriots", "Denver Broncos", "New England Patriots", "Philadelphia Eagles", "New England Patriots", "Kansas City Chiefs", "Tampa Bay Buccaneers", "Los Angeles Rams", "Kansas City Chiefs", "Kansas City Chiefs", "Philadelphia Eagles"]
for i, team in enumerate(sb):
    n = i + 1
    name = "50" if n == 50 else roman(n)
    played = 1966 + n
    sp.add("American Football", 3 if n < 30 else 2, f"Which team won Super Bowl {name}, played in {played}?", team)

rwc = table("""
1987|New Zealand|New Zealand and Australia
1991|Australia|England (with France, Ireland, Scotland and Wales)
1995|South Africa|South Africa
1999|Australia|Wales
2003|England|Australia
2007|South Africa|France
2011|New Zealand|New Zealand
2015|New Zealand|England
2019|South Africa|Japan
2023|South Africa|France
""", 3)
for yr, win, host in rwc:
    sp.add("Rugby", 2, f"Which country won the {yr} Rugby World Cup?", win)
    sp.add("Rugby", 3, f"Which country hosted the {yr} Rugby World Cup?" if " and " not in host and "(" not in host else f"Where was the {yr} Rugby World Cup hosted?", host)
cwc = table("""
1975|West Indies
1979|West Indies
1983|India
1987|Australia
1992|Pakistan
1996|Sri Lanka
1999|Australia
2003|Australia
2007|Australia
2011|India
2015|Australia
2019|England
2023|Australia
""", 2)
for yr, win in cwc:
    sp.add("Cricket", 2 if int(yr) >= 1992 else 3, f"Which team won the {yr} men's Cricket World Cup (ODI)?", win)
sp.write()

# ---------------- Geography: continents ----------------
g = Bank("geography_expansion_extra.csv", "Geography")
d = json.load(open("data/annexare_countries.json"))
CONT = {"AF": "Africa", "AS": "Asia", "EU": "Europe", "NA": "North America", "OC": "Oceania", "SA": "South America"}
TRANS = {"RU", "TR", "EG", "KZ", "AZ", "GE", "AM", "CY", "PA", "TT", "ID", "TL", "UM", "IS"}
for code, c in sorted(d.items(), key=lambda kv: kv[1]["name"]):
    if code in wp.SOVEREIGN_SKIP or code in TRANS or c.get("partOf"):
        continue
    cont = CONT.get(c["continent"])
    if not cont:
        continue
    name = c["name"]
    famous = name in ("France", "Germany", "Brazil", "Kenya", "Japan", "China", "India", "Canada", "Mexico", "Argentina", "Nigeria", "Spain", "Italy", "Peru", "Egypt")
    the = "the " if name in ("Bahamas", "Netherlands", "Philippines", "Maldives", "Seychelles", "Comoros", "Gambia", "Dominican Republic", "Central African Republic", "Czech Republic", "Marshall Islands", "Solomon Islands", "United Arab Emirates", "United States", "United Kingdom") else ""
    g.add("Continents", 1 if famous else 2, f"On which continent is {the}{name}?", cont)
g.write()

# ---------------- Wordplay: more anagrams and missing vowels ----------------
w = Bank("wordplay_expansion_extra.csv", "Wordplay")
sets = {
    "US state": "Alabama Alaska Arizona Arkansas California Colorado Connecticut Delaware Florida Georgia Hawaii Idaho Illinois Indiana Iowa Kansas Kentucky Louisiana Maine Maryland Massachusetts Michigan Minnesota Mississippi Missouri Montana Nebraska Nevada Ohio Oklahoma Oregon Pennsylvania Tennessee Texas Utah Vermont Virginia Washington Wisconsin Wyoming".split(),
    "UK city": "Aberdeen Bath Belfast Birmingham Bradford Brighton Bristol Cambridge Canterbury Cardiff Carlisle Chester Coventry Derby Dundee Durham Edinburgh Exeter Glasgow Gloucester Hereford Hull Inverness Lancaster Leeds Leicester Lichfield Lincoln Liverpool London Manchester Newport Norwich Nottingham Oxford Perth Peterborough Plymouth Portsmouth Preston Salford Salisbury Sheffield Southampton Stirling Sunderland Swansea Wakefield Winchester Wolverhampton Worcester York".split(),
    "chemical element": "hydrogen helium lithium carbon nitrogen oxygen fluorine neon sodium magnesium aluminium silicon phosphorus sulfur chlorine argon potassium calcium titanium chromium manganese iron cobalt nickel copper zinc arsenic bromine krypton silver tin iodine xenon platinum gold mercury lead radon uranium plutonium tungsten".split(),
    "bird": "albatross blackbird bluetit buzzard chaffinch condor cormorant crow cuckoo curlew dodo eagle egret emu falcon flamingo goldfinch goose gull hawk heron hummingbird kestrel kingfisher kiwi lapwing magpie mallard nightingale osprey ostrich owl parrot partridge peacock pelican penguin pheasant pigeon puffin raven robin skylark sparrow starling stork swallow swan swift thrush toucan vulture woodpecker wren".split(),
    "dog breed": "beagle boxer bulldog chihuahua collie corgi dachshund dalmatian greyhound husky labrador mastiff pointer poodle pug retriever rottweiler saluki schnauzer setter spaniel terrier whippet weimaraner".split(),
    "planet or dwarf planet": "Mercury Venus Earth Mars Jupiter Saturn Uranus Neptune Pluto Ceres Eris Haumea Makemake".split(),
    "Greek god or goddess": "Zeus Hera Poseidon Hades Ares Aphrodite Athena Apollo Artemis Hermes Hephaestus Dionysus Demeter Hestia Persephone".split(),
    "Shakespeare play": "Hamlet Macbeth Othello Coriolanus Cymbeline Pericles".split(),
}
for label, words in sets.items():
    words = [x for x in words if len(x) >= 4]
    for x in wp.unique_by_letters(words):
        dd = 1 if len(x) <= 5 else (2 if len(x) <= 8 else 3)
        art = "an" if label[0] in "AEIOU" else "a"
        w.add("Anagrams", dd, f"Which {label} is an anagram of {wp.scramble(x)}?", x if x[0].isupper() else x.capitalize())

VOW = set("AEIOU")
def nv(s):
    return "".join(ch for ch in s.upper() if ch not in VOW and ch.isalpha())
mv = {
    "animal": wp.animals,
    "sport": wp.sports,
    "fruit, vegetable or nut": wp.foods,
    "musical instrument": wp.instruments,
    "US state": sets["US state"],
    "UK city": sets["UK city"],
}
for label, words in mv.items():
    words = [x for x in words if len(nv(x)) >= 3]
    cnt = Counter(nv(x) for x in words)
    for x in words:
        if cnt[nv(x)] == 1:
            w.add("Missing Vowels", 2 if len(x) <= 7 else 3, f"Which {label} is this with its vowels removed: {nv(x)}?", x if x[0].isupper() else x.capitalize())
w.write()

# ---------------- Language: more vocabulary ----------------
la = Bank("language_expansion_extra.csv", "Language")
vocab = table("""
kitchen|cuisine|cocina|Küche|cucina
window|fenêtre|ventana|Fenster|finestra
door|porte|puerta|Tür|porta
table|table|mesa|Tisch|tavolo
chair|chaise|silla|Stuhl|sedia
bed|lit|cama|Bett|letto
garden|jardin|jardín|Garten|giardino
beach|plage|playa|Strand|spiaggia
river|rivière|río|Fluss|fiume
island|île|isla|Insel|isola
forest|forêt|bosque|Wald|foresta
sky|ciel|cielo|Himmel|cielo
cloud|nuage|nube|Wolke|nuvola
wind|vent|viento|Wind|vento
fire|feu|fuego|Feuer|fuoco
earth|terre|tierra|Erde|terra
money|argent|dinero|Geld|soldi
shop|magasin|tienda|Laden|negozio
market|marché|mercado|Markt|mercato
hospital|hôpital|hospital|Krankenhaus|ospedale
doctor|médecin|médico|Arzt|medico
teacher|professeur|profesor|Lehrer|insegnante
boy|garçon|chico|Junge|ragazzo
girl|fille|chica|Mädchen|ragazza
man|homme|hombre|Mann|uomo
woman|femme|mujer|Frau|donna
child|enfant|niño|Kind|bambino
son|fils|hijo|Sohn|figlio
daughter|fille|hija|Tochter|figlia
cow|vache|vaca|Kuh|mucca
pig|cochon|cerdo|Schwein|maiale
sheep|mouton|oveja|Schaf|pecora
mouse|souris|ratón|Maus|topo
bear|ours|oso|Bär|orso
wolf|loup|lobo|Wolf|lupo
rabbit|lapin|conejo|Kaninchen|coniglio
potato|pomme de terre|patata|Kartoffel|patata
orange (fruit)|orange|naranja|Orange|arancia
strawberry|fraise|fresa|Erdbeere|fragola
coffee|café|café|Kaffee|caffè
tea|thé|té|Tee|tè
sugar|sucre|azúcar|Zucker|zucchero
salt|sel|sal|Salz|sale
meat|viande|carne|Fleisch|carne
knife|couteau|cuchillo|Messer|coltello
spoon|cuillère|cuchara|Löffel|cucchiaio
fork|fourchette|tenedor|Gabel|forchetta
cup|tasse|taza|Tasse|tazza
shoe|chaussure|zapato|Schuh|scarpa
hat|chapeau|sombrero|Hut|cappello
shirt|chemise|camisa|Hemd|camicia
old|vieux|viejo|alt|vecchio
new|nouveau|nuevo|neu|nuovo
hot|chaud|caliente|heiß|caldo
cold|froid|frío|kalt|freddo
happy|heureux|feliz|glücklich|felice
beautiful|beau|hermoso|schön|bello
fast|rapide|rápido|schnell|veloce
left|gauche|izquierda|links|sinistra
right (direction)|droite|derecha|rechts|destra
today|aujourd'hui|hoy|heute|oggi
tomorrow|demain|mañana|morgen|domani
yesterday|hier|ayer|gestern|ieri
always|toujours|siempre|immer|sempre
never|jamais|nunca|nie|mai
January|janvier|enero|Januar|gennaio
August|août|agosto|August|agosto
December|décembre|diciembre|Dezember|dicembre
""", 5)
langs = ["French", "Spanish", "German", "Italian"]
for row in vocab:
    eng = row[0]
    base_eng = eng.split(" (")[0]
    for i, lang in enumerate(langs):
        x = row[i + 1]
        if x.lower() == base_eng.lower():
            continue
        dd = 2 if lang in ("French", "Spanish") else 3
        la.add(f"{lang} Words", dd, f"What is the {lang} word for '{eng}'?", x)
        if (lang, eng) in {("French", "daughter"), ("French", "girl"), ("Spanish", "tomorrow"), ("German", "tomorrow"), ("Spanish", "potato"), ("Italian", "potato"), ("Spanish", "coffee"), ("French", "coffee"), ("French", "money"), ("Spanish", "hat"), ("French", "table"), ("Italian", "sky"), ("Spanish", "meat"), ("Italian", "meat"), ("French", "beautiful")}:
            continue
        la.add(f"{lang} Words", dd + 1 if dd < 4 else 4, f"What does the {lang} word '{x}' mean in English?", base_eng)
la.write()
