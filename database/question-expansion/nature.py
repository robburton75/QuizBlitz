from qlib import Bank, table

b = Bank("natural_world_expansion.csv", "Natural World")

young = table("""
kangaroo|joey|1
swan|cygnet|2
goose|gosling|2
owl|owlet|2
hare|leveret|3
eel|elver|3
fox|kit (cub)|3
hedgehog|hoglet|3
deer|fawn|1
horse|foal|1
cow|calf|1
goat|kid|1
sheep|lamb|1
pig|piglet|1
frog|tadpole|1
cat|kitten|1
dog|puppy|1
bear|cub|1
lion|cub|1
seal|pup|2
whale|calf|2
elephant|calf|2
eagle|eaglet|2
duck|duckling|1
turkey|poult|3
pigeon|squab|3
ferret|kit|3
beaver|kit|3
rabbit|kit (kitten)|3
salmon|fry (parr, smolt)|4
oyster|spat|4
platypus|puggle|4
echidna|puggle|4
koala|joey|2
wombat|joey|3
cockroach|nymph|4
butterfly|caterpillar (larva)|2
mosquito|wriggler (larva)|4
falcon|eyas|4
donkey|foal|2
zebra|foal|2
giraffe|calf|2
hippopotamus|calf|2
rhinoceros|calf|2
camel|calf|2
llama|cria|4
alpaca|cria|4
badger|cub|2
otter|pup (whelp)|3
skunk|kit|4
rat|pup|3
mouse|pup (pinkie)|3
shark|pup|3
spider|spiderling|3
cod|codling|4
fish|fry|2
hawk|eyas|4
""", 3)
for a, y, d in young:
    b.add("Baby Animals", int(d), f"What is a baby {a} called?", y)

groups = table("""
crows|murder|2
owls|parliament|2
lions|pride|1
fish|school (shoal)|1
wolves|pack|1
geese (on the ground)|gaggle|2
geese (in flight)|skein|3
flamingos|flamboyance|3
crows (in literature)|murder|9
ravens|unkindness|4
starlings|murmuration|3
larks|exaltation|4
hedgehogs|array|4
rhinoceroses|crash|3
hippopotamuses|bloat|4
giraffes|tower|3
zebras|dazzle (zeal)|3
jellyfish|smack|3
kangaroos|mob|3
cats|clowder|3
kittens|kindle (litter)|4
ferrets|business|4
badgers|cete|4
bees|swarm (hive)|1
ants|colony|1
cattle|herd|1
sheep|flock|1
whales|pod|2
dolphins|pod|2
apes|shrewdness|4
baboons|troop|3
monkeys|troop|2
lapwings|deceit|4
peacocks|ostentation (muster)|4
jays|party|4
toads|knot|4
frogs|army|3
rattlesnakes|rhumba|4
bats|colony (cloud)|3
penguins|colony (waddle on land)|3
leopards|leap|3
tigers|streak (ambush)|4
cheetahs|coalition|4
hyenas|cackle|3
foxes|skulk (leash)|4
moles|labour|4
squirrels|scurry (dray)|4
porcupines|prickle|4
camels|caravan|3
elephants|herd (parade)|2
gorillas|band (troop)|3
owls (alternative)|stare|9
swans (in flight)|wedge|4
swans (on water)|bevy|4
herring|shoal (army)|4
butterflies|kaleidoscope (flutter)|3
pheasants|nye (bouquet)|4
partridges|covey|4
goldfinches|charm|3
nightingales|watch|4
eagles|convocation|4
vultures (feeding)|wake|4
vultures (in flight)|kettle|4
hawks|cast (kettle)|4
""", 3)
for a, g, d in groups:
    if d == "9":
        continue
    b.add("Collective Nouns", int(d), f"What is the collective noun for a group of {a}?", g)

classes = table("""
whale|mammal
dolphin|mammal
bat|mammal
platypus|mammal
penguin|bird
ostrich|bird
kiwi|bird
emu|bird
crocodile|reptile
alligator|reptile
tortoise|reptile
turtle|reptile
snake|reptile
lizard|reptile
chameleon|reptile
gecko|reptile
iguana|reptile
komodo dragon|reptile
tuatara|reptile
frog|amphibian
toad|amphibian
salamander|amphibian
newt|amphibian
axolotl|amphibian
caecilian|amphibian
shark|fish
seahorse|fish
eel|fish
manta ray|fish
lungfish|fish
mudskipper|fish
coelacanth|fish
spider|arachnid
scorpion|arachnid
tick|arachnid
mite|arachnid
crab|crustacean
lobster|crustacean
shrimp|crustacean
barnacle|crustacean
woodlouse|crustacean
krill|crustacean
octopus|mollusc
squid|mollusc
snail|mollusc
slug|mollusc
oyster|mollusc
cuttlefish|mollusc
nautilus|mollusc
starfish|echinoderm
sea urchin|echinoderm
sea cucumber|echinoderm
jellyfish|cnidarian
coral|cnidarian
sea anemone|cnidarian
beetle|insect
butterfly|insect
dragonfly|insect
ant|insect
termite|insect
cockroach|insect
grasshopper|insect
earthworm|annelid
leech|annelid
centipede|myriapod (chilopod)
millipede|myriapod (diplopod)
pangolin|mammal
aardvark|mammal
manatee|mammal
dugong|mammal
seal|mammal
walrus|mammal
echidna|mammal
sloth|mammal
armadillo|mammal
hyrax|mammal
""", 2)
easy = {"whale", "dolphin", "bat", "penguin", "frog", "shark", "spider", "snake", "crocodile", "octopus", "beetle", "butterfly", "ostrich", "turtle"}
for a, c in classes:
    d = 1 if a in easy else 2 if c in ("mammal", "bird", "reptile", "amphibian", "fish", "insect") else 3
    art = "an" if a[0] in "aeiou" else "a"
    if c == "mammal" and a in ("whale", "dolphin", "bat", "platypus", "manatee", "dugong", "seal", "walrus", "echidna", "pangolin"):
        trap = True
    else:
        trap = a in ("seahorse", "starfish", "jellyfish", "spider", "scorpion", "axolotl", "koala", "eel", "manta ray", "woodlouse", "slug")
    nice = {"mollusc": "Mollusc", "echinoderm": "Echinoderm", "cnidarian": "Cnidarian", "annelid": "Annelid (segmented worm)"}
    b.add("Animal Classification", d, f"What type of animal is {art} {a}: mammal, bird, reptile, amphibian, fish or other?" if c in ("mammal", "bird", "reptile", "amphibian", "fish") else f"To which animal group does the {a} belong?", nice.get(c, c.capitalize()), trap=trap)

