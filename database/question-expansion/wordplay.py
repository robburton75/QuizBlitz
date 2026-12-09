import json, random, re
from collections import Counter
from qlib import Bank, table

b = Bank("wordplay_expansion.csv", "Wordplay")
rng = random.Random(20261209)

def scramble(word):
    letters = list(word.upper())
    for _ in range(50):
        rng.shuffle(letters)
        s = "".join(letters)
        # must differ from the word and not start with the same 2 letters
        if s != word.upper() and s[:2] != word.upper()[:2] and s[::-1] != word.upper():
            return s
    return "".join(letters)

def unique_by_letters(words):
    c = Counter("".join(sorted(w.upper())) for w in words)
    return [w for w in words if c["".join(sorted(w.upper()))] == 1]

d = json.load(open("data/annexare_countries.json"))
SOVEREIGN_SKIP = {"AI", "TW", "AC", "AQ", "AS", "AW", "AX", "BL", "BM", "BQ", "BV", "CC", "CK", "CW", "CX", "EH", "FK", "FO", "GF", "GG", "GI", "GL", "GP", "GS", "GU", "HK", "HM", "IM", "IO", "JE", "KY", "MF", "MO", "MP", "MQ", "MS", "NC", "NF", "NU", "PF", "PM", "PN", "PR", "RE", "SH", "SJ", "SX", "TA", "TC", "TF", "TK", "UM", "VG", "VI", "WF", "XK", "YT", "PS", "VA"}
countries, capitals = [], []
for code, c in d.items():
    if code in SOVEREIGN_SKIP:
        continue
    n = c["name"]
    if re.fullmatch(r"[A-Za-z]+", n) and 4 <= len(n) <= 11:
        countries.append(n)
    cap = c.get("capital", "")
    if cap not in ("Lobamba", "Yaren") and cap and re.fullmatch(r"[A-Za-z]+", cap) and 4 <= len(cap) <= 11:
        capitals.append(cap)

for n in unique_by_letters(sorted(set(countries))):
    diff = 1 if len(n) <= 5 else (2 if len(n) <= 7 else 3)
    b.add("Anagrams", diff, f"Which country is an anagram of {scramble(n)}?", n)
for n in unique_by_letters(sorted(set(capitals))):
    diff = 2 if len(n) <= 6 else 3
    b.add("Anagrams", diff, f"Which capital city is an anagram of {scramble(n)}?", n)

animals = """aardvark albatross alligator alpaca anteater antelope armadillo baboon badger beaver buffalo butterfly camel canary caribou cheetah chicken chimpanzee chipmunk cobra cougar coyote crocodile dolphin donkey dragonfly eagle elephant falcon ferret flamingo giraffe goldfish gorilla grasshopper hamster hedgehog heron hippopotamus hyena iguana jackal jaguar jellyfish kangaroo koala ladybird leopard lizard lobster meerkat mongoose monkey moose octopus ostrich otter panda panther parrot peacock pelican penguin pheasant piranha platypus porcupine puffin python rabbit raccoon rattlesnake reindeer rhinoceros salmon scorpion seahorse shark skunk sloth snail spider squirrel starfish stingray swallow tarantula tiger tortoise toucan turkey turtle vulture walrus weasel whale wolverine woodpecker zebra""".split()
for n in unique_by_letters(animals):
    diff = 1 if len(n) <= 6 else (2 if len(n) <= 9 else 3)
    b.add("Anagrams", diff, f"Which animal is an anagram of {scramble(n)}?", n.capitalize())

foods = """apricot artichoke asparagus aubergine avocado banana beetroot blackberry blueberry broccoli cabbage carrot cauliflower celery cherry chestnut coconut courgette cranberry cucumber damson grapefruit gooseberry kiwi leek lettuce mango nectarine onion orange papaya parsnip peach pineapple pistachio plum pomegranate potato pumpkin radish raspberry rhubarb satsuma spinach strawberry sweetcorn tangerine tomato turnip walnut watercress watermelon""".split()
for n in unique_by_letters(foods):
    diff = 1 if len(n) <= 6 else (2 if len(n) <= 9 else 3)
    b.add("Anagrams", diff, f"Which fruit, vegetable or nut is an anagram of {scramble(n)}?", n.capitalize())

sports = """archery athletics badminton baseball basketball bowling boxing canoeing cricket croquet curling cycling darts diving fencing football golf gymnastics handball hockey hurling javelin judo karate lacrosse netball polo rowing rugby sailing skiing snooker softball squash surfing swimming taekwondo tennis triathlon volleyball wrestling""".split()
for n in unique_by_letters(sports):
    diff = 1 if len(n) <= 6 else 2
    b.add("Anagrams", diff, f"Which sport is an anagram of {scramble(n)}?", n.capitalize())

