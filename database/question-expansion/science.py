import json
from qlib import Bank, table

b = Bank("science_expansion.csv", "Science")
PT_SRC = "Element data: Bowserinator/Periodic-Table-JSON (CC BY-SA 3.0), questions original"

els = json.load(open("/home/user/gen/data/periodic.json"))["elements"]
for e in els:
    n, name, sym = e["number"], e["name"], e["symbol"]
    if n > 118:
        continue
    d = 1 if n <= 20 else 2 if n <= 56 else 3 if n <= 94 else 4
    if name in ("Gold", "Silver", "Iron", "Lead", "Copper", "Sodium", "Potassium", "Mercury", "Tin", "Tungsten"):
        b.add("Chemistry - Element Symbols", max(d, 2), f"Which element has the chemical symbol {sym}?", name, source=PT_SRC)
    else:
        b.add("Chemistry - Element Symbols", d, f"Which element has the chemical symbol {sym}?", name, source=PT_SRC)
    b.add("Chemistry - Atomic Numbers", min(4, d + 1), f"Which element has the atomic number {n}?", name, source=PT_SRC)
    b.add("Chemistry - Atomic Numbers", min(4, d + 1), f"What is the atomic number of {name.lower() if name not in () else name}?", str(n), source=PT_SRC)

# Element groups / categories (well established)
cats = {
    "noble gas": ["Helium", "Neon", "Argon", "Krypton", "Xenon", "Radon"],
    "alkali metal": ["Lithium", "Sodium", "Potassium", "Rubidium", "Caesium", "Francium"],
    "alkaline earth metal": ["Beryllium", "Magnesium", "Calcium", "Strontium", "Barium", "Radium"],
    "halogen": ["Fluorine", "Chlorine", "Bromine", "Iodine", "Astatine"],
}
for group, members in cats.items():
    for m in members:
        b.add("Chemistry - Element Groups", 2, f"To which group of the periodic table does {m.lower()} belong: noble gases, alkali metals, alkaline earth metals or halogens?",
              {"noble gas": "Noble gases", "alkali metal": "Alkali metals", "alkaline earth metal": "Alkaline earth metals", "halogen": "Halogens"}[group])

