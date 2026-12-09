from qlib import Bank, table

b = Bank("language_expansion.csv", "Language")

# English | French | Spanish | German | Italian
vocab = table("""
one|un|uno|eins|uno
two|deux|dos|zwei|due
three|trois|tres|drei|tre
four|quatre|cuatro|vier|quattro
five|cinq|cinco|fünf|cinque
six|six|seis|sechs|sei
seven|sept|siete|sieben|sette
eight|huit|ocho|acht|otto
nine|neuf|nueve|neun|nove
ten|dix|diez|zehn|dieci
twenty|vingt|veinte|zwanzig|venti
hundred|cent|cien|hundert|cento
thousand|mille|mil|tausend|mille
Monday|lundi|lunes|Montag|lunedì
Tuesday|mardi|martes|Dienstag|martedì
Wednesday|mercredi|miércoles|Mittwoch|mercoledì
Thursday|jeudi|jueves|Donnerstag|giovedì
Friday|vendredi|viernes|Freitag|venerdì
Saturday|samedi|sábado|Samstag|sabato
Sunday|dimanche|domingo|Sonntag|domenica
red|rouge|rojo|rot|rosso
blue|bleu|azul|blau|blu
green|vert|verde|grün|verde
yellow|jaune|amarillo|gelb|giallo
black|noir|negro|schwarz|nero
white|blanc|blanco|weiß|bianco
dog|chien|perro|Hund|cane
cat|chat|gato|Katze|gatto
horse|cheval|caballo|Pferd|cavallo
bird|oiseau|pájaro|Vogel|uccello
fish|poisson|pez|Fisch|pesce
house|maison|casa|Haus|casa
water|eau|agua|Wasser|acqua
bread|pain|pan|Brot|pane
cheese|fromage|queso|Käse|formaggio
apple|pomme|manzana|Apfel|mela
milk|lait|leche|Milch|latte
wine|vin|vino|Wein|vino
beer|bière|cerveza|Bier|birra
book|livre|libro|Buch|libro
school|école|escuela|Schule|scuola
church|église|iglesia|Kirche|chiesa
sun|soleil|sol|Sonne|sole
moon|lune|luna|Mond|luna
star|étoile|estrella|Stern|stella
sea|mer|mar|Meer|mare
mountain|montagne|montaña|Berg|montagna
tree|arbre|árbol|Baum|albero
flower|fleur|flor|Blume|fiore
friend|ami|amigo|Freund|amico
mother|mère|madre|Mutter|madre
father|père|padre|Vater|padre
brother|frère|hermano|Bruder|fratello
sister|sœur|hermana|Schwester|sorella
king|roi|rey|König|re
queen|reine|reina|Königin|regina
hello|bonjour|hola|hallo|ciao
goodbye|au revoir|adiós|auf Wiedersehen|arrivederci
thank you|merci|gracias|danke|grazie
please|s'il vous plaît|por favor|bitte|per favore
yes|oui|sí|ja|sì
no|non|no|nein|no
morning|matin|mañana|Morgen|mattina
night|nuit|noche|Nacht|notte
day|jour|día|Tag|giorno
year|an|año|Jahr|anno
love|amour|amor|Liebe|amore
heart|cœur|corazón|Herz|cuore
head|tête|cabeza|Kopf|testa
hand|main|mano|Hand|mano
eye|œil|ojo|Auge|occhio
small|petit|pequeño|klein|piccolo
big|grand|grande|groß|grande
good|bon|bueno|gut|buono
car|voiture|coche|Auto|macchina
train|train|tren|Zug|treno
city|ville|ciudad|Stadt|città
street|rue|calle|Straße|strada
bridge|pont|puente|Brücke|ponte
egg|œuf|huevo|Ei|uovo
butter|beurre|mantequilla|Butter|burro
chicken|poulet|pollo|Huhn|pollo
spring (season)|printemps|primavera|Frühling|primavera
summer|été|verano|Sommer|estate
autumn|automne|otoño|Herbst|autunno
winter|hiver|invierno|Winter|inverno
snow|neige|nieve|Schnee|neve
rain|pluie|lluvia|Regen|pioggia
""", 5)
langs = ["French", "Spanish", "German", "Italian"]
skip_same = {"no", "winter", "butter", "hand", "train"}
for row in vocab:
    eng = row[0]
    for i, lang in enumerate(langs):
        w = row[i + 1]
        if w.lower() == eng.split(" (")[0].lower():
            continue
        base = 1 if eng in ("one", "two", "three", "hello", "goodbye", "thank you", "yes", "red", "dog", "cat") else 2
        if lang in ("German", "Italian") and base == 2:
            base = 3 if eng in ("church", "bridge", "butter", "autumn", "street", "sister", "brother", "queen", "heart") else 2
        b.add(f"{lang} Words", base, f"What is the {lang} word for '{eng}'?", w)
        if (lang, eng) in {("Spanish", "morning"), ("German", "morning"), ("French", "year"), ("Italian", "hello"), ("French", "one"), ("Spanish", "one"), ("Italian", "one")}:
            continue
        b.add(f"{lang} Words", base + 1 if base < 4 else 4, f"What does the {lang} word '{w}' mean in English?", eng.split(" (")[0])