instruments = """accordion bagpipes banjo bassoon cello clarinet cymbals drums flute glockenspiel guitar harmonica harp harpsichord keyboard mandolin oboe organ piano piccolo saxophone sitar tambourine timpani triangle trombone trumpet tuba ukulele viola violin xylophone""".split()
for n in unique_by_letters(instruments):
    diff = 1 if len(n) <= 5 else 2
    b.add("Anagrams", diff, f"Which musical instrument is an anagram of {scramble(n)}?", n.capitalize())

colours = """amber aquamarine azure beige burgundy charcoal chartreuse cobalt crimson cyan emerald fuchsia indigo ivory jade khaki lavender lilac magenta maroon mauve navy ochre orange purple scarlet sepia silver teal turquoise vermilion violet yellow""".split()
for n in unique_by_letters(colours):
    diff = 1 if len(n) <= 5 else 2
    b.add("Anagrams", diff, f"Which colour is an anagram of {scramble(n)}?", n.capitalize())

VOW = set("AEIOU")
def no_vowels(s):
    return "".join(ch for ch in s.upper() if ch not in VOW and ch.isalpha())
mv_caps = [c for c in sorted(set(capitals)) if len(no_vowels(c)) >= 3]
cons = Counter(no_vowels(c) for c in mv_caps)
for c in mv_caps:
    if cons[no_vowels(c)] == 1:
        b.add("Missing Vowels", 2 if len(c) <= 6 else 3, f"Which capital city is this with its vowels removed: {no_vowels(c)}?", c)
mv_c = [c for c in sorted(set(countries)) if len(no_vowels(c)) >= 3]
cons = Counter(no_vowels(c) for c in mv_c)
for c in mv_c:
    if cons[no_vowels(c)] == 1:
        b.add("Missing Vowels", 2, f"Which country is this with its vowels removed: {no_vowels(c)}?", c)

slang = table("""
apples and pears|Stairs|1
dog and bone|Phone|1
trouble and strife|Wife|1
plates of meat|Feet|2
loaf of bread|Head|1
butcher's hook|Look|2
whistle and flute|Suit|2
Adam and Eve|Believe|1
Hampstead Heath|Teeth|2
mince pies|Eyes|1
north and south|Mouth|2
boat race|Face|2
barnet fair|Hair|2
raspberry tart|Fart|2
Brahms and Liszt|Pissed (drunk)|3
porky pies|Lies|1
Rosie Lee|Tea|1
syrup of figs|Wig|2
tea leaf|Thief|2
bread and honey|Money|2
Chalk Farm|Arm|3
Hank Marvin|Starving|3
Ruby Murray|Curry|3
Britney Spears|Beers|3
Gregory Peck|Neck|3
jam jar|Car|2
pork pie — dup|-|9
frog and toad|Road|2
Scooby Doo|Clue|3
Pete Tong|Wrong|2
Barney Rubble|Trouble|3
Jack Jones|Alone (own)|3
Khyber Pass|Arse|3
dicky bird|Word|2
daisy roots|Boots|3
skin and blister|Sister|3
bees and honey|Money|3
Uncle Ned|Bed|3
Lady Godiva|Fiver|3
Captain Kirk|Work|3
""", 3)
for s, m, d in slang:
    if d == "9":
        continue
    b.add("Rhyming Slang", int(d), f"In Cockney rhyming slang, what does '{s}' mean?", m)