rows = table("""
Chemistry - Formulas|1|What is the chemical formula for water?|H2O
Chemistry - Formulas|1|What is the chemical formula for carbon dioxide?|CO2
Chemistry - Formulas|2|What is the chemical formula for table salt (sodium chloride)?|NaCl
Chemistry - Formulas|2|What is the chemical formula for methane?|CH4
Chemistry - Formulas|2|What is the chemical formula for ammonia?|NH3
Chemistry - Formulas|2|What is the chemical formula for ozone?|O3
Chemistry - Formulas|3|What is the chemical formula for sulfuric acid?|H2SO4
Chemistry - Formulas|3|What is the chemical formula for hydrochloric acid?|HCl
Chemistry - Formulas|3|What is the chemical formula for nitric acid?|HNO3
Chemistry - Formulas|3|What is the chemical formula for hydrogen peroxide?|H2O2
Chemistry - Formulas|3|What is the chemical formula for calcium carbonate?|CaCO3
Chemistry - Formulas|3|What is the chemical formula for glucose?|C6H12O6
Chemistry - Formulas|3|What is the chemical formula for ethanol?|C2H5OH
Chemistry - Formulas|3|What is the chemical formula for carbon monoxide?|CO
Chemistry - Formulas|3|What is the chemical formula for sodium hydroxide?|NaOH
Chemistry - Formulas|4|What is the chemical formula for sodium bicarbonate (baking soda)?|NaHCO3
Chemistry - Formulas|4|What is the chemical formula for potassium permanganate?|KMnO4
Chemistry - Formulas|4|What is the chemical formula for propane?|C3H8
Chemistry - Formulas|4|What is the chemical formula for nitrous oxide (laughing gas)?|N2O
Chemistry - Formulas|4|What is the chemical formula for silicon dioxide?|SiO2
Chemistry - Compounds|1|What is the common name for sodium chloride?|Salt
Chemistry - Compounds|2|What is the common name for dihydrogen monoxide?|Water
Chemistry - Compounds|2|What gas is commonly known as laughing gas?|Nitrous oxide
Chemistry - Compounds|2|What is the common name for solid carbon dioxide?|Dry ice
Chemistry - Compounds|2|What is the common name for sodium bicarbonate?|Baking soda
Chemistry - Compounds|3|What is the common name for calcium oxide?|Quicklime
Chemistry - Compounds|3|What is the common name for calcium hydroxide?|Slaked lime
Chemistry - Compounds|3|What is the common name for magnesium sulfate heptahydrate, used in bath salts?|Epsom salt
Chemistry - Compounds|3|What is the common name for acetic acid in dilute solution?|Vinegar
Chemistry - Compounds|3|What is the common name for hydrated calcium sulfate used to make plaster?|Gypsum
Chemistry - Compounds|3|What is the common name for iron(III) oxide formed on iron exposed to air and moisture?|Rust
Chemistry - Compounds|3|What is the common name for sodium hydroxide?|Caustic soda
Chemistry - Compounds|3|What is the common name for potassium nitrate, used in gunpowder?|Saltpetre
Chemistry - Compounds|4|What is the common name for sodium tetraborate?|Borax
Chemistry - Compounds|4|What is the common name for copper(II) sulfate pentahydrate's bright blue crystals?|Blue vitriol
Chemistry - Concepts|1|What is the pH of pure water at 25°C?|7
Chemistry - Concepts|1|What do we call a substance with a pH below 7?|Acid
Chemistry - Concepts|1|What do we call a substance with a pH above 7?|Base (alkali)
Chemistry - Concepts|1|What are the three common states of matter?|Solid, liquid and gas
Chemistry - Concepts|2|What is the fourth state of matter, found in stars and lightning?|Plasma
Chemistry - Concepts|2|What is the process of a solid turning directly into a gas called?|Sublimation
Chemistry - Concepts|2|What is the process of a gas turning directly into a solid called?|Deposition
Chemistry - Concepts|2|What is the process of a liquid turning into a gas called?|Evaporation
Chemistry - Concepts|2|What is the process of a gas turning into a liquid called?|Condensation
Chemistry - Concepts|2|What is the process of a liquid turning into a solid called?|Freezing
Chemistry - Concepts|2|What is the name for a substance that speeds up a chemical reaction without being used up?|Catalyst
Chemistry - Concepts|2|Which subatomic particle carries a negative charge?|Electron
Chemistry - Concepts|2|Which subatomic particle carries a positive charge?|Proton
Chemistry - Concepts|2|Which subatomic particle has no electric charge?|Neutron
Chemistry - Concepts|2|What name is given to atoms of the same element with different numbers of neutrons?|Isotopes
Chemistry - Concepts|2|What is the name for a reaction that releases heat?|Exothermic
Chemistry - Concepts|2|What is the name for a reaction that absorbs heat?|Endothermic
Chemistry - Concepts|2|What type of bond involves the sharing of electron pairs between atoms?|Covalent bond
Chemistry - Concepts|2|What type of bond forms when electrons are transferred from one atom to another?|Ionic bond
Chemistry - Concepts|3|What is the name for a positively charged ion?|Cation
Chemistry - Concepts|3|What is the name for a negatively charged ion?|Anion
Chemistry - Concepts|3|What number, roughly 6.022 × 10^23, gives the number of particles in one mole?|Avogadro's number
Chemistry - Concepts|3|What is the term for a reaction in which a substance loses electrons?|Oxidation
Chemistry - Concepts|3|What is the term for a reaction in which a substance gains electrons?|Reduction
Chemistry - Concepts|3|What is the name for different structural forms of the same element, such as diamond and graphite?|Allotropes
Chemistry - Concepts|3|What scale, running from 0 to 14, measures acidity?|pH scale
Chemistry - Concepts|3|What is the name of the indicator paper that turns red in acid and blue in alkali?|Litmus paper
Chemistry - Concepts|3|What is the lightest element in the periodic table?|Hydrogen
Chemistry - Concepts|3|Which element has the highest melting point of all metals?|Tungsten
Chemistry - Concepts|3|Which metal is liquid at room temperature?|Mercury
Chemistry - Concepts|3|Which non-metal element is liquid at room temperature?|Bromine
Chemistry - Concepts|3|What is the most abundant gas in Earth's atmosphere?|Nitrogen
Chemistry - Concepts|2|What is the second most abundant gas in Earth's atmosphere?|Oxygen
Chemistry - Concepts|3|What is the most abundant element in the universe?|Hydrogen
Chemistry - Concepts|3|What is the most abundant element in Earth's crust?|Oxygen
Chemistry - Concepts|3|What is the most abundant metal in Earth's crust?|Aluminium
Chemistry - Concepts|3|What is the hardest natural substance?|Diamond
Chemistry - Concepts|3|Which Russian chemist is credited with creating the periodic table in 1869?|Dmitri Mendeleev
Chemistry - Concepts|3|What is the term for a mixture of two or more metals?|Alloy
Chemistry - Concepts|2|Which two metals make up bronze?|Copper and tin
Chemistry - Concepts|2|Which two metals make up brass?|Copper and zinc
Chemistry - Concepts|2|Steel is an alloy made mainly of iron and which other element?|Carbon
Chemistry - Concepts|3|Which metal is added to steel to make it stainless?|Chromium
Chemistry - Concepts|3|Pewter is an alloy made mostly of which metal?|Tin
Chemistry - Concepts|3|What is the name for the horizontal rows of the periodic table?|Periods
Chemistry - Concepts|3|What is the name for the vertical columns of the periodic table?|Groups
Chemistry - Concepts|4|What law states that the volume of a gas is inversely proportional to its pressure at constant temperature?|Boyle's law
Chemistry - Concepts|4|What law states that the volume of a gas is directly proportional to its temperature at constant pressure?|Charles's law
Chemistry - Concepts|4|What is the name for a solution that resists changes in pH?|Buffer
Chemistry - Concepts|4|What is the name of the process that separates crude oil into fractions by boiling point?|Fractional distillation
Chemistry - Concepts|4|What industrial process makes ammonia from nitrogen and hydrogen?|Haber process
Chemistry - Concepts|4|What industrial process is used to make sulfuric acid?|Contact process
Chemistry - Concepts|4|What is the name of the separation technique that uses paper and a solvent to separate inks?|Chromatography
Chemistry - Concepts|3|What gas do plants release during photosynthesis?|Oxygen
Chemistry - Concepts|2|What gas makes up most of the bubbles in fizzy drinks?|Carbon dioxide
Chemistry - Concepts|3|Which gas gives neon signs their red-orange glow?|Neon
Chemistry - Concepts|3|Which noble gas is used to fill party balloons so they float?|Helium
Chemistry - Concepts|3|Which element do all organic compounds contain?|Carbon
Chemistry - Concepts|4|What is the name for carbon's ability to form long chains with itself?|Catenation
Chemistry - Concepts|4|What is the name of the football-shaped carbon molecule C60?|Buckminsterfullerene
Chemistry - Concepts|4|What one-atom-thick sheet of carbon won its discoverers the 2010 Nobel Prize in Physics?|Graphene
Chemistry - Concepts|3|Which element is used in pencil "lead"?|Carbon (graphite)
Chemistry - Concepts|3|Which radioactive gas can build up in basements from the decay of uranium in rocks?|Radon
Chemistry - Concepts|3|Which element was named after the Greek word for the Sun?|Helium
Chemistry - Concepts|4|Which element was the first to be discovered on the Sun before being found on Earth?|Helium
Chemistry - Concepts|3|Which element's name comes from the Greek word for "stranger" or "foreign"?|Xenon
Chemistry - Concepts|4|Which element is named after the scientist Marie Curie and her husband Pierre?|Curium
Chemistry - Concepts|3|Which element is named after Albert Einstein?|Einsteinium
Chemistry - Concepts|4|Which element is named after Alfred Nobel?|Nobelium
Chemistry - Concepts|3|Which element is named after the planet Uranus?|Uranium
Chemistry - Concepts|3|Which element is named after the dwarf planet Pluto?|Plutonium
Chemistry - Concepts|4|Which element is named after the planet Neptune?|Neptunium
Chemistry - Concepts|4|Which element is named after the Moon (from the Greek "selene")?|Selenium
Chemistry - Concepts|4|Which element is named after Earth (from the Latin "tellus")?|Tellurium
Chemistry - Concepts|4|Which element is named after the country France?|Francium
Chemistry - Concepts|4|Which element is named after Poland, home country of Marie Curie?|Polonium
Chemistry - Concepts|4|Which element is named after Germany?|Germanium
Chemistry - Concepts|4|Which element is named after Paris (from its Latin name Lutetia)?|Lutetium
Chemistry - Concepts|4|Which element was named after the Swedish village of Ytterby, along with three others?|Yttrium
Chemistry - Concepts|4|Which element is named after the Americas?|Americium
Chemistry - Concepts|4|Which element is named after Copenhagen (from its Latin name Hafnia)?|Hafnium
Chemistry - Concepts|4|Which element is named after Dmitri Mendeleev?|Mendelevium
""", 4)
for sub, d, q, a in rows:
    b.add(sub, int(d), q, a)