# Latin & foreign phrases used in English
phrases = table("""
carpe diem|seize the day|1
ad hoc|for this purpose|2
ad infinitum|to infinity|2
ad nauseam|to the point of sickness|2
alma mater|nourishing mother|3
alter ego|other self|2
anno Domini|in the year of the Lord|2
ante meridiem (a.m.)|before midday|2
post meridiem (p.m.)|after midday|2
bona fide|in good faith|2
caveat emptor|let the buyer beware|2
cogito, ergo sum|I think, therefore I am|2
de facto|in fact|2
de jure|by law|3
et cetera|and the rest|1
exempli gratia (e.g.)|for example|2
id est (i.e.)|that is|2
habeas corpus|you should have the body|3
in situ|in its original place|2
in vitro|in glass|2
mea culpa|my fault|2
modus operandi|method of operating|2
non sequitur|it does not follow|3
per annum|per year|2
per capita|by heads (per person)|2
persona non grata|unwelcome person|2
post mortem|after death|2
prima facie|at first sight|3
pro bono|for the public good|2
quid pro quo|something for something|2
status quo|the existing state of affairs|2
sub judice|under judgement|3
tempus fugit|time flies|2
terra firma|solid ground|2
vice versa|the other way round|2
veni, vidi, vici|I came, I saw, I conquered|1
in memoriam|in memory of|2
magnum opus|great work|2
curriculum vitae|course of life|2
alibi|elsewhere|3
ergo|therefore|2
verbatim|word for word|2
deus ex machina|god from the machine|3
e pluribus unum|out of many, one|3
semper fidelis|always faithful|3
in vino veritas|in wine there is truth|2
rigor mortis|stiffness of death|2
memento mori|remember that you must die|3
sine qua non|without which not (an essential condition)|4
nota bene (N.B.)|note well|2
post scriptum (P.S.)|written after|2
requiescat in pace (R.I.P.)|rest in peace|1
quod erat demonstrandum (Q.E.D.)|which was to be demonstrated|3
déjà vu|already seen|1
faux pas|false step|2
raison d'être|reason for being|2
joie de vivre|joy of living|2
savoir-faire|know-how|3
c'est la vie|that's life|1
bon appétit|enjoy your meal|1
bon voyage|have a good journey|1
coup d'état|blow of state|3
cul-de-sac|bottom of the bag|3
en route|on the way|1
fait accompli|accomplished fact|3
femme fatale|deadly woman|2
haute couture|high dressmaking|3
laissez-faire|let do (leave alone)|3
nouveau riche|newly rich|2
par excellence|by excellence (the best of its kind)|3
pièce de résistance|piece of resistance (the showpiece)|3
répondez s'il vous plaît (RSVP)|please reply|1
tête-à-tête|head to head (private conversation)|2
vis-à-vis|face to face|2
avant-garde|advance guard|3
crème de la crème|cream of the cream|2
esprit de corps|group spirit|3
enfant terrible|terrible child|3
carte blanche|blank card (full discretion)|2
déjà vu — dup|-|9
fiesta|festival|1
siesta|afternoon nap|1
hasta la vista|until the sight (see you later)|1
aficionado|enthusiast|2
mañana|tomorrow|1
gesundheit|health|1
wanderlust|desire to wander|2
schadenfreude|pleasure from others' misfortune|2
zeitgeist|spirit of the age|2
angst|anxiety|2
kindergarten|children's garden|2
doppelgänger|double-goer|2
kitsch|tacky, gaudy art|3
poltergeist|noisy ghost|2
leitmotif|leading motif|3
wunderkind|wonder child|2
la dolce vita|the sweet life|2
al dente|to the tooth|2
bravo|well done|1
fiasco|bottle (failure)|4
graffiti|scratchings|3
paparazzi|buzzing insects (photographers)|4
prima donna|first lady|2
tsunami|harbour wave|2
karaoke|empty orchestra|2
tycoon|great lord|3
emoji|picture character|3
origami|folding paper|2
kamikaze|divine wind|2
sushi|sour rice|3
hygge|cosiness|2
smorgasbord|sandwich table|3
ombudsman|representative|3
shampoo|massage|3
pyjamas|leg clothing|3
bungalow|house in the Bengal style|3
jungle|wilderness|3
guru|teacher|2
karma|action|3
""", 3)
for p, m, d in phrases:
    if d == "9":
        continue
    b.add("Foreign Phrases", int(d), f"What does '{p}' literally mean?", m)