sci = table("""
Homo sapiens|Humans|1
Canis lupus familiaris|Domestic dog|2
Felis catus|Domestic cat|2
Panthera leo|Lion|2
Panthera tigris|Tiger|2
Panthera pardus|Leopard|3
Panthera onca|Jaguar|3
Acinonyx jubatus|Cheetah|3
Ursus arctos|Brown bear|3
Ursus maritimus|Polar bear|3
Ailuropoda melanoleuca|Giant panda|3
Canis lupus|Grey wolf|2
Vulpes vulpes|Red fox|3
Equus caballus|Horse|3
Bos taurus|Cattle|3
Ovis aries|Sheep|3
Sus scrofa|Wild boar (pig)|3
Loxodonta africana|African bush elephant|3
Elephas maximus|Asian elephant|3
Giraffa camelopardalis|Giraffe|3
Hippopotamus amphibius|Hippopotamus|3
Gorilla gorilla|Western gorilla|3
Pan troglodytes|Chimpanzee|3
Pongo pygmaeus|Bornean orangutan|4
Balaenoptera musculus|Blue whale|3
Orcinus orca|Orca (killer whale)|3
Tursiops truncatus|Common bottlenose dolphin|4
Carcharodon carcharias|Great white shark|3
Rhincodon typus|Whale shark|4
Tyrannosaurus rex|T. rex (dinosaur)|1
Crocodylus niloticus|Nile crocodile|3
Alligator mississippiensis|American alligator|3
Python regius|Ball python (royal python)|4
Varanus komodoensis|Komodo dragon|3
Chelonia mydas|Green sea turtle|4
Aptenodytes forsteri|Emperor penguin|4
Struthio camelus|Common ostrich|3
Haliaeetus leucocephalus|Bald eagle|3
Aquila chrysaetos|Golden eagle|3
Falco peregrinus|Peregrine falcon|3
Turdus merula|Common blackbird|4
Erithacus rubecula|European robin|3
Passer domesticus|House sparrow|3
Corvus corax|Common raven|4
Pica pica|Eurasian magpie|4
Bubo bubo|Eurasian eagle-owl|4
Apis mellifera|Western honey bee|3
Danaus plexippus|Monarch butterfly|4
Musca domestica|Housefly|3
Drosophila melanogaster|Common fruit fly|3
Lumbricus terrestris|Common earthworm|4
Octopus vulgaris|Common octopus|3
Escherichia coli|E. coli (a bacterium)|3
Ornithorhynchus anatinus|Platypus|4
Phascolarctos cinereus|Koala|4
Sarcophilus harrisii|Tasmanian devil|4
Gulo gulo|Wolverine|4
Lynx lynx|Eurasian lynx|3
Meles meles|European badger|4
Erinaceus europaeus|European hedgehog|4
Sciurus vulgaris|Red squirrel|4
Sciurus carolinensis|Eastern grey squirrel|4
Lutra lutra|Eurasian otter|4
Castor fiber|Eurasian beaver|4
Cervus elaphus|Red deer|4
Alces alces|Moose (elk)|4
Rangifer tarandus|Reindeer (caribou)|4
Bison bison|American bison|3
Mus musculus|House mouse|3
Rattus norvegicus|Brown rat|3
Oryctolagus cuniculus|European rabbit|4
Quercus robur|English oak|3
Fagus sylvatica|European beech|4
Betula pendula|Silver birch|4
Sequoiadendron giganteum|Giant sequoia|4
Helianthus annuus|Sunflower|3
Rosa canina|Dog rose|4
Bellis perennis|Daisy|4
Taraxacum officinale|Dandelion|4
Solanum lycopersicum|Tomato|3
Solanum tuberosum|Potato|3
Malus domestica|Apple|3
Zea mays|Maize (corn)|3
Oryza sativa|Rice|3
Triticum aestivum|Bread wheat|3
Coffea arabica|Arabica coffee|3
Theobroma cacao|Cacao (cocoa tree)|3
Camellia sinensis|Tea plant|3
Vitis vinifera|Grapevine|3
Olea europaea|Olive|3
Allium sativum|Garlic|3
Allium cepa|Onion|3
Daucus carota|Carrot|3
Musa acuminata|Banana|4
Citrus limon|Lemon|3
Ficus carica|Fig|4
Mentha spicata|Spearmint|4
Lavandula angustifolia|English lavender|4
Digitalis purpurea|Foxglove|4
Atropa belladonna|Deadly nightshade|4
Urtica dioica|Stinging nettle|4
Hedera helix|Common ivy|4
Ilex aquifolium|Holly|4
Viscum album|European mistletoe|4
Dionaea muscipula|Venus flytrap|3
""", 3)
for name, common, d in sci:
    b.add("Scientific Names", int(d), f"What is the common name of the species {name}?" if name != "Bambusoideae" else "Which plant group has the scientific subfamily name Bambusoideae?", common)