# Word that goes after each of three words: hand-checked
link = table("""
BUTTER, DRAGON, FIRE|FLY|2
FOOT, BASKET, SNOW|BALL|1
SUN, MOON, STAR|LIGHT|1
RAIN, ELBOW, BOW|-|9
HAIR, PAINT, TOOTH|BRUSH|1
BED, BATH, SHOW|ROOM|2
CUP, CLIP, SKATE|BOARD|2
FIRE, BOOK, PIGEON|-|9
WATER, EARTH, HEART|-|9
BIRTH, HOLI, TO|DAY|2
SNOW, SUN, BACK|-|9
GOLD, STAR, JELLY|FISH|1
BLACK, BLUE, STRAW|BERRY|1
HOME, HOUSE, PAPER|WORK|2
TEA, CHERRY, POT|-|9
HAND, FOOT, BASE|BALL|2
SEA, WATER, LAND|-|9
SAND, SNOW, FOOT|-|9
ARM, HIGH, WHEEL|CHAIR|2
CHOP, LIP, YARD|STICK|2
EAR, FINGER, TOE|-|9
GRAND, STEP, GOD|FATHER (or MOTHER)|9
HEAD, FLASH, MOON|LIGHT|2
DUST, BIN, BEDPAN|-|9
NEWS, WALL, TOILET|PAPER|2
PASS, KEY, CROSS|WORD|2
NOTE, TEXT, SKETCH|BOOK|2
SUN, EAR, BIRTH|-|9
WATER, LAND, SEA|-|9
WIND, SHOP, SHOW|-|9
PAN, CUP, FRUIT|CAKE|2
TOOTH, PASS, POSTAL|-|9
GREEN, LIGHT, WARE|HOUSE|2
EYE, BACK, WHISKER|-|9
AIR, SEA, PASS|PORT|2
MOTOR, BI, TRI|CYCLE|2
BOOK, BAND, STORE|-|9
GRASS, SNOW, DIVING|-|9
WIND, SCARE, OUT|-|9
BLUE, YELLOW, BUTTER|-|9
FIRE, CAR, TRAIN|-|9
SAFE, STAND, BELL|-|9
OVER, UNDER, ROUND|-|9
COUNTER, TIME, CLOCK|-|9
""", 3)
for words, ans, d in link:
    if d == "9" or ans == "-":
        continue
    b.add("Word Links", int(d), f"Which word can follow each of these to make new words: {words}?", ans.capitalize())

before = table("""
BOX, MAN, CARD|POST|2
CAKE, PAN, BURN|-|9
BALL, BAG, PRINT|FOOT|2
SHINE, FLOWER, GLASSES|SUN|1
PORT, PLANE, LINE|AIR|2
BOW, COAT, DROP|RAIN|1
FLAKE, MAN, BALL|SNOW|1
BOARD, BOOK, BALL|-|9
CAKE, LAND, BREAD|-|9
FLY, CUP, MILK|BUTTER|2
SHELL, FOOD, SIDE|SEA|1
BERRY, FISH, LIGHT|-|9
CROSS, SHAPE, WORK|-|9
BURN, STROKE, DIAL|SUN|3
SIDE, STAGE, BONE|BACK|3
NAIL, TIP, PRINT|FINGER|1
BRUSH, PASTE, PICK|TOOTH|1
CUT, DRESSER, BRUSH|HAIR|1
WORK, HOUSE, BOUND|-|9
CAP, FALL, HOLE|-|9
LIGHT, LINE, QUARTERS|HEAD|3
KEEPER, HOUSE, WIFE|-|9
CASE, MARK, WORM|BOOK|2
WAY, BAG, PIPE|-|9
WOOD, BALL, NUT|-|9
CORN, BREAD, FLOWER|-|9
FALL, MELON, PROOF|WATER|2
PLACE, WORK, FLY|FIRE|2
TAIL, PIT, PIECE|COCK|9
CHAIR, CHAIN, DRESS|-|9
HOUSE, HOLD, WORK|HOUSE|9
LOCK, LIGHT, HORSE|-|9
BIRD, SHIP, SMITH|-|9
""", 3)
for words, ans, d in before:
    if d == "9" or ans == "-":
        continue
    b.add("Word Links", int(d), f"Which word can go before each of these to make new words: {words}?", ans.capitalize())