# ---------- Physics ----------
units = table("""
force|newton
energy|joule
power|watt
electric current|ampere
electrical resistance|ohm
electric potential difference (voltage)|volt
electric charge|coulomb
frequency|hertz
pressure|pascal
thermodynamic temperature|kelvin
amount of substance|mole
luminous intensity|candela
magnetic flux density|tesla
magnetic flux|weber
electrical capacitance|farad
inductance|henry
radioactivity|becquerel
absorbed radiation dose|gray
""", 2)
for i, (qty, unit) in enumerate(units):
    d = 1 if i < 3 else 2 if i < 9 else 3 if i < 13 else 4
    b.add("Physics - Units", d, f"What is the SI unit of {qty}?", unit.capitalize())
    b.add("Physics - Units", min(4, d + 1), f"The {unit} is the SI unit of what quantity?", qty.capitalize())

phys = table("""
Physics - Fundamentals|1|What force pulls objects towards the centre of the Earth?|Gravity
Physics - Fundamentals|1|What is the speed of light in a vacuum, to the nearest thousand km per second?|300,000 km/s
Physics - Fundamentals|2|Approximately how fast does sound travel in air at room temperature, in metres per second?|343 m/s
Physics - Fundamentals|2|What is the acceleration due to gravity at Earth's surface, to one decimal place in m/s²?|9.8 m/s²
Physics - Fundamentals|2|What is the force that opposes motion between two surfaces in contact?|Friction
Physics - Fundamentals|2|What type of energy does a moving object have?|Kinetic energy
Physics - Fundamentals|2|What type of energy does an object have because of its height?|Gravitational potential energy
Physics - Fundamentals|2|What is the name for the bending of light as it passes from one medium to another?|Refraction
Physics - Fundamentals|2|What is the name for the bouncing of light off a surface?|Reflection
Physics - Fundamentals|2|What is the name for the spreading of waves around obstacles or through gaps?|Diffraction
Physics - Fundamentals|2|What colour of visible light has the longest wavelength?|Red
Physics - Fundamentals|2|What colour of visible light has the shortest wavelength?|Violet
Physics - Fundamentals|2|What device splits white light into a spectrum of colours?|Prism
Physics - Fundamentals|2|What are the three primary colours of light?|Red, green and blue
Physics - Fundamentals|2|What is the temperature at which water boils at sea level, in degrees Fahrenheit?|212°F
Physics - Fundamentals|2|At what temperature do the Celsius and Fahrenheit scales show the same number?|-40
Physics - Fundamentals|2|What is absolute zero in degrees Celsius?|-273.15°C
Physics - Fundamentals|2|What is 0 kelvin also known as?|Absolute zero
Physics - Fundamentals|2|What is the name of the effect that changes the pitch of a siren as it passes you?|Doppler effect
Physics - Fundamentals|2|Which type of electromagnetic wave do microwave ovens use to heat food?|Microwaves
Physics - Fundamentals|2|Which type of electromagnetic radiation causes sunburn?|Ultraviolet
Physics - Fundamentals|2|Which type of electromagnetic radiation is used in TV remote controls?|Infrared
Physics - Fundamentals|2|Which type of electromagnetic radiation has the highest frequency?|Gamma rays
Physics - Fundamentals|2|Which type of electromagnetic radiation has the longest wavelength?|Radio waves
Physics - Fundamentals|3|Which type of electromagnetic radiation was discovered by Wilhelm Röntgen in 1895?|X-rays
Physics - Fundamentals|2|What is the name for a material that allows electricity to flow easily?|Conductor
Physics - Fundamentals|2|What is the name for a material that does not allow electricity to flow easily?|Insulator
Physics - Fundamentals|2|What instrument measures electric current?|Ammeter
Physics - Fundamentals|2|What instrument measures voltage?|Voltmeter
Physics - Fundamentals|3|What instrument measures atmospheric pressure?|Barometer
Physics - Fundamentals|3|What instrument measures earthquakes?|Seismometer
Physics - Fundamentals|3|What instrument measures humidity?|Hygrometer
Physics - Fundamentals|3|What instrument measures wind speed?|Anemometer
Physics - Fundamentals|3|What instrument detects ionising radiation with a clicking sound?|Geiger counter
Physics - Fundamentals|3|What device converts mechanical energy into electrical energy?|Generator
Physics - Fundamentals|3|What device changes the voltage of an alternating current?|Transformer
Physics - Fundamentals|3|What does the abbreviation AC stand for in electricity?|Alternating current
Physics - Fundamentals|3|What does the abbreviation DC stand for in electricity?|Direct current
Physics - Fundamentals|3|Which law states that voltage equals current multiplied by resistance?|Ohm's law
Physics - Fundamentals|3|What is the formula for kinetic energy?|½mv²
Physics - Fundamentals|3|In Einstein's equation E = mc², what does c stand for?|The speed of light
Physics - Fundamentals|3|What is the name for the point around which a lever pivots?|Fulcrum
Physics - Fundamentals|3|What is the unit of measurement for the loudness of sound?|Decibel
Physics - Fundamentals|3|What is the name for sound with a frequency above the range of human hearing?|Ultrasound
Physics - Fundamentals|3|What is the name for sound with a frequency below the range of human hearing?|Infrasound
Physics - Fundamentals|3|What is the approximate upper limit of human hearing, in hertz?|20,000 Hz
Physics - Fundamentals|3|What is the name for the speed of an object in a particular direction?|Velocity
Physics - Fundamentals|3|What is the name for the rate of change of velocity?|Acceleration
Physics - Fundamentals|3|What is the name of the quantity equal to mass multiplied by velocity?|Momentum
Physics - Fundamentals|3|Which of Newton's laws states that every action has an equal and opposite reaction?|Third law
Physics - Fundamentals|3|Which of Newton's laws states that force equals mass times acceleration?|Second law
Physics - Fundamentals|3|Which of Newton's laws is also called the law of inertia?|First law
Physics - Fundamentals|3|What is the name of the speed needed to escape a planet's gravity without further propulsion?|Escape velocity
Physics - Fundamentals|3|What is the approximate escape velocity from Earth, in km per second?|11.2 km/s
Physics - Fundamentals|3|What is the name of the force that keeps an object moving in a circle?|Centripetal force
Physics - Fundamentals|3|What principle explains why ships float, involving the weight of displaced fluid?|Archimedes' principle
Physics - Fundamentals|3|What is the name for the temperature at which a liquid's vapour pressure equals the surrounding pressure?|Boiling point
Physics - Fundamentals|3|What is the name of the heat transfer that happens through direct contact?|Conduction
Physics - Fundamentals|3|What is the name of the heat transfer that happens through the movement of fluids?|Convection
Physics - Fundamentals|3|What is the name of heat transfer by electromagnetic waves?|Radiation
Physics - Fundamentals|3|What type of lens is thicker in the middle than at the edges?|Convex lens
Physics - Fundamentals|3|What type of lens is thinner in the middle than at the edges?|Concave lens
Physics - Fundamentals|3|What type of lens is used to correct short-sightedness?|Concave lens
Physics - Fundamentals|3|What type of lens is used to correct long-sightedness?|Convex lens
Physics - Fundamentals|4|What is the name for the splitting of a heavy atomic nucleus into smaller nuclei?|Nuclear fission
Physics - Fundamentals|4|What is the name for the joining of light atomic nuclei to form a heavier one?|Nuclear fusion
Physics - Fundamentals|4|What process powers the Sun?|Nuclear fusion
Physics - Fundamentals|4|What type of radioactive decay emits a helium nucleus?|Alpha decay
Physics - Fundamentals|4|What type of radioactive decay emits an electron or positron?|Beta decay
Physics - Fundamentals|4|What is the name for the time taken for half the nuclei in a radioactive sample to decay?|Half-life
Physics - Fundamentals|4|What principle states that you cannot know both the exact position and momentum of a particle?|Heisenberg uncertainty principle
Physics - Fundamentals|4|What particle, nicknamed the "God particle", was confirmed at CERN in 2012?|Higgs boson
Physics - Fundamentals|4|What is the name of the particle accelerator at CERN near Geneva?|Large Hadron Collider
Physics - Fundamentals|4|What particle is the quantum of light?|Photon
Physics - Fundamentals|4|What elementary particles make up protons and neutrons?|Quarks
Physics - Fundamentals|4|What particles hold quarks together?|Gluons
Physics - Fundamentals|4|Which famous thought experiment features a cat that is both alive and dead?|Schrödinger's cat
Physics - Fundamentals|4|What is the name for materials that conduct electricity with zero resistance at very low temperatures?|Superconductors
Physics - Fundamentals|4|What law of thermodynamics says the entropy of an isolated system never decreases?|Second law of thermodynamics
Physics - Fundamentals|4|What is the name of the phenomenon in which light ejects electrons from a metal surface?|Photoelectric effect
Physics - Fundamentals|4|Einstein won the 1921 Nobel Prize in Physics mainly for explaining which effect?|Photoelectric effect
Physics - Fundamentals|4|What is the name for a hypothetical tunnel connecting two distant points in spacetime?|Wormhole
Physics - Fundamentals|4|What is the name of the boundary around a black hole beyond which nothing can escape?|Event horizon
Physics - Fundamentals|4|What is the name of the unit equal to the distance light travels in one year?|Light-year
Physics - Fundamentals|4|What is the name for the lowest possible energy state of a quantum system?|Ground state
Physics - Fundamentals|4|What does the acronym LASER stand for?|Light Amplification by Stimulated Emission of Radiation
Physics - Fundamentals|4|What does the acronym RADAR stand for?|Radio Detection and Ranging
Physics - Fundamentals|4|What does the acronym SONAR stand for?|Sound Navigation and Ranging
Physics - Fundamentals|3|What does the acronym MRI stand for?|Magnetic resonance imaging
""", 4)
for sub, d, q, a in phys:
    b.add(sub, int(d), q, a)