dogs = table("""
Chihuahua|Mexico|1
Dachshund|Germany|1
Poodle|Germany (popularly France)|9
Dalmatian|Croatia|2
Great Dane|Germany|2
Labrador Retriever|Canada (Newfoundland), developed in the UK|9
Golden Retriever|Scotland|2
Border Collie|United Kingdom (Anglo-Scottish border)|2
Rough Collie|Scotland|3
Shetland Sheepdog|Scotland|2
Scottish Terrier|Scotland|1
West Highland White Terrier|Scotland|1
Cairn Terrier|Scotland|2
Skye Terrier|Scotland|3
Bearded Collie|Scotland|3
Yorkshire Terrier|England|1
Staffordshire Bull Terrier|England|2
Bulldog|England|1
English Springer Spaniel|England|2
Cocker Spaniel|England (originally Spain)|9
Beagle|England|2
Bull Terrier|England|2
Jack Russell Terrier|England|2
Airedale Terrier|England|2
Old English Sheepdog|England|1
Whippet|England|2
Greyhound|Ancient Egypt / Middle East (developed in Britain)|9
Cavalier King Charles Spaniel|England|2
English Pointer|England|3
Bedlington Terrier|England|3
Border Terrier|England/Scotland border|9
Welsh Corgi (Pembroke)|Wales|1
Welsh Terrier|Wales|2
Sealyham Terrier|Wales|3
Irish Wolfhound|Ireland|1
Irish Setter|Ireland|1
Kerry Blue Terrier|Ireland|3
Irish Water Spaniel|Ireland|3
German Shepherd|Germany|1
Rottweiler|Germany|2
Dobermann|Germany|2
Boxer|Germany|2
Schnauzer|Germany|2
Weimaraner|Germany|2
Pomeranian|Germany/Poland (Pomerania region)|9
Great Dane (Deutsche Dogge)|Germany|9
Saint Bernard|Switzerland|1
Bernese Mountain Dog|Switzerland|2
French Bulldog|France|1
Bichon Frise|France (Mediterranean origin)|9
Papillon|France/Belgium|9
Briard|France|3
Basset Hound|France|2
Dogue de Bordeaux|France|2
Pyrenean Mountain Dog|France|2
Belgian Malinois|Belgium|3
Brussels Griffon|Belgium|3
Schipperke|Belgium|4
Keeshond|Netherlands|3
Maltese|Malta (Mediterranean)|9
Italian Greyhound|Italy|2
Neapolitan Mastiff|Italy|2
Cane Corso|Italy|3
Bracco Italiano|Italy|4
Portuguese Water Dog|Portugal|2
Spanish Water Dog|Spain|3
Ibizan Hound|Spain|3
Pharaoh Hound|Malta|4
Shih Tzu|China (Tibet)|9
Pug|China|2
Pekingese|China|1
Chow Chow|China|2
Shar Pei|China|2
Lhasa Apso|Tibet|2
Tibetan Mastiff|Tibet|2
Tibetan Terrier|Tibet|3
Akita|Japan|1
Shiba Inu|Japan|1
Japanese Chin|Japan|3
Tosa|Japan|4
Jindo|South Korea|4
Afghan Hound|Afghanistan|1
Saluki|Middle East (Fertile Crescent)|9
Basenji|Central Africa (Congo)|3
Rhodesian Ridgeback|Southern Africa (Zimbabwe)|2
Boerboel|South Africa|3
Siberian Husky|Russia (Siberia)|1
Samoyed|Russia (Siberia)|2
Borzoi|Russia|2
Alaskan Malamute|United States (Alaska)|2
Boston Terrier|United States|2
Australian Shepherd|United States|3
Chesapeake Bay Retriever|United States|3
Newfoundland|Canada|1
Nova Scotia Duck Tolling Retriever|Canada|2
Australian Cattle Dog|Australia|2
Kelpie|Australia|3
Australian Silky Terrier|Australia|3
Xoloitzcuintli|Mexico|3
Puli|Hungary|3
Vizsla|Hungary|2
Komondor|Hungary|3
Dalmatian (Dalmatia region)|Croatia|9
Norwegian Elkhound|Norway|2
Finnish Spitz|Finland|2
Swedish Vallhund|Sweden|3
Leonberger|Germany|3
Bloodhound|Belgium (St Hubert) / England|9
Mastiff (English)|England|2
Bullmastiff|England|3
Affenpinscher|Germany|4
Havanese|Cuba|3
Chinese Crested|China (developed in Mexico/Africa?)|9
Löwchen|France/Germany|9
""", 3)
for breed, origin, d in dogs:
    if d == "9":
        continue
    b.add("Dog Breeds", int(d), f"In which country did the {breed} dog breed originate?", origin)

cats = table("""
Siamese|Thailand|1
Persian|Iran (Persia)|1
Maine Coon|United States|2
Sphynx|Canada|2
Bengal|United States|3
Ragdoll|United States|3
British Shorthair|United Kingdom|2
Scottish Fold|Scotland|2
Russian Blue|Russia|2
Abyssinian|Ethiopia (Abyssinia) region|9
Norwegian Forest Cat|Norway|2
Burmese|Myanmar (Burma)|2
Manx|Isle of Man|2
Turkish Van|Turkey|2
Turkish Angora|Turkey|2
Egyptian Mau|Egypt|2
Siberian|Russia|2
Birman|Myanmar (Burma)|3
Japanese Bobtail|Japan|2
Devon Rex|England|3
Cornish Rex|England|3
Korat|Thailand|4
Singapura|Singapore|3
Chartreux|France|4
American Curl|United States|4
Havana Brown|United Kingdom|4
""", 3)
for breed, origin, d in cats:
    if d == "9":
        continue
    b.add("Cat Breeds", int(d), f"Which country does the {breed} cat breed come from?" if breed != "Manx" else "Which island does the tailless Manx cat come from?", origin)