hidden = table("""
Words|1|What word do you get when you spell "stressed" backwards?|Desserts
Words|1|What word do you get when you spell "diaper" backwards?|Repaid
Words|1|What word do you get when you spell "drawer" backwards?|Reward
Words|1|What word do you get when you spell "evil" backwards?|Live
Words|1|What word do you get when you spell "star" backwards?|Rats
Words|1|What word do you get when you spell "parts" backwards?|Strap
Words|1|What word do you get when you spell "deliver" backwards?|Reviled
Words|1|What word do you get when you spell "stop" backwards?|Pots
Words|1|What word do you get when you spell "devil" backwards?|Lived
Words|1|What word do you get when you spell "straw" backwards?|Warts
Words|1|What word do you get when you spell "regal" backwards?|Lager
Words|1|What word do you get when you spell "flow" backwards?|Wolf
Words|1|What word do you get when you spell "gateman" backwards?|Nametag
Words|1|What word do you get when you spell "doom" backwards?|Mood
Words|1|What word do you get when you spell "spoons" backwards?|Snoops
Words|2|Which palindromic word means a midday meal time — skip|-
Words|2|What palindromic word is a radar-like detection system using sound?|Sonar? — skip
Words|2|What palindromic word is a small boat paddled by one person?|Kayak
Words|2|What palindromic word is a Hindu teacher or female relative? — skip|-
Words|2|What palindromic word describes a mother?|Mum (or Mom)
Words|2|What palindromic word is a model of a car race — skip|-
Words|2|What palindromic word is a device that detects aircraft using radio waves?|Radar
Words|2|What palindromic word means a person's life-sustaining spirit — skip|-
Words|2|What palindromic word is a midday time?|Noon
Words|2|What palindromic word is a citizen's public duty — skip|-
Words|2|What palindromic word means "a jolly good chap" in Hebrew? — skip|-
Words|2|What palindromic word is an actual written record of a deed (also a bird)?|-
Words|2|What palindromic word means to brag, also means "puffed up" — skip|-
Words|2|What palindromic word refers to a female sheep?|Ewe
Words|2|What palindromic word refers to a baby's sister — skip|-
Words|2|What palindromic word describes something that rotates — skip|-
Words|2|What palindromic word means to make a paper copy of a person's look — skip|-
Words|2|What palindromic phrase is Napoleon supposed to have said about Elba?|Able was I ere I saw Elba
Words|2|What palindromic phrase describes "a man, a plan, a canal"?|Panama
Words|2|What is the longest single-word palindrome in the Oxford English Dictionary?|Tattarrattat
Words|2|Which author coined the palindrome "tattarrattat" in Ulysses?|James Joyce
Words|2|What is the longest word that can be typed using only the top row of a QWERTY keyboard, commonly cited?|Typewriter
Words|2|What is the only English word commonly cited as containing all five vowels in order once each, beginning with "f"?|Facetious
Words|2|What common English word contains all five vowels in alphabetical order, beginning with "a"?|Abstemious
Words|2|What is the shortest English word containing all five vowels, commonly cited?|Eunoia
Words|2|What is the longest word in a mainstream English dictionary, a lung disease?|Pneumonoultramicroscopicsilicovolcanoconiosis
Words|2|What is the famous long word from Mary Poppins?|Supercalifragilisticexpialidocious
Words|2|What 28-letter word means opposition to the disestablishment of the Church of England?|Antidisestablishmentarianism
Words|2|What is the name for a word that is its own opposite, like "sanction"?|Contronym
Words|2|What famous pangram begins "The quick brown fox..."?|The quick brown fox jumps over the lazy dog
Words|2|What word is formed from "breakfast" and "lunch"?|Brunch
Words|2|What word is formed from "smoke" and "fog"?|Smog
Words|2|What word is formed from "motor" and "hotel"?|Motel
Words|2|What word is formed from "spoon" and "fork"?|Spork
Words|2|What word is formed from "camera" and "recorder"?|Camcorder
Words|2|What word is formed from "web" and "log"?|Blog
Words|2|What word is formed from "emotion" and "icon"?|Emoticon
Words|2|What word is formed from "information" and "commercial"?|Infomercial
Words|2|What word is formed from "situation" and "comedy"?|Sitcom
Words|2|What word is formed from "television" and "marathon"?|Telethon
Words|2|What word is formed from "Oxford" and "Cambridge"?|Oxbridge
Words|2|What word is formed from "Britain" and "exit"?|Brexit
Words|2|What word is formed from "glamour" and "camping"?|Glamping
Words|2|What word is formed from "stay" and "vacation"?|Staycation
Words|2|What word is formed from "chuckle" and "snort", coined by Lewis Carroll?|Chortle
Words|2|What word is formed from "squirm" and "wriggle"?|Squiggle
Words|2|What word is formed from "binary" and "digit"?|Bit
Words|2|What word is formed from "modulator" and "demodulator"?|Modem
Words|2|What word is formed from "picture" and "element"?|Pixel
Words|2|What word is formed from "frumious" — skip|-
Words|2|What word is formed from "electronic" and "mail"?|Email
Words|2|What word is formed from "Spanish" and "English"?|Spanglish
Words|2|What word is formed from "hungry" and "angry"?|Hangry
Words|2|What word is formed from "friend" and "enemy"?|Frenemy
Words|2|What word is formed from "bromance" — skip|-
Words|2|What word is formed from "labrador" and "poodle"?|Labradoodle
Words|2|What word is formed from "lion" and "tiger" for a hybrid big cat?|Liger
Words|2|What word is formed from "zebra" and "donkey"?|Zonkey
Words|2|What word is formed from "cockerel" and "poodle"? — skip|-
""", 4)
for sub, d, q, a in hidden:
    if a == "-" or "skip" in q or "skip" in a:
        continue
    b.add(sub, int(d), q, a)

b.write()