origins = table("""
algebra|Arabic|2
alcohol|Arabic|2
sofa|Arabic|3
coffee|Arabic (via Turkish)|3
safari|Swahili|2
robot|Czech|2
kayak|Inuit|2
igloo|Inuit|1
anorak|Inuit (Greenlandic)|3
tea|Chinese|2
ketchup|Chinese (Hokkien)|3
typhoon|Chinese|3
kowtow|Chinese|3
tycoon|Japanese|3
karaoke|Japanese|1
tsunami|Japanese|1
emoji|Japanese|1
origami|Japanese|1
pyjamas|Persian (via Hindi/Urdu)|3
bungalow|Hindi (Bengali)|2
shampoo|Hindi|2
jungle|Hindi|2
juggernaut|Hindi (Sanskrit)|3
avatar|Sanskrit|3
yoga|Sanskrit|1
mantra|Sanskrit|2
chocolate|Nahuatl (Aztec)|2
tomato|Nahuatl (Aztec)|2
avocado|Nahuatl (Aztec)|3
chilli|Nahuatl (Aztec)|3
kangaroo|Guugu Yimithirr (Aboriginal Australian)|3
boomerang|Dharug (Aboriginal Australian)|3
koala|Dharug (Aboriginal Australian)|3
moose|Algonquian (Native American)|3
raccoon|Powhatan (Native American)|3
hammock|Taíno|3
hurricane|Taíno|3
barbecue|Taíno|3
canoe|Taíno|3
tattoo|Polynesian (Tahitian)|3
taboo|Tongan|3
ukulele|Hawaiian|2
wiki|Hawaiian|2
ski|Norwegian|2
slalom|Norwegian|3
fjord|Norwegian|2
ombudsman|Swedish|3
smorgasbord|Swedish|2
hygge|Danish (Norwegian)|2
sauna|Finnish|1
yacht|Dutch|2
cookie|Dutch|2
boss|Dutch|3
landscape|Dutch|3
easel|Dutch|3
kindergarten|German|1
hamster|German|3
poodle|German|3
pretzel|German|2
bagel|Yiddish|2
glitch|Yiddish|3
chutzpah|Yiddish|2
klutz|Yiddish|2
shmooze|Yiddish|3
piano|Italian|1
umbrella|Italian|2
balcony|Italian|2
volcano|Italian|2
ballot|Italian|3
mosquito|Spanish|2
tornado|Spanish|2
patio|Spanish|2
cargo|Spanish|3
guerrilla|Spanish|2
breeze|Spanish|3
llama|Quechua|3
jerky (meat)|Quechua|4
penguin|Welsh (disputed)|9
whisky|Scottish Gaelic|2
slogan|Scottish Gaelic|3
galore|Irish Gaelic|3
smithereens|Irish|3
brogue|Irish|3
trousers|Irish/Scottish Gaelic|4
zombie|Kongo (via Haitian Creole)|3
banjo|Kimbundu (West African)|4
safari — dup|-|9
""", 3)
for w, lang, d in origins:
    if d == "9":
        continue
    b.add("Word Origins", int(d), f"From which language does the English word '{w}' come?", lang)

ologies = table("""
the study of birds|Ornithology|2
the study of insects|Entomology|2
the study of fungi|Mycology|3
the study of the mind and behaviour|Psychology|1
the study of earthquakes|Seismology|2
the study of weather|Meteorology|2
the study of rocks and the Earth|Geology|1
the study of fossils and ancient life|Palaeontology|2
the study of human cultures and societies|Anthropology|2
the study of past human activity through artefacts|Archaeology|1
the study of the heart|Cardiology|2
the study of the skin|Dermatology|2
the study of the nervous system|Neurology|2
the study of cancer|Oncology|2
the study of the eye|Ophthalmology|3
the study of blood|Haematology|3
the study of the kidneys|Nephrology|3
the study of hormones and glands|Endocrinology|3
the study of the elderly and ageing|Gerontology|3
the study of disease|Pathology|2
the study of drugs and their effects|Pharmacology|2
the study of poisons|Toxicology|2
the study of fish|Ichthyology|3
the study of reptiles and amphibians|Herpetology|3
the study of mammals|Mammalogy|3
the study of shells and molluscs|Conchology|4
the study of spiders|Arachnology|3
the study of plants|Botany|1
the study of animals|Zoology|1
the study of cells|Cytology|3
the study of tissues|Histology|4
the study of heredity and genes|Genetics|1
the study of viruses|Virology|2
the study of bacteria and microorganisms|Microbiology|2
the study of insects' cousins, ticks and mites|Acarology|4
the study of word origins|Etymology|2
the study of language|Linguistics|2
the study of speech sounds|Phonetics|3
the study of meaning in language|Semantics|3
the study of handwriting|Graphology|3
the study of coins|Numismatics|3
the study of stamps (collecting)|Philately|2
the study of flags|Vexillology|3
the study of family history|Genealogy|2
the study of heraldry and coats of arms|Heraldry|9
the study of maps and map-making|Cartography|2
the study of caves|Speleology|3
the study of water|Hydrology|3
the study of oceans|Oceanography|2
the study of glaciers and ice|Glaciology|3
the study of volcanoes|Volcanology|2
the study of soil|Pedology|4
the study of the universe as a whole|Cosmology|2
the study of celestial objects|Astronomy|1
the study of time measurement|Horology|3
the study of bells and bell-ringing|Campanology|3
the study of wine|Oenology|3
the study of trees|Dendrology|3
the study of mosses|Bryology|4
the study of tree rings to date events|Dendrochronology|4
the study of dreams|Oneirology|4
the study of religion and God|Theology|2
the study of crime and criminals|Criminology|2
the study of society|Sociology|1
the study of knowledge|Epistemology|4
the study of being and existence|Ontology|4
the study of reasoning|Logic|9
the study of teaching methods|Pedagogy|3
the study of the teeth|Odontology|4
the study of the ear, nose and throat|Otolaryngology|4
the study of the elderly's diseases (care)|Geriatrics|9
the study of children's medicine|Paediatrics|2
the study of bones|Osteology|3
the study of muscles|Myology|4
the study of the immune system|Immunology|2
the study of the digestive system|Gastroenterology|3
the study of joints and rheumatic disease|Rheumatology|3
the study of the lungs|Pulmonology|3
the study of sleep|Somnology|4
the study of hair and scalp|Trichology|3
the study of fingerprints|Dactylography|4
the study of serial killers — skip|-|9
the study of mushrooms — dup|-|9
the study of whales — cetology|Cetology|3
the study of bees|Melittology|4
the study of ants|Myrmecology|4
the study of snakes|Ophiology|4
the study of eggs|Oology|4
the study of nests|Caliology|9
""", 3)
for desc, word, d in ologies:
    if d == "9":
        continue
    desc = desc.split(" — ")[0]
    b.add("Ologies", int(d), f"What is the name for {desc}?", word)