native = table("""
Kiwi|New Zealand|1
Kakapo|New Zealand|3
Tuatara|New Zealand|3
Kea|New Zealand|3
Platypus|Australia|1
Koala|Australia|1
Wombat|Australia|1
Kookaburra|Australia|2
Emu|Australia|1
Cassowary|Australia and New Guinea|3
Quokka|Australia|2
Tasmanian devil|Australia|1
Dingo|Australia|2
Lemur|Madagascar|1
Aye-aye|Madagascar|2
Fossa|Madagascar|3
Giant panda|China|1
Red panda|Himalayas and southwestern China|3
Komodo dragon|Indonesia|1
Orangutan|Borneo and Sumatra|2
Proboscis monkey|Borneo|3
Tarsier|Southeast Asia (Philippines, Borneo, Sulawesi)|4
Okapi|Democratic Republic of the Congo|3
Mountain gorilla|Central Africa (Virunga Mountains)|3
Bonobo|Democratic Republic of the Congo|3
Gelada|Ethiopia|4
Galápagos giant tortoise|Ecuador (Galápagos Islands)|2
Marine iguana|Ecuador (Galápagos Islands)|2
Sloth|Central and South America|1
Jaguar|The Americas|2
Capybara|South America|2
Llama|South America (Andes)|1
Alpaca|South America (Andes)|1
Vicuña|South America (Andes)|3
Andean condor|South America|2
Toucan|Central and South America|1
Axolotl|Mexico|2
Bald eagle|North America|1
American bison|North America|1
Raccoon|North America|1
Skunk|The Americas|2
Moose|Northern Hemisphere (North America and Eurasia)|9
Snow leopard|Central Asia|2
Bengal tiger|Indian subcontinent|1
Asiatic lion|India (Gir Forest)|3
Indian rhinoceros|India and Nepal|3
Saiga antelope|Central Asia|4
Polar bear|The Arctic|1
Arctic fox|The Arctic|1
Narwhal|The Arctic|2
Emperor penguin|Antarctica|1
Hippopotamus|Sub-Saharan Africa|1
Meerkat|Southern Africa|1
Springbok|Southern Africa|2
Wildebeest|East and Southern Africa|2
Chimpanzee|Africa|1
Ring-tailed lemur|Madagascar|1
""", 3)
for animal, place, d in native:
    if d == "9":
        continue
    b.add("Animal Habitats", int(d), f"Where in the world is the {animal.lower() if animal not in ('Galápagos giant tortoise', 'Tasmanian devil', 'Komodo dragon', 'American bison', 'Bengal tiger', 'Asiatic lion', 'Indian rhinoceros', 'Andean condor', 'Arctic fox', 'Emperor penguin') else animal} native to?" if animal not in ("Galápagos giant tortoise", "Marine iguana") else f"On which islands is the {animal.lower()} found?", place)