# ---------- Space ----------
planets = table("""
Mercury|1|0|smallest planet and closest to the Sun
Venus|2|0|hottest planet in the Solar System
Earth|3|1|only planet known to support life
Mars|4|2|Red Planet
Jupiter|5|95|largest planet in the Solar System
Saturn|6|146|planet most famous for its bright rings
Uranus|7|28|planet that rotates on its side
Neptune|8|16|planet furthest from the Sun
""", 4)
ords = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth"]
for name, pos, moons, desc in planets:
    p = int(pos)
    b.add("Space - Planets", 1 if p in (1, 3, 8) else 2, f"Which planet is {ords[p-1]} from the Sun?", name)
    b.add("Space - Planets", 2, f"In order from the Sun, what position is {name}?", f"{ords[p-1].capitalize()}" if name != "Earth" else "Third")
moons = table("""
Moon|Earth|1
Phobos|Mars|3
Deimos|Mars|3
Io|Jupiter|2
Europa|Jupiter|2
Ganymede|Jupiter|2
Callisto|Jupiter|3
Titan|Saturn|2
Enceladus|Saturn|3
Mimas|Saturn|4
Iapetus|Saturn|4
Rhea|Saturn|4
Dione|Saturn|4
Tethys|Saturn|4
Hyperion|Saturn|4
Phoebe|Saturn|4
Miranda|Uranus|3
Titania|Uranus|3
Oberon|Uranus|3
Ariel|Uranus|4
Umbriel|Uranus|4
Puck|Uranus|4
Triton|Neptune|3
Nereid|Neptune|4
Proteus|Neptune|4
Charon|Pluto|3
""", 3)
for m, p, d in moons:
    if m == "Moon":
        continue
    b.add("Space - Moons", int(d), f"{m} is a moon of which planet?" if p != "Pluto" else f"{m} is the largest moon of which dwarf planet?", p)