phobias = table("""
spiders|Arachnophobia|1
heights|Acrophobia|2
enclosed spaces|Claustrophobia|1
open or public spaces|Agoraphobia|2
water|Hydrophobia (aquaphobia)|2
snakes|Ophidiophobia|3
dogs|Cynophobia|3
cats|Ailurophobia|4
birds|Ornithophobia|3
the number 13|Triskaidekaphobia|2
Friday the 13th|Paraskevidekatriaphobia|4
long words|Hippopotomonstrosesquippedaliophobia|3
germs|Mysophobia (germophobia)|3
blood|Haemophobia|3
needles|Trypanophobia|3
the dark|Nyctophobia|2
thunder and lightning|Astraphobia|3
flying|Aerophobia|2
foreigners or strangers|Xenophobia|1
fire|Pyrophobia|2
death|Thanatophobia|3
clowns|Coulrophobia|2
being without a mobile phone|Nomophobia|3
holes in clusters|Trypophobia|3
public speaking|Glossophobia|3
dentists|Dentophobia|3
ghosts|Phasmophobia|4
the sun|Heliophobia|4
crowds|Ochlophobia (enochlophobia)|4
mice|Musophobia|4
bees|Apiphobia|4
frogs|Ranidaphobia|4
being alone|Monophobia (autophobia)|4
fish|Ichthyophobia|4
peanut butter sticking to the roof of your mouth|Arachibutyrophobia|3
the number 666|Hexakosioihexekontahexaphobia|4
horses|Equinophobia|4
light|Photophobia|9
""", 3)
for f, word, d in phobias:
    if d == "9":
        continue
    b.add("Phobias", int(d), f"What is the name for a fear of {f}?", word)