facts = table("""
Animal Facts|1|What is the largest animal ever known to have lived?|Blue whale
Animal Facts|1|What is the tallest animal in the world?|Giraffe
Animal Facts|1|What is the fastest land animal?|Cheetah
Animal Facts|1|What is the largest land animal?|African elephant
Animal Facts|1|What is the largest bird in the world?|Ostrich
Animal Facts|1|What is the smallest bird in the world?|Bee hummingbird
Animal Facts|1|Which bird is the fastest in a dive?|Peregrine falcon
Animal Facts|1|What is the largest species of shark?|Whale shark
Animal Facts|1|How many legs does a spider have?|Eight
Animal Facts|1|How many legs does an insect have?|Six
Animal Facts|1|How many hearts does an octopus have?|Three
Animal Facts|1|How many arms does an octopus have?|Eight
Animal Facts|1|What do pandas mainly eat?|Bamboo
Animal Facts|1|What do koalas mainly eat?|Eucalyptus leaves
Animal Facts|1|Which animal is known as the "ship of the desert"?|Camel
Animal Facts|1|Which animal is known as the "king of the jungle"?|Lion
Animal Facts|1|What is a female sheep called?|Ewe
Animal Facts|1|What is a male sheep called?|Ram
Animal Facts|1|What is a female horse called?|Mare
Animal Facts|1|What is a male horse called?|Stallion
Animal Facts|2|What is a female fox called?|Vixen
Animal Facts|2|What is a male duck called?|Drake
Animal Facts|2|What is a female deer called?|Doe (hind)
Animal Facts|2|What is a male deer called?|Stag (buck)
Animal Facts|2|What is a female pig called?|Sow
Animal Facts|2|What is a male pig called?|Boar
Animal Facts|2|What is a male goose called?|Gander
Animal Facts|2|What is a female swan called?|Pen
Animal Facts|2|What is a male swan called?|Cob
Animal Facts|2|What is a female donkey called?|Jenny
Animal Facts|2|What is a male donkey called?|Jack
Animal Facts|2|What is a male bee called?|Drone
Animal Facts|2|What is a male chicken called?|Rooster (cockerel)
Animal Facts|2|What is a female chicken called?|Hen
Animal Facts|2|What is a castrated male horse called?|Gelding
Animal Facts|2|What is a castrated male cow called?|Steer (bullock)
Animal Facts|2|What is a male cat called?|Tom
Animal Facts|2|What is a female cat called?|Queen
Animal Facts|2|What is a male ferret called?|Hob
Animal Facts|2|What is a female ferret called?|Jill
Animal Facts|2|What is a female rabbit called?|Doe
Animal Facts|2|What is a male rabbit called?|Buck
Animal Facts|3|What is a male badger called?|Boar
Animal Facts|3|What is a female badger called?|Sow
Animal Facts|3|What is a male hare called?|Jack
Animal Facts|3|What is a female hare called?|Jill (doe)
Animal Facts|3|What is a male turkey called?|Tom (gobbler)
Animal Facts|3|What is a female peafowl called?|Peahen
Animal Facts|3|What is a mule's parentage?|A male donkey and a female horse
Animal Facts|3|What is the offspring of a male horse and a female donkey called?|Hinny
Animal Facts|3|What is the offspring of a male lion and a female tiger called?|Liger
Animal Facts|3|What is the offspring of a male tiger and a female lion called?|Tigon
Animal Facts|2|What is a beaver's home called?|Lodge
Animal Facts|2|What is a badger's home called?|Sett
Animal Facts|2|What is a fox's home called?|Den (earth)
Animal Facts|2|What is a rabbit's home called?|Warren (burrow)
Animal Facts|2|What is a squirrel's nest called?|Drey
Animal Facts|2|What is an otter's home called?|Holt
Animal Facts|2|What is an eagle's nest called?|Eyrie
Animal Facts|2|What is a hare's resting place called?|Form
Animal Facts|2|What is a bee's home called?|Hive
Animal Facts|2|What is a wasp's home called?|Nest (vespiary)
Animal Facts|3|What is a pig's home called?|Sty
Animal Facts|3|What is a dovecote used to house?|Pigeons or doves
Animal Facts|3|What is a "formicarium" used to house?|Ants
Animal Facts|3|What is an "apiary"?|A place where bees are kept
Animal Facts|3|What is a "vivarium" used for?|Keeping animals or plants in a simulated habitat
Animal Facts|2|Which animal has the longest pregnancy of any mammal, nearly two years?|Elephant
Animal Facts|2|Which mammal is capable of true flight?|Bat
Animal Facts|2|Which two mammals lay eggs?|Platypus and echidna
Animal Facts|2|What is the only continent with no native land snakes, apart from Antarctica?|Australia has them; it is Antarctica only
Animal Facts|2|Which bird can fly backwards?|Hummingbird
Animal Facts|2|Which bird lays the largest egg?|Ostrich
Animal Facts|2|Which flightless bird is the national symbol of New Zealand?|Kiwi
Animal Facts|2|Which bird is a symbol of peace?|Dove
Animal Facts|2|Which bird is the national bird of the United States?|Bald eagle
Animal Facts|2|What is the national animal of Scotland?|Unicorn
Animal Facts|2|What is the national animal of Wales?|Red dragon
Animal Facts|2|What is the national animal of England?|Lion
Animal Facts|2|What is the national animal of Australia?|Kangaroo
Animal Facts|2|What is the national animal of Canada?|Beaver
Animal Facts|2|What is the national animal of India?|Bengal tiger
Animal Facts|2|What is the national bird of India?|Peacock (Indian peafowl)
Animal Facts|3|What is the national bird of the United Kingdom, unofficially voted in 2015?|Robin
Animal Facts|3|What is the national animal of South Africa?|Springbok
Animal Facts|2|Which big cat cannot fully retract its claws?|Cheetah
Animal Facts|2|Which big cat lives in groups called prides?|Lion
Animal Facts|2|Which big cat is the largest?|Tiger
Animal Facts|2|Which big cat lives in the high mountains of Central Asia?|Snow leopard
Animal Facts|2|What is a black leopard or jaguar commonly called?|Black panther
Animal Facts|2|Which is the only bird that can see the colour blue? — skip|-
Animal Facts|2|Which sea creature has a "pen" instead of a shell inside its body?|Squid
Animal Facts|2|Which sea creature squirts ink to escape predators?|Octopus (and squid)
Animal Facts|2|Which animal is known for changing its skin colour to blend in?|Chameleon
Animal Facts|2|Which marsupial is the only one that is native to North America?|Virginia opossum
Animal Facts|2|Which animal sleeps up to 22 hours a day and eats eucalyptus?|Koala
Animal Facts|2|What colour is a polar bear's skin?|Black
Animal Facts|2|What colour is a hippo's "blood sweat"?|Red (orange-red)
Animal Facts|2|Which animal's stripes are unique, like a fingerprint?|Zebra
Animal Facts|2|How many humps does a dromedary camel have?|One
Animal Facts|2|How many humps does a Bactrian camel have?|Two
Animal Facts|2|Which animal is the closest living relative of humans?|Chimpanzee (and bonobo)
Animal Facts|2|Which great ape is found only in Asia?|Orangutan
Animal Facts|2|Which primate is the largest?|Gorilla
Animal Facts|2|What is the largest species of penguin?|Emperor penguin
Animal Facts|2|What is the largest living reptile?|Saltwater crocodile
Animal Facts|2|What is the largest living lizard?|Komodo dragon
Animal Facts|2|What is the longest snake species?|Reticulated python
Animal Facts|2|What is the heaviest snake species?|Green anaconda
Animal Facts|2|What is the most venomous snake on land, by venom toxicity?|Inland taipan
Animal Facts|2|What is the largest living rodent?|Capybara
Animal Facts|2|What is the largest species of deer?|Moose
Animal Facts|2|What is the largest fish in the world?|Whale shark
Animal Facts|2|What is the largest bony fish?|Ocean sunfish (mola)
Animal Facts|2|What is the largest amphibian?|Chinese giant salamander
Animal Facts|2|What is the largest living species of bear?|Polar bear
Animal Facts|2|What is the smallest mammal by mass?|Etruscan shrew
Animal Facts|3|What is the largest known invertebrate?|Colossal squid
Animal Facts|3|What is the loudest animal on Earth?|Sperm whale
Animal Facts|3|Which mammal has the thickest fur?|Sea otter
Animal Facts|3|Which animal has the largest eyes of any animal?|Colossal squid
Animal Facts|3|Which land mammal has the largest ears?|African elephant
Animal Facts|3|How many stomach compartments does a cow have?|Four
Animal Facts|3|What is the name of the process by which cows bring up food to chew again?|Rumination (chewing the cud)
Animal Facts|3|What is the name of the long sticky tongue of an anteater used for?|Catching ants and termites
Animal Facts|3|How do snakes smell?|With their tongues (Jacobson's organ)
Animal Facts|3|What are the long front teeth of rodents called?|Incisors
Animal Facts|3|What is a narwhal's "tusk" actually?|An elongated tooth
Animal Facts|3|What is an elephant's trunk formed from?|Nose and upper lip
Animal Facts|3|What are rhinoceros horns made of?|Keratin
Animal Facts|3|What is the name for an animal that is active at night?|Nocturnal
Animal Facts|3|What is the name for an animal that is active at dawn and dusk?|Crepuscular
Animal Facts|3|What is the name for an animal that is active during the day?|Diurnal
Animal Facts|3|What is the name for an animal that eats both plants and meat?|Omnivore
Animal Facts|3|What is the name for an animal that eats only plants?|Herbivore
Animal Facts|3|What is the name for an animal that eats only meat?|Carnivore
Animal Facts|3|What is the name for an animal that eats insects?|Insectivore
Animal Facts|3|What is the name for an animal that feeds on dead or decaying matter?|Scavenger (detritivore)
Animal Facts|3|What is the name for an animal whose body temperature varies with its surroundings?|Ectotherm (cold-blooded)
Animal Facts|3|What is the name for a winter sleep-like state in animals?|Hibernation
Animal Facts|3|What is the name for a summer dormancy in animals?|Aestivation
Animal Facts|3|What is the name for the seasonal movement of animals over long distances?|Migration
Animal Facts|3|What is the name for an animal's change of form, such as caterpillar to butterfly?|Metamorphosis
Animal Facts|3|What is the name for the hard casing of a pupating butterfly?|Chrysalis
Animal Facts|3|What is the name for the silk casing spun by a moth larva?|Cocoon
Animal Facts|3|What is the name for the protective colouring that warns predators an animal is toxic?|Aposematism (warning colouration)
Animal Facts|3|What is the name for a harmless species imitating a harmful one?|Batesian mimicry
Animal Facts|3|What is the name for the use of sound echoes by bats and dolphins to locate objects?|Echolocation
Animal Facts|3|What is the name for the shedding of skin by snakes?|Moulting (ecdysis)
Animal Facts|3|What is the name for an animal with a backbone?|Vertebrate
Animal Facts|3|What is the name for an animal without a backbone?|Invertebrate
Animal Facts|3|What is the name of the group of animals that carry young in a pouch?|Marsupials
Animal Facts|3|What is the name of the group of egg-laying mammals?|Monotremes
Animal Facts|3|What is the name of the scientist who studies birds?|Ornithologist
Animal Facts|3|What is the name of the scientist who studies insects?|Entomologist
Animal Facts|3|What is the name of the scientist who studies reptiles and amphibians?|Herpetologist
Animal Facts|3|What is the name of the scientist who studies fish?|Ichthyologist
Animal Facts|3|What is the name of the scientist who studies mammals?|Mammalogist
Animal Facts|3|What is the name of the scientist who studies spiders?|Arachnologist
Animal Facts|3|What is the name of the scientist who studies shells and molluscs?|Malacologist (conchologist for shells)
Animal Facts|3|What is the name of the scientist who studies fossils?|Palaeontologist
Animal Facts|3|What is the name of the scientist who studies plants?|Botanist
Animal Facts|3|What is the name of the scientist who studies fungi?|Mycologist
Animal Facts|3|What is the name of the scientist who studies animal behaviour?|Ethologist
Animal Facts|3|Which bird lays its eggs in other birds' nests?|Cuckoo
Animal Facts|3|Which bird is famous for mimicking human speech?|Parrot (African grey)
Animal Facts|3|Which British bird has a red breast and is associated with Christmas?|Robin
Animal Facts|3|Which bird is the largest bird of prey in Britain?|White-tailed eagle
Animal Facts|3|Which is the smallest bird in Britain?|Goldcrest (and firecrest)
Animal Facts|3|Which bird is famous for its "booming" call in British reedbeds?|Bittern
Animal Facts|3|Which seabird is known as the "clown of the sea" for its colourful beak?|Puffin
Animal Facts|3|Which bird has the largest wingspan?|Wandering albatross
Animal Facts|3|Which bird has the longest migration?|Arctic tern
Animal Facts|3|Which flightless parrot is critically endangered in New Zealand?|Kakapo
Animal Facts|3|Which extinct flightless bird lived on Mauritius?|Dodo
Animal Facts|3|Which pigeon, once the most numerous bird in North America, went extinct in 1914?|Passenger pigeon
Animal Facts|3|Which Australian marsupial predator went extinct in 1936?|Thylacine (Tasmanian tiger)
Animal Facts|3|Which giant flightless birds lived in New Zealand until about 1400?|Moa
Animal Facts|3|Which extinct relative of the elephant had shaggy hair and lived in the Ice Age?|Woolly mammoth
Animal Facts|3|Which sea cow was hunted to extinction within 27 years of its discovery in 1741?|Steller's sea cow
Animal Facts|3|What is the name for a group of animals that live together in a burrow system like prairie dogs?|Town (coterie)
Animal Facts|4|Which venomous mammal has a spur on its hind legs?|Platypus (male)
Animal Facts|4|Which animal's milk is pink? — skip|-
Animal Facts|4|Which jellyfish is described as "biologically immortal"?|Turritopsis dohrnii
Animal Facts|4|Which microscopic animal, also called a water bear, can survive extreme conditions?|Tardigrade
Animal Facts|4|Which shark is the fastest?|Shortfin mako
Animal Facts|4|Which fish is the fastest?|Sailfish
Animal Facts|4|What is the name of the organ that lets sharks detect electric fields?|Ampullae of Lorenzini
Animal Facts|4|What is the name of the bony plates on a crocodile's back?|Osteoderms (scutes)
Animal Facts|4|What is the name of the extra lens or membrane that protects a cat's eye?|Nictitating membrane
Animal Facts|4|What is the reflective layer behind a cat's retina that makes its eyes shine?|Tapetum lucidum
Animal Facts|4|Which bird's droppings, known as guano, were once a valuable fertiliser?|Seabirds (cormorants, boobies, pelicans)
Animal Facts|4|What is the name for the soft fur of a newborn seal pup?|Lanugo
Plants|1|What do plants need from the Sun to make food?|Light
Plants|1|What gas do plants take in to make food?|Carbon dioxide
Plants|1|What is the green pigment in plants called?|Chlorophyll
Plants|1|What is the name of the process by which plants make food using sunlight?|Photosynthesis
Plants|2|What part of a plant takes in water from the soil?|Roots
Plants|2|What is the name of the tiny pores on leaves that let gases in and out?|Stomata
Plants|2|What is the name for water loss from leaves?|Transpiration
Plants|2|What is the name of the tissue that carries water up a plant?|Xylem
Plants|2|What is the name of the tissue that carries sugars around a plant?|Phloem
Plants|2|What is the male part of a flower called?|Stamen
Plants|2|What is the female part of a flower called?|Carpel (pistil)
Plants|2|What part of the flower produces pollen?|Anther
Plants|2|What is the sticky top of the carpel that catches pollen called?|Stigma
Plants|2|What is the transfer of pollen from anther to stigma called?|Pollination
Plants|2|What is the name for the process of a seed starting to grow?|Germination
Plants|2|What is the name for plants that live for many years?|Perennials
Plants|2|What is the name for plants that complete their life cycle in one year?|Annuals
Plants|2|What is the name for plants that complete their life cycle in two years?|Biennials
Plants|2|What is the name for trees that lose their leaves in autumn?|Deciduous
Plants|2|What is the name for trees that keep their leaves all year?|Evergreen
Plants|2|What type of tree produces acorns?|Oak
Plants|2|What type of tree produces conkers?|Horse chestnut
Plants|2|What type of tree is the national tree of Canada, shown on its flag?|Maple
Plants|2|What type of tree has bark used to make cork?|Cork oak
Plants|2|What type of tree is associated with Lebanon and appears on its flag?|Cedar
Plants|2|What type of tree is known for its white peeling bark?|Silver birch
Plants|2|What type of tree is traditionally planted in churchyards and is highly poisonous?|Yew
Plants|2|What type of tree produces sap used to make syrup?|Maple (sugar maple)
Plants|2|What type of tree is the tallest in the world?|Coast redwood
Plants|2|What type of tree is the most massive in the world?|Giant sequoia
Plants|2|What is the name of the world's tallest known living tree, a coast redwood?|Hyperion
Plants|2|What type of tree is "General Sherman", the largest by volume?|Giant sequoia
Plants|2|Which tree species includes some of the oldest individual trees, such as Methuselah?|Great Basin bristlecone pine
Plants|2|Which carnivorous plant snaps shut on its prey?|Venus flytrap
Plants|2|Which plant has the largest single flower in the world?|Rafflesia arnoldii
Plants|2|Which plant produces the world's largest unbranched inflorescence and smells of rotting flesh?|Titan arum (corpse flower)
Plants|2|Which flower is the national flower of England?|Tudor rose
Plants|2|Which flower is the national emblem of Scotland?|Thistle
Plants|2|Which flower is the national emblem of Wales?|Daffodil
Plants|2|Which plant is the national emblem of Ireland?|Shamrock
Plants|2|Which flower is the national flower of the Netherlands?|Tulip
Plants|2|Which flower is the national flower of India?|Lotus
Plants|2|Which flower is associated with Remembrance Day?|Poppy
Plants|2|Which flower's name means "eye of the day"?|Daisy
Plants|2|Which flower's name comes from the French for "lion's tooth"?|Dandelion
Plants|2|Which flower follows the Sun across the sky when young?|Sunflower
Plants|3|What is the name for plants that grow on other plants without harming them, like many orchids?|Epiphytes
Plants|3|What is the name for a plant that grows in very dry conditions, such as a cactus?|Xerophyte
Plants|3|What is the name for a plant adapted to salty conditions?|Halophyte
Plants|3|What is the name of the hormone that helps plants grow towards light?|Auxin
Plants|3|What is the name for a plant's growth towards light?|Phototropism
Plants|3|What is the name for a plant's growth in response to gravity?|Gravitropism (geotropism)
Plants|3|What is the name for flowering plants?|Angiosperms
Plants|3|What is the name for plants with "naked seeds", like conifers?|Gymnosperms
Plants|3|What is the name for a plant's seed leaves?|Cotyledons
Plants|3|What is the name for plants with one seed leaf, like grasses?|Monocots
Plants|3|What is the name for plants with two seed leaves?|Dicots
Plants|3|What is the name of the fungus that grows in partnership with plant roots?|Mycorrhiza
Plants|3|What do lichens consist of?|A fungus and an alga (or cyanobacterium) living together
Plants|3|What is the name for the underground stem of a potato?|Tuber
Plants|3|What is the name for an underground stem like ginger that grows horizontally?|Rhizome
Plants|3|What is the name for an onion-like storage organ?|Bulb
Plants|3|What is the name for a crocus storage organ?|Corm
Plants|3|What is the name for a horizontal stem that grows along the ground, like a strawberry runner?|Stolon
Plants|3|What is the name for the art of growing miniature trees in pots?|Bonsai
Plants|3|What is the name for the Japanese art of flower arranging?|Ikebana
Plants|3|What is the name for a garden of trees grown for study?|Arboretum
Plants|3|What is the name for the art of clipping shrubs into shapes?|Topiary
Plants|3|Which spice comes from the stigmas of a crocus flower?|Saffron
Plants|3|Which spice comes from the dried bark of a tree?|Cinnamon
Plants|3|Which spice comes from the dried flower buds of a tree?|Cloves
Plants|3|Which spice comes from the seed of a tree, with mace being its covering?|Nutmeg
Plants|3|Which plant's seeds are used to make chocolate?|Cacao
Plants|3|Which plant is the source of linen fibre?|Flax
Plants|3|Which plant fibre is used to make hessian?|Jute
Plants|3|Which plant is used to make tequila?|Blue agave
Plants|3|Which plant provides the drug quinine, used against malaria?|Cinchona tree
Plants|3|Which plant provides the heart drug digoxin?|Foxglove
Plants|3|Which tree bark gave us the original source of aspirin's active ingredient?|Willow
Plants|3|Which plant does the drug morphine come from?|Opium poppy
Plants|3|Which tree produces natural rubber?|Para rubber tree (Hevea brasiliensis)
Plants|3|Which fruit tree is the source of the ancient symbol of peace, its branch?|Olive
Plants|3|What is the name for the study of tree rings to date events?|Dendrochronology
Plants|4|Which plant is the fastest-growing in the world?|Bamboo
Plants|4|Which seaweed is used to make the jelly agar?|Red algae
Plants|4|Which ancient tree species is called a "living fossil" and has fan-shaped leaves?|Ginkgo
Plants|4|Which conifer was known only from fossils until it was found alive in Australia in 1994?|Wollemi pine
Plants|4|Which plant is the national flower of Australia?|Golden wattle
Plants|4|What colour flowers does the gorse bush have?|Yellow
Habitats & Earth|2|What is the largest rainforest in the world?|Amazon rainforest
Habitats & Earth|2|What is the largest coral reef system in the world?|Great Barrier Reef
Habitats & Earth|2|Which ocean zone receives no sunlight at all?|Midnight zone (aphotic zone)
Habitats & Earth|2|What is the name for the layer of the rainforest formed by the tree tops?|Canopy
Habitats & Earth|2|What is the name for trees that rise above the rainforest canopy?|Emergents
Habitats & Earth|2|What is the name for a coastal forest of salt-tolerant trees?|Mangrove
Habitats & Earth|2|What is the name for a wet, spongy area of land with peat?|Bog
Habitats & Earth|2|What is the name for an area where fresh and salt water mix?|Estuary
Habitats & Earth|2|What is the name for the role an organism plays in its ecosystem?|Niche
Habitats & Earth|2|What is the name for the variety of life in an area?|Biodiversity
Habitats & Earth|2|What is the name for a sequence showing who eats whom?|Food chain
Habitats & Earth|2|What is the name for an organism that makes its own food?|Producer
Habitats & Earth|2|What is the name for an animal that hunts other animals?|Predator
Habitats & Earth|2|What is the name for an animal that is hunted?|Prey
Habitats & Earth|2|What is the name for the top predator in a food chain?|Apex predator
Habitats & Earth|2|What is the name for an organism that lives on or in another and harms it?|Parasite
Habitats & Earth|2|What is the name for a relationship that benefits both species?|Mutualism
Habitats & Earth|3|What is the name for a species whose removal would drastically change an ecosystem?|Keystone species
Habitats & Earth|3|What is the name for the gradual change of species in an area over time?|Ecological succession
Habitats & Earth|3|What is the name for the excessive growth of algae due to nutrient pollution?|Eutrophication
Habitats & Earth|3|What is the name for the whitening of coral due to stress?|Coral bleaching
Habitats & Earth|3|What is the name of the organisation that maintains the Red List of threatened species?|IUCN
Habitats & Earth|3|What is the name of the international treaty that regulates trade in endangered species?|CITES
Habitats & Earth|3|What is the highest category of threat on the IUCN Red List before extinction in the wild?|Critically Endangered
Habitats & Earth|3|Who wrote On the Origin of Species?|Charles Darwin
Habitats & Earth|3|What was the name of the ship on which Charles Darwin sailed?|HMS Beagle
Habitats & Earth|3|Which naturalist presented Life on Earth and Planet Earth?|David Attenborough
Habitats & Earth|3|Which primatologist is famous for studying chimpanzees in Gombe, Tanzania?|Jane Goodall
Habitats & Earth|3|Which zoologist studied mountain gorillas in Rwanda and wrote Gorillas in the Mist?|Dian Fossey
Habitats & Earth|3|Which Swedish botanist created the system of two-part scientific names?|Carl Linnaeus
Habitats & Earth|3|What is the name of the two-part naming system for species?|Binomial nomenclature
Habitats & Earth|3|What are the taxonomic ranks from kingdom down to species, in order?|Kingdom, phylum, class, order, family, genus, species
Habitats & Earth|3|Which American biologist wrote Silent Spring about pesticides in 1962?|Rachel Carson
Habitats & Earth|3|Which insecticide was banned after Silent Spring highlighted its effects on birds?|DDT
Habitats & Earth|4|What is the name for the zone of the ocean between 200 m and 1,000 m deep?|Twilight zone (mesopelagic)
Habitats & Earth|4|What is the name for the underwater hot springs where unique ecosystems exist?|Hydrothermal vents
Habitats & Earth|4|What is the name for the large rotating systems of ocean currents?|Gyres
Habitats & Earth|4|What is the name for the vast floating mass of plastic in the North Pacific?|Great Pacific Garbage Patch
""", 4)
for sub, d, q, a in facts:
    if a == "-" or "skip" in q or "Australia has them" in a:
        continue
    b.add(sub, int(d), q, a)

b.write()