space = table("""
Space - Planets|1|What is the largest planet in our Solar System?|Jupiter
Space - Planets|1|Which planet is known as the Red Planet?|Mars
Space - Planets|2|Which is the hottest planet in our Solar System?|Venus
Space - Planets|2|Which planet has the most extensive ring system?|Saturn
Space - Planets|2|Which planet rotates on its side, with an axial tilt of about 98 degrees?|Uranus
Space - Planets|2|Which planet is often called Earth's twin because of its similar size?|Venus
Space - Planets|2|Which planet has a storm called the Great Red Spot?|Jupiter
Space - Planets|2|Which planet has the shortest year?|Mercury
Space - Planets|2|Which planet spins in the opposite direction to most others, so the Sun rises in the west?|Venus
Space - Planets|2|Which planet was discovered by William Herschel in 1781?|Uranus
Space - Planets|3|Which planet was found in 1846 after its position was predicted mathematically?|Neptune
Space - Planets|3|Which planet has the tallest volcano in the Solar System, Olympus Mons?|Mars
Space - Planets|3|Which planet has the longest day, longer than its own year?|Venus
Space - Planets|3|Which planet is the least dense, so it would float in a large enough bath of water?|Saturn
Space - Planets|3|Which planet has the strongest winds in the Solar System?|Neptune
Space - Planets|3|What is the name of the huge canyon system on Mars?|Valles Marineris
Space - Planets|3|Which two planets have no moons?|Mercury and Venus
Space - Planets|3|Which planet's atmosphere is mostly carbon dioxide with clouds of sulfuric acid?|Venus
Space - Planets|3|Which planet is named after the Roman god of the sea?|Neptune
Space - Planets|2|Which planet is named after the Roman god of war?|Mars
Space - Planets|2|Which planet is named after the Roman messenger god?|Mercury
Space - Planets|2|Which planet is named after the Roman goddess of love?|Venus
Space - Planets|2|Which planet is named after the king of the Roman gods?|Jupiter
Space - Planets|3|Which planet is named after the Greek god of the sky?|Uranus
Space - Planets|3|Which planet is named after the Roman god of agriculture and time?|Saturn
Space - Planets|3|In what year was Pluto reclassified as a dwarf planet?|2006
Space - Planets|3|Which organisation reclassified Pluto as a dwarf planet?|International Astronomical Union
Space - Planets|3|What is the largest object in the asteroid belt, classed as a dwarf planet?|Ceres
Space - Planets|4|Which dwarf planet, discovered in 2005, led to Pluto's reclassification?|Eris
Space - Planets|4|Which dwarf planet in the Kuiper Belt is egg-shaped and spins very fast?|Haumea
Space - Planets|4|Which dwarf planet in the Kuiper Belt was named after a Rapa Nui creator god?|Makemake
Space - Planets|4|What is the name of the region of icy bodies beyond Neptune?|Kuiper Belt
Space - Planets|4|What is the name of the distant spherical shell of icy objects thought to surround the Solar System?|Oort Cloud
Space - Planets|2|Between which two planets is the main asteroid belt?|Mars and Jupiter
Space - Moons|1|What is the largest moon in the Solar System?|Ganymede
Space - Moons|2|Which moon is the only one known to have a thick atmosphere?|Titan
Space - Moons|3|Which moon of Jupiter is the most volcanically active body in the Solar System?|Io
Space - Moons|3|Which moon of Jupiter is thought to have a liquid water ocean under an icy crust?|Europa
Space - Moons|3|What are the four large moons of Jupiter discovered by Galileo collectively called?|Galilean moons
Space - Moons|3|Which moon orbits its planet in the opposite direction to the planet's rotation and is Neptune's largest?|Triton
Space - Moons|3|Which moon of Saturn has geysers that shoot water ice into space?|Enceladus
Space - Moons|4|Which moon of Saturn has a huge crater that makes it look like the Death Star?|Mimas
Space - Moons|4|The moons of Uranus are mostly named after characters from the works of which two writers?|Shakespeare and Alexander Pope
Space - Moons|2|How long does it take the Moon to orbit Earth, to the nearest day?|27 days
Space - Moons|2|What is the name for the dark, flat plains on the Moon?|Maria (seas)
Space - Moons|2|What is a full moon that occurs twice in one calendar month often called?|Blue moon
Space - Moons|2|What is the name for the phase when the Moon is more than half but less than fully lit?|Gibbous
Space - Moons|2|What is the name for the phase when less than half of the Moon is lit?|Crescent
Space - Moons|3|What is the approximate average distance from Earth to the Moon, in kilometres?|384,000 km
Space - Moons|3|Why do we always see the same side of the Moon?|It is tidally locked
Space - Moons|3|What causes a lunar eclipse?|Earth's shadow falling on the Moon
Space - Moons|2|What causes a solar eclipse?|The Moon blocking the Sun
Space - Stars|1|What is the nearest star to Earth?|The Sun
Space - Stars|2|What is the nearest star to the Sun?|Proxima Centauri
Space - Stars|2|What is the brightest star in the night sky?|Sirius
Space - Stars|2|What is the common name for Polaris?|North Star
Space - Stars|2|What type of star is the Sun?|Yellow dwarf
Space - Stars|2|Approximately how long does sunlight take to reach Earth?|8 minutes
Space - Stars|2|What is the outer atmosphere of the Sun, visible during a total eclipse, called?|Corona
Space - Stars|2|What are the dark, cooler patches on the Sun's surface called?|Sunspots
Space - Stars|2|What is a huge exploding star called?|Supernova
Space - Stars|2|What is the name of the galaxy we live in?|Milky Way
Space - Stars|2|What is the nearest large spiral galaxy to the Milky Way?|Andromeda Galaxy
Space - Stars|3|What is the name for a region of space where gravity is so strong that not even light can escape?|Black hole
Space - Stars|3|What is the name of the very dense remnant left when a massive star collapses but doesn't form a black hole?|Neutron star
Space - Stars|3|What is the name for a rapidly rotating neutron star that emits beams of radiation?|Pulsar
Space - Stars|3|What is the name for a cloud of gas and dust in space where stars form?|Nebula
Space - Stars|3|What will the Sun become at the end of its life?|White dwarf
Space - Stars|3|What type of star is Betelgeuse?|Red supergiant
Space - Stars|3|In which constellation is Betelgeuse?|Orion
Space - Stars|3|In which constellation is the star Rigel?|Orion
Space - Stars|3|What is the brightest star in the constellation Lyra?|Vega
Space - Stars|3|What is the brightest star in the constellation Taurus?|Aldebaran
Space - Stars|3|What is the brightest star in the constellation Scorpius?|Antares
Space - Stars|3|What is the brightest star in the constellation Virgo?|Spica
Space - Stars|3|What is the brightest star in the constellation Leo?|Regulus
Space - Stars|3|What is the brightest star in the constellation Cygnus?|Deneb
Space - Stars|3|What is the brightest star in the constellation Aquila?|Altair
Space - Stars|3|What is the name for the three stars Vega, Deneb and Altair together?|Summer Triangle
Space - Stars|3|Which open star cluster in Taurus is also known as the Seven Sisters?|Pleiades
Space - Stars|3|What is the name for the group of seven bright stars in Ursa Major?|The Plough (Big Dipper)
Space - Stars|3|Which constellation is known as the Great Bear?|Ursa Major
Space - Stars|3|Which constellation is known as the Little Bear?|Ursa Minor
Space - Stars|3|Which constellation is known as the Hunter?|Orion
Space - Stars|3|Which constellation contains the Southern Cross?|Crux
Space - Stars|3|How many officially recognised constellations are there?|88
Space - Stars|3|What is the unit equal to the average distance between Earth and the Sun?|Astronomical unit
Space - Stars|4|What unit of distance equals about 3.26 light-years?|Parsec
Space - Stars|4|What is the name for the theory that the universe began from an extremely hot, dense state?|Big Bang
Space - Stars|4|Approximately how old is the universe, in billions of years?|13.8 billion years
Space - Stars|4|Approximately how old is the Sun, in billions of years?|4.6 billion years
Space - Stars|4|What is the name for the faint radiation left over from the early universe?|Cosmic microwave background
Space - Stars|4|What is the name of the supermassive black hole at the centre of the Milky Way?|Sagittarius A*
Space - Stars|4|What is the name of the diagram that plots stars' brightness against temperature?|Hertzsprung-Russell diagram
Space - Stars|4|Which astronomer showed that the universe is expanding, using redshift of galaxies?|Edwin Hubble
Space - Stars|4|What are the two irregular dwarf galaxies visible from the Southern Hemisphere called?|Magellanic Clouds
Space - Stars|4|Which galaxy is the largest member of our Local Group?|Andromeda Galaxy
Space - Stars|4|What is the name for a planet orbiting a star other than the Sun?|Exoplanet
Space - Stars|4|What is the name for the zone around a star where liquid water could exist on a planet?|Habitable zone (Goldilocks zone)
Space - Stars|4|What does the Kármán line mark?|The boundary of space (100 km altitude)
Space - Exploration|1|Who was the first person to walk on the Moon?|Neil Armstrong
Space - Exploration|1|In what year did humans first land on the Moon?|1969
Space - Exploration|2|Who was the second person to walk on the Moon?|Buzz Aldrin
Space - Exploration|2|Who was the first human in space?|Yuri Gagarin
Space - Exploration|2|In what year did Yuri Gagarin become the first human in space?|1961
Space - Exploration|2|Who was the first woman in space?|Valentina Tereshkova
Space - Exploration|2|What was the name of the first artificial satellite, launched in 1957?|Sputnik 1
Space - Exploration|2|Which Apollo mission first landed humans on the Moon?|Apollo 11
Space - Exploration|2|Which Apollo mission suffered an oxygen tank explosion but returned safely in 1970?|Apollo 13
Space - Exploration|2|Which dog became the first animal to orbit Earth in 1957?|Laika
Space - Exploration|2|Which space telescope was launched in 1990 and named after an American astronomer?|Hubble Space Telescope
Space - Exploration|2|Which infrared space telescope was launched on Christmas Day 2021?|James Webb Space Telescope
Space - Exploration|2|Who was the first American to orbit Earth?|John Glenn
Space - Exploration|2|Who was the first American in space?|Alan Shepard
Space - Exploration|3|Who was the first person to perform a spacewalk?|Alexei Leonov
Space - Exploration|3|Who was the first American woman in space?|Sally Ride
Space - Exploration|3|Who was the first British astronaut, flying to the Mir space station in 1991?|Helen Sharman
Space - Exploration|3|Who stayed in lunar orbit while Armstrong and Aldrin walked on the Moon?|Michael Collins
Space - Exploration|3|What was the name of the Apollo 11 lunar module?|Eagle
Space - Exploration|3|What was the name of the Apollo 11 command module?|Columbia
Space - Exploration|3|Which Apollo mission was the last to land on the Moon?|Apollo 17
Space - Exploration|3|How many people walked on the Moon during the Apollo programme?|12
Space - Exploration|3|Which Apollo 17 astronaut was the last to step off the Moon's surface in 1972?|Eugene Cernan
Space - Exploration|3|Which space shuttle broke apart shortly after launch in January 1986?|Challenger
Space - Exploration|3|Which space shuttle broke apart on re-entry in February 2003?|Columbia
Space - Exploration|3|Which was the first space shuttle to fly into space, in 1981?|Columbia
Space - Exploration|3|What was the name of the Soviet space station that orbited from 1986 to 2001?|Mir
Space - Exploration|3|In what year did the first crew arrive on the International Space Station?|2000
Space - Exploration|3|What was the first spacecraft to land softly on the Moon, in 1966?|Luna 9
Space - Exploration|3|Which spacecraft, launched in 1977, became the first to enter interstellar space?|Voyager 1
Space - Exploration|3|Which spacecraft made the first flyby of Pluto in 2015?|New Horizons
Space - Exploration|3|Which NASA rover landed on Mars in February 2021 with the Ingenuity helicopter?|Perseverance
Space - Exploration|3|Which NASA rover landed in Gale Crater on Mars in 2012?|Curiosity
Space - Exploration|3|What was the first rover to drive on Mars, in 1997?|Sojourner
Space - Exploration|3|Which two NASA rovers landed on Mars in January 2004?|Spirit and Opportunity
Space - Exploration|3|Which spacecraft orbited Saturn from 2004 to 2017?|Cassini
Space - Exploration|3|Which European probe landed on Saturn's moon Titan in 2005?|Huygens
Space - Exploration|3|Which European mission landed a probe called Philae on a comet in 2014?|Rosetta
Space - Exploration|3|Which NASA programme aims to return humans to the Moon, named after Apollo's twin sister?|Artemis
Space - Exploration|3|Which country became the first to land near the Moon's south pole, with Chandrayaan-3 in 2023?|India
Space - Exploration|3|Which country landed the first spacecraft on the far side of the Moon, in 2019?|China
Space - Exploration|3|What was the name of the first Chinese astronaut in space, in 2003?|Yang Liwei
Space - Exploration|4|What was the name of the NASA programme between Mercury and Apollo that tested two-person spaceflight?|Gemini
Space - Exploration|4|Which three astronauts died in a cabin fire during a 1967 Apollo test?|Grissom, White and Chaffee
Space - Exploration|4|Which NASA spacecraft deliberately crashed into an asteroid moonlet in 2022 to test planetary defence?|DART
Space - Exploration|4|What was the name of the first reusable orbital rocket booster to land vertically, by SpaceX in 2015?|Falcon 9
Space - Exploration|4|What was the name of NASA's first US space station, launched in 1973?|Skylab
Space - Exploration|4|Who was the first person to fly into space twice?|Gus Grissom
Space - Exploration|4|Which NASA probe became the first to "touch" the Sun by flying through its corona in 2021?|Parker Solar Probe
Space - Exploration|4|Which spacecraft carried the Golden Records with sounds and images from Earth?|Voyager 1 and 2
Space - Exploration|4|What was the first spacecraft to orbit Mercury?|MESSENGER
Space - Exploration|4|What was the name of the first artificial satellite launched by the USA, in 1958?|Explorer 1
Space - Exploration|4|Which space probe made the first flyby of Mars in 1965?|Mariner 4
Space - Exploration|4|Which comet returns about every 76 years and was last seen from Earth in 1986?|Halley's Comet
Space - Exploration|4|Which comet broke apart and crashed into Jupiter in 1994?|Shoemaker-Levy 9
""", 4)
for sub, d, q, a in space:
    b.add(sub, int(d), q, a)

b.write()