nato = ["Alfa", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot", "Golf", "Hotel", "India", "Juliett", "Kilo", "Lima", "Mike", "November", "Oscar", "Papa", "Quebec", "Romeo", "Sierra", "Tango", "Uniform", "Victor", "Whiskey", "X-ray", "Yankee", "Zulu"]
for i, w in enumerate(nato):
    letter = chr(65 + i)
    b.add("NATO Alphabet", 2 if letter in "ABCDEGHMORSTVZ" else 3, f"What word represents the letter {letter} in the NATO phonetic alphabet?", w)
    b.add("NATO Alphabet", 1, f"Which letter does '{w}' represent in the NATO phonetic alphabet?", letter)

greek = ["Alpha", "Beta", "Gamma", "Delta", "Epsilon", "Zeta", "Eta", "Theta", "Iota", "Kappa", "Lambda", "Mu", "Nu", "Xi", "Omicron", "Pi", "Rho", "Sigma", "Tau", "Upsilon", "Phi", "Chi", "Psi", "Omega"]
ordn = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth", "thirteenth", "fourteenth", "fifteenth", "sixteenth", "seventeenth", "eighteenth", "nineteenth", "twentieth", "twenty-first", "twenty-second", "twenty-third", "twenty-fourth"]
for i, g in enumerate(greek):
    d = 1 if i in (0, 23) else (2 if i < 5 or g in ("Pi", "Sigma") else 3)
    b.add("Alphabets", d, f"What is the {ordn[i]} letter of the Greek alphabet?", g)
b.add("Alphabets", 1, "How many letters are in the English alphabet?", "26")
b.add("Alphabets", 2, "How many letters are in the Greek alphabet?", "24")
b.add("Alphabets", 3, "How many letters are in the modern Russian alphabet?", "33")
b.add("Alphabets", 3, "How many letters are in the Hawaiian alphabet?", "13")
b.add("Alphabets", 3, "How many letters are in the Arabic alphabet?", "28")
b.add("Alphabets", 3, "How many letters are in the Hebrew alphabet?", "22")
b.add("Alphabets", 3, "How many letters are in the modern Spanish alphabet?", "27")

oflang = table("""
Brazil|Portuguese|1
Mexico|Spanish|1
Argentina|Spanish|1
Angola|Portuguese|2
Mozambique|Portuguese|2
Egypt|Arabic|1
Iran|Persian (Farsi)|2
Afghanistan|Pashto and Dari|3
Pakistan|Urdu (and English)|2
Bangladesh|Bengali|2
Israel|Hebrew|1
Ethiopia|Amharic|3
Kenya|Swahili and English|2
Tanzania|Swahili (and English)|2
Austria|German|1
Liechtenstein|German|2
Belgium|Dutch, French and German|2
Switzerland|German, French, Italian and Romansh|2
Luxembourg|Luxembourgish, French and German|3
Netherlands|Dutch|1
Suriname|Dutch|3
Haiti|Haitian Creole and French|3
Ireland|Irish and English|2
Malta|Maltese and English|3
Iceland|Icelandic|1
Greenland|Greenlandic|3
Finland|Finnish and Swedish|2
Estonia|Estonian|2
Hungary|Hungarian (Magyar)|2
Romania|Romanian|1
Moldova|Romanian|3
Albania|Albanian|2
Greece|Greek|1
Cyprus|Greek and Turkish|2
Turkey|Turkish|1
Armenia|Armenian|2
Georgia (country)|Georgian|2
Thailand|Thai|1
Vietnam|Vietnamese|1
Cambodia|Khmer|3
Laos|Lao|3
Myanmar|Burmese|3
Indonesia|Indonesian|2
Malaysia|Malay|2
Philippines|Filipino and English|2
South Korea|Korean|1
Mongolia|Mongolian|2
Sri Lanka|Sinhala and Tamil|3
Nepal|Nepali|2
New Zealand|English, Māori and NZ Sign Language|2
Paraguay|Spanish and Guaraní|3
Peru|Spanish, Quechua and Aymara|3
Bolivia|Spanish (and 36 Indigenous languages)|4
Madagascar|Malagasy and French|3
Somalia|Somali and Arabic|3
Senegal|French|9
Rwanda|Kinyarwanda, French, English and Swahili|4
Wales|Welsh and English|9
Canada|English and French|1
India|Hindi and English (union government)|2
Singapore|English, Malay, Mandarin and Tamil|3
South Africa — 12 official languages|-|9
""", 3)
for c, l, d in oflang:
    if d == "9" or l == "-":
        continue
    cn = c.replace(" (country)", "")
    b.add("World Languages", int(d), f"What is the official language of {cn}?" if " and " not in l and "," not in l else f"What are the official languages of {cn}?", l)

facts = table("""
World Languages|2|How many official languages does South Africa have?|12
World Languages|2|Which language has the most native speakers in the world?|Mandarin Chinese
World Languages|2|What is the most widely spoken language in South America?|Portuguese
World Languages|2|Which language is spoken in Catalonia alongside Spanish?|Catalan
World Languages|2|Which language is spoken in the Basque Country and has no known relatives?|Basque (Euskara)
World Languages|2|Which language is the Breton language most closely related to?|Cornish
World Languages|2|Which Celtic language is spoken on the Isle of Man?|Manx
World Languages|2|Which constructed language was created by L. L. Zamenhof in 1887?|Esperanto
World Languages|2|Which constructed language is spoken by Klingons in Star Trek?|Klingon
World Languages|2|Which language did J. R. R. Tolkien create for his Elves, inspired by Finnish?|Quenya
World Languages|2|Which constructed language was created for the Dothraki in Game of Thrones?|Dothraki
World Languages|2|What is the language of the Roman Empire?|Latin
World Languages|2|What is the national language of Wales?|Welsh
World Languages|2|What is the name of the Hindu sacred language of ancient India?|Sanskrit
World Languages|2|What script is used to write Russian?|Cyrillic
World Languages|2|What script is used to write Hindi?|Devanagari
World Languages|2|What is the Korean alphabet called?|Hangul
World Languages|2|What are the two Japanese syllabaries called?|Hiragana and katakana
World Languages|2|What are the Chinese-derived characters used in Japanese called?|Kanji
World Languages|2|What is the name of the ancient Irish alphabet carved on stones?|Ogham
World Languages|2|What is the name of the ancient Germanic alphabet?|Runes (Futhark)
World Languages|2|Which stone helped decipher Egyptian hieroglyphs?|The Rosetta Stone
World Languages|2|Who first deciphered Egyptian hieroglyphs in 1822?|Jean-François Champollion
World Languages|2|Which tactile writing system was invented by a Frenchman in the 1820s?|Braille
World Languages|2|What is the language of instruction at the Vatican?|Latin (and Italian)
World Languages|2|Which language family includes English, German and Dutch?|Germanic
World Languages|2|Which language family includes French, Spanish and Italian?|Romance
World Languages|2|Which language family includes Russian, Polish and Czech?|Slavic
World Languages|2|Which language family includes Finnish, Estonian and Hungarian?|Uralic (Finno-Ugric)
World Languages|2|What is the name of the sign language used in Britain?|British Sign Language (BSL)
World Languages|2|Which language is spoken in Quebec?|French
World Languages|2|What is the main language of Flanders?|Dutch (Flemish)
World Languages|2|What is the main language of Wallonia?|French
World Languages|2|Which country has the most official languages?|Zimbabwe (16)
World Languages|2|Which country has the most languages spoken (over 800)?|Papua New Guinea
World Languages|2|What does the Hawaiian word "aloha" mean?|Hello, goodbye and love
World Languages|2|What does the Hawaiian word "mahalo" mean?|Thank you
World Languages|2|What does the Māori word "kia ora" mean?|Hello (be well)
World Languages|2|What does the Welsh word "croeso" mean?|Welcome
World Languages|2|What does "Cymru" mean in English?|Wales
World Languages|2|What does the Welsh word "diolch" mean?|Thank you
World Languages|2|What does the Scottish Gaelic phrase "slàinte" mean?|Health (cheers)
World Languages|2|What does the Irish word "craic" mean?|Fun, gossip or enjoyable conversation
World Languages|2|What does the Hindi word "namaste" mean as a greeting?|I bow to you
World Languages|2|What does the Hebrew word "shalom" mean?|Peace
World Languages|2|What does the Arabic word "salaam" mean?|Peace
World Languages|2|What does the Swahili word "jambo" mean?|Hello
World Languages|2|What does "hakuna matata" mean in Swahili?|No worries
World Languages|2|What does the Japanese word "arigatou" mean?|Thank you
World Languages|2|What does the Japanese word "sayonara" mean?|Goodbye
World Languages|2|What does the Japanese word "konnichiwa" mean?|Hello (good afternoon)
World Languages|2|What does the Mandarin greeting "nǐ hǎo" mean?|Hello
World Languages|2|What does the Russian word "spasibo" mean?|Thank you
World Languages|2|What does the Russian word "nyet" mean?|No
World Languages|2|What does the Russian word "da" mean?|Yes
World Languages|2|What does the Dutch word "dank je" mean?|Thank you
World Languages|2|What does the Portuguese word "obrigado" mean?|Thank you
World Languages|2|What does the Greek word "efcharistó" mean?|Thank you
World Languages|2|What does the Turkish word "merhaba" mean?|Hello
World Languages|2|What does the Swedish word "tack" mean?|Thank you
World Languages|2|What does the Danish word "skål" mean as a toast?|Cheers
World Languages|2|What does the Italian word "salute" mean as a toast?|Health (cheers)
World Languages|2|What does the Spanish word "salud" mean as a toast?|Health (cheers)
World Languages|2|What does the German word "Prost" mean?|Cheers
World Languages|2|What does the French phrase "santé" mean as a toast?|Health (cheers)
World Languages|2|What does the Polish phrase "na zdrowie" mean?|To your health (cheers)
Grammar|2|What is the name for a word that describes a noun?|Adjective
Grammar|2|What is the name for a word that describes a verb?|Adverb
Grammar|2|What is the name for a word used in place of a noun?|Pronoun
Grammar|2|What is the name for a word that names a person, place or thing?|Noun
Grammar|2|What is the name for a word that shows an action?|Verb
Grammar|2|What is the name for a word that joins clauses, like "and" or "but"?|Conjunction
Grammar|2|What is the name for a word that shows position, like "under" or "on"?|Preposition
Grammar|2|What is the name for an exclamation like "Wow!" or "Ouch!"?|Interjection
Grammar|2|What is the name for words like "a", "an" and "the"?|Articles
Grammar|2|What is the name for a word with the same meaning as another?|Synonym
Grammar|2|What is the name for a word with the opposite meaning to another?|Antonym
Grammar|2|What is the name for words that sound the same but have different meanings?|Homophones
Grammar|2|What is the name for words spelled the same but with different meanings?|Homographs (homonyms)
Grammar|2|What is the name for a word that reads the same backwards as forwards?|Palindrome
Grammar|2|What is the name for a word formed by rearranging the letters of another?|Anagram
Grammar|2|What is the name for a word formed from initials and pronounced as a word, like NASA?|Acronym
Grammar|2|What is the name for a word formed by blending two words, like "brunch"?|Portmanteau
Grammar|2|What is the name for a sentence that uses every letter of the alphabet?|Pangram
Grammar|2|What is the name for a sentence or phrase where the first letters spell a word?|Acrostic
Grammar|2|What is the name for a mild word used in place of a harsh one?|Euphemism
Grammar|2|What is the name for a clichéd phrase that has lost its impact?|Cliché
Grammar|2|What is the name for an unintended misuse of a similar-sounding word, named after a Sheridan character?|Malapropism
Grammar|2|What is the name for swapping the initial sounds of words, like "tease my ears" for "ease my tears"?|Spoonerism
Grammar|2|What is the punctuation mark called that indicates possession or omission?|Apostrophe
Grammar|2|What is the punctuation mark ";" called?|Semicolon
Grammar|2|What is the punctuation mark ":" called?|Colon
Grammar|2|What is the punctuation mark "&" called?|Ampersand
Grammar|2|What is the punctuation mark "#" called in the UK?|Hash
Grammar|2|What is the punctuation mark "..." called?|Ellipsis
Grammar|2|What is the interrobang?|A combined question mark and exclamation mark
Grammar|2|What is the name for the comma used before "and" in a list?|Oxford comma (serial comma)
Grammar|2|What is the past tense of "to swim"?|Swam
Grammar|2|What is the past participle of "to swim"?|Swum
Grammar|2|What is the plural of "mouse"?|Mice
Grammar|2|What is the plural of "goose"?|Geese
Grammar|2|What is the plural of "ox"?|Oxen
Grammar|2|What is the plural of "cactus"?|Cacti (or cactuses)
Grammar|2|What is the plural of "criterion"?|Criteria
Grammar|2|What is the plural of "phenomenon"?|Phenomena
Grammar|2|What is the plural of "crisis"?|Crises
Grammar|2|What is the plural of "thesis"?|Theses
Grammar|2|What is the plural of "appendix" (in a book)?|Appendices
Grammar|2|What is the plural of "fungus"?|Fungi
Grammar|2|What is the plural of "nucleus"?|Nuclei
Grammar|2|What is the plural of "stimulus"?|Stimuli
Grammar|2|What is the plural of "medium" (in the sense of a psychic)?|Mediums
Grammar|2|What is the plural of "bacterium"?|Bacteria
Grammar|2|What is the plural of "datum"?|Data
Grammar|2|What is the plural of "louse"?|Lice
Grammar|2|What is the plural of "die" (gaming cube)?|Dice
Grammar|2|What is the plural of "sheep"?|Sheep
Grammar|2|What is the plural of "child"?|Children
Grammar|2|What is the plural of "tooth"?|Teeth
Grammar|2|What is the plural of "passer-by"?|Passers-by
Grammar|2|What is the plural of "mother-in-law"?|Mothers-in-law
Grammar|2|What is the plural of "octopus" most commonly used in English?|Octopuses
Grammar|2|What is the plural of "index" in mathematics?|Indices
Grammar|2|What is the plural of "larva"?|Larvae
Grammar|2|What is the plural of "vertebra"?|Vertebrae
Grammar|2|What is the plural of "alumnus"?|Alumni
Grammar|2|What is the plural of "seraph"?|Seraphim
Grammar|2|What is the plural of "cherub" (angel)?|Cherubim
Grammar|2|What is the plural of "corpus"?|Corpora
Grammar|2|What is the plural of "genus"?|Genera
Grammar|2|What is the plural of "opus"?|Opera
Grammar|2|What is the plural of "hippopotamus"?|Hippopotamuses (or hippopotami)
Grammar|2|What is the plural of "moose"?|Moose
Grammar|2|What is the plural of "aircraft"?|Aircraft
Grammar|2|What is the plural of "wolf"?|Wolves
Grammar|2|What is the plural of "leaf"?|Leaves
Grammar|2|What is the plural of "knife"?|Knives
Grammar|2|What is the past tense of "to fly"?|Flew
Grammar|2|What is the past tense of "to seek"?|Sought
Grammar|2|What is the past tense of "to lie" (recline)?|Lay
Grammar|2|What is the past tense of "to weave"?|Wove
Grammar|2|What is the past tense of "to slay"?|Slew
Grammar|2|What is the past tense of "to forsake"?|Forsook
Grammar|2|What is the past tense of "to stride"?|Strode
Grammar|2|What is the past tense of "to cling"?|Clung
Grammar|2|What is the past tense of "to wring"?|Wrung
Grammar|2|What is the past tense of "to tread"?|Trod
Grammar|2|What is the past tense of "to bid" (in an auction)?|Bid
Grammar|2|What is the past tense of "to strive"?|Strove
Grammar|2|What is the past tense of "to slink"?|Slunk
Grammar|2|What is the past tense of "to smite"?|Smote
Grammar|2|What is the past tense of "to bear"?|Bore
Grammar|2|What is the past participle of "to bear" (carry)?|Borne
Grammar|2|What is the past participle of "to stride"?|Stridden
Grammar|2|What is the past participle of "to write"?|Written
Grammar|2|What is the past participle of "to forsake"?|Forsaken
Grammar|2|What is the past participle of "to drink"?|Drunk
Grammar|2|What is the past participle of "to sing"?|Sung
Grammar|2|What is the past participle of "to ring"?|Rung
Grammar|2|What is the past participle of "to go"?|Gone
Grammar|2|What is the past participle of "to shake"?|Shaken
""", 4)
for sub, d, q, a in facts:
    b.add(sub, int(d), q, a)

abbr = table("""
ASAP|As soon as possible|1
BBC|British Broadcasting Corporation|1
NHS|National Health Service|1
NASA|National Aeronautics and Space Administration|2
FBI|Federal Bureau of Investigation|1
CIA|Central Intelligence Agency|1
UNESCO|United Nations Educational, Scientific and Cultural Organization|3
UNICEF|United Nations International Children's Emergency Fund (original name)|3
NATO|North Atlantic Treaty Organization|2
OPEC|Organization of the Petroleum Exporting Countries|3
WHO (health)|World Health Organization|1
RSPCA|Royal Society for the Prevention of Cruelty to Animals|2
NSPCC|National Society for the Prevention of Cruelty to Children|2
RNLI|Royal National Lifeboat Institution|2
RAF|Royal Air Force|1
MI5|Military Intelligence, Section 5|3
GCHQ|Government Communications Headquarters|3
HMRC|His Majesty's Revenue and Customs|2
DVLA|Driver and Vehicle Licensing Agency|3
MOT|Ministry of Transport (test)|3
VAT|Value Added Tax|2
GDP|Gross Domestic Product|2
PIN|Personal Identification Number|1
ATM|Automated Teller Machine|2
DIY|Do It Yourself|1
RIP|Rest in peace|1
FAQ|Frequently Asked Questions|1
GMT|Greenwich Mean Time|2
BST|British Summer Time|2
UTC|Coordinated Universal Time|3
AWOL|Absent Without Leave|2
SWAT|Special Weapons and Tactics|3
SCUBA|Self-Contained Underwater Breathing Apparatus|3
LASER|Light Amplification by Stimulated Emission of Radiation|3
RADAR|Radio Detection and Ranging|3
SONAR|Sound Navigation and Ranging|3
LED|Light-Emitting Diode|2
LCD|Liquid Crystal Display|2
CD|Compact Disc|1
DVD|Digital Versatile Disc|2
USB|Universal Serial Bus|2
URL|Uniform Resource Locator|3
HTML|HyperText Markup Language|2
WWW|World Wide Web|1
GPS|Global Positioning System|1
CPU|Central Processing Unit|2
RAM|Random Access Memory|2
ROM|Read-Only Memory|2
PDF|Portable Document Format|2
JPEG|Joint Photographic Experts Group|3
GIF|Graphics Interchange Format|3
SMS|Short Message Service|2
Wi-Fi|A trademark, not an abbreviation (often wrongly said to mean "wireless fidelity")|9
AI|Artificial Intelligence|1
VR|Virtual Reality|1
DNA|Deoxyribonucleic Acid|2
RNA|Ribonucleic Acid|3
MRI|Magnetic Resonance Imaging|2
CPR|Cardiopulmonary Resuscitation|2
ICU|Intensive Care Unit|2
A&E|Accident and Emergency|1
GP|General Practitioner|1
BMI|Body Mass Index|2
IQ|Intelligence Quotient|1
AD|Anno Domini|2
BC|Before Christ|1
BCE|Before Common Era|2
PM (time)|Post meridiem|2
AM (time)|Ante meridiem|2
PS|Postscript|1
NB|Nota bene|2
etc.|Et cetera|1
e.g.|Exempli gratia|2
i.e.|Id est|2
RSVP|Répondez s'il vous plaît|1
QED|Quod erat demonstrandum|3
CV|Curriculum vitae|1
MBE|Member of the Order of the British Empire|2
OBE|Officer of the Order of the British Empire|2
CBE|Commander of the Order of the British Empire|3
KBE|Knight Commander of the Order of the British Empire|3
VC (medal)|Victoria Cross|2
MP|Member of Parliament|1
PM (politics)|Prime Minister|1
EU|European Union|1
UN|United Nations|1
UK|United Kingdom|1
USA|United States of America|1
UAE|United Arab Emirates|1
USSR|Union of Soviet Socialist Republics|2
FIFA|Fédération Internationale de Football Association|2
UEFA|Union of European Football Associations|2
IOC|International Olympic Committee|2
NFL|National Football League|1
NBA|National Basketball Association|1
MLB|Major League Baseball|1
NHL|National Hockey League|2
WWF (charity)|World Wide Fund for Nature|2
NGO|Non-Governmental Organisation|2
PTO|Please turn over|1
TBC|To be confirmed|1
ETA|Estimated time of arrival|1
POW|Prisoner of war|2
UFO|Unidentified Flying Object|1
VIP|Very Important Person|1
OAP|Old-Age Pensioner|2
PhD|Doctor of Philosophy|2
MBA|Master of Business Administration|2
BA|Bachelor of Arts|1
BSc|Bachelor of Science|1
MA|Master of Arts|1
GCSE|General Certificate of Secondary Education|2
SATs|Standard Assessment Tests (UK)|3
UCAS|Universities and Colleges Admissions Service|3
OFSTED|Office for Standards in Education|3
CEO|Chief Executive Officer|1
HR|Human Resources|1
IPO|Initial Public Offering|3
APR|Annual Percentage Rate|3
ISA|Individual Savings Account|3
FTSE|Financial Times Stock Exchange|3
NASDAQ|National Association of Securities Dealers Automated Quotations|4
AGM|Annual General Meeting|2
PLC|Public Limited Company|2
Ltd|Limited|1
HGV|Heavy Goods Vehicle|2
SUV|Sport Utility Vehicle|2
MPH|Miles per hour|1
RPM|Revolutions per minute|2
AC (electricity)|Alternating current|2
DC (electricity)|Direct current|2
""", 3)
for ab, full, d in abbr:
    if d == "9":
        continue
    a = ab
    ctx = ""
    if "(" in ab:
        a = ab[:ab.index("(")].strip()
        ctx = {"(health)": " (the UN health body)", "(time)": " (in telling the time)", "(politics)": " (in politics)", "(charity)": " (the conservation charity)", "(medal)": " (the military medal)", "(electricity)": " (in electricity)"}[ab[ab.index("("):]]
    b.add("Abbreviations", int(d), f"What does the abbreviation '{a}'{ctx} stand for?", full)

b.write()
