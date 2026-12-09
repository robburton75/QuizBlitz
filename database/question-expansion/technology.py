from qlib import Bank, table

b = Bank("technology_expansion.csv", "Technology")

rows = table("""
Computing|1|Who co-founded Microsoft with Paul Allen?|Bill Gates
Computing|1|Who co-founded Apple with Steve Wozniak and Ronald Wayne?|Steve Jobs
Computing|1|Who founded Facebook in 2004?|Mark Zuckerberg
Computing|1|Who founded Amazon in 1994?|Jeff Bezos
Computing|1|Who co-founded Google with Sergey Brin?|Larry Page
Computing|1|Who invented the World Wide Web in 1989?|Tim Berners-Lee
Computing|2|At which research centre did Tim Berners-Lee invent the World Wide Web?|CERN
Computing|2|In what year did Google launch?|1998
Computing|2|In what year was Apple founded?|1976
Computing|2|In what year was Microsoft founded?|1975
Computing|2|In what year was the first iPhone released?|2007
Computing|2|In what year was the first iPad released?|2010
Computing|2|In what year did YouTube launch?|2005
Computing|2|In what year was Twitter launched?|2006
Computing|2|In what year was Wikipedia launched?|2001
Computing|2|In what year was Windows 95 released?|1995
Computing|2|In what year was Instagram launched?|2010
Computing|2|In what year was ChatGPT publicly released?|2022
Computing|2|What was the original name of Google's search engine project?|BackRub
Computing|2|What was Twitter renamed in 2023?|X
Computing|2|What is the name of Facebook's parent company since 2021?|Meta Platforms
Computing|2|What is the name of Google's parent company since 2015?|Alphabet Inc.
Computing|2|Which company makes the Windows operating system?|Microsoft
Computing|2|Which company makes the macOS operating system?|Apple
Computing|2|Which company develops the Android operating system?|Google
Computing|2|Which open-source operating system kernel was created by Linus Torvalds?|Linux
Computing|2|What is the name of the Linux mascot penguin?|Tux
Computing|2|Which company created the Java programming language?|Sun Microsystems
Computing|2|Who created the Python programming language?|Guido van Rossum
Computing|2|Which comedy group inspired the name of the Python programming language?|Monty Python
Computing|2|Who created the C programming language?|Dennis Ritchie
Computing|2|Who created C++?|Bjarne Stroustrup
Computing|2|Which programming language was created by Brendan Eich in 10 days in 1995?|JavaScript
Computing|2|Which programming language did Apple introduce in 2014 for iOS development?|Swift
Computing|2|Which programming language was developed at Google and released in 2009?|Go
Computing|2|Which programming language is used to style web pages?|CSS
Computing|2|Which language is used to structure web pages?|HTML
Computing|2|Which programming language is named after a 19th-century countess?|Ada
Computing|2|Which 19th-century mathematician is considered the first computer programmer?|Ada Lovelace
Computing|2|Which 19th-century inventor designed the Analytical Engine?|Charles Babbage
Computing|2|Which British mathematician proposed a test for machine intelligence in 1950?|Alan Turing
Computing|2|What is the Turing test designed to assess?|Whether a machine can exhibit human-like intelligence
Computing|2|Which British codebreaking centre was home to Alan Turing in WWII?|Bletchley Park
Computing|2|Which German cipher machine did Bletchley Park codebreakers crack?|Enigma
Computing|2|What was the name of the first programmable electronic digital computer, built at Bletchley Park?|Colossus
Computing|2|Which US computer, completed in 1945, is often called the first general-purpose electronic computer?|ENIAC
Computing|2|Which US Navy rear admiral developed the first compiler?|Grace Hopper
Computing|2|What does "binary" mean in computing?|A base-2 number system using 0 and 1
Computing|2|How many bits are in a byte?|8
Computing|2|How many bytes are in a kilobyte (in the decimal SI definition)?|1,000
Computing|2|How many bytes are in a kibibyte?|1,024
Computing|2|Which unit is 1,000 gigabytes?|Terabyte
Computing|2|Which unit is 1,000 terabytes?|Petabyte
Computing|2|What is the name for malicious software that encrypts files and demands payment?|Ransomware
Computing|2|What is the name for a fake email designed to steal personal information?|Phishing
Computing|2|What is the name for malicious software disguised as legitimate software?|Trojan horse
Computing|2|What is the name for self-replicating malware that spreads across networks?|Worm
Computing|2|What is the name for a network of infected computers controlled remotely?|Botnet
Computing|2|What is the name for a security system that controls network traffic?|Firewall
Computing|2|What is the name for an attack that floods a server with traffic?|Denial-of-service (DDoS) attack
Computing|2|What is two-factor authentication?|Using two different methods to verify identity
Computing|2|What is the name for unwanted bulk email?|Spam
Computing|2|Which Monty Python sketch gave unwanted email its name "spam"?|The Spam sketch
Computing|2|What is the name for the address that identifies a device on a network?|IP address
Computing|2|What is the name for the system that translates domain names into IP addresses?|DNS (Domain Name System)
Computing|2|What does the "s" in HTTPS stand for?|Secure
Computing|2|What is the name for the small data files websites store on your computer?|Cookies
Computing|2|What is the name for a program that browses the web automatically to index pages?|Web crawler (spider)
Computing|2|What is the name for the first page of a website?|Home page
Computing|2|What does a "404" error mean?|Page not found
Computing|2|What is the name for storing data on remote servers accessed via the internet?|Cloud computing
Computing|2|What is the name for the brain of the computer that executes instructions?|CPU (processor)
Computing|2|What is the name for a computer's main circuit board?|Motherboard
Computing|2|What is the name for a chip specialised in rendering images?|GPU (graphics processing unit)
Computing|2|What is the name for a storage device with no moving parts?|SSD (solid-state drive)
Computing|2|What is the name for a computer's permanent firmware that starts it up, replaced by UEFI?|BIOS
Computing|2|What did Moore's Law predict doubles about every two years?|The number of transistors on a chip
Computing|2|Who formulated Moore's Law?|Gordon Moore
Computing|2|Which company did Gordon Moore co-found?|Intel
Computing|2|Which company makes the Ryzen processors?|AMD
Computing|2|Which company makes the GeForce graphics cards?|Nvidia
Computing|2|Which Taiwanese company is the world's largest contract chipmaker?|TSMC
Computing|2|Which British company designs the chip architecture used in most smartphones?|Arm
Computing|2|In which city is Arm headquartered?|Cambridge
Computing|2|Which British computer was released in 1982 with rubber keys by Sinclair?|ZX Spectrum
Computing|2|Which British computer was made for a BBC literacy project in 1981?|BBC Micro
Computing|2|Which cheap credit-card-sized British computer was launched in 2012?|Raspberry Pi
Computing|2|Which 8-bit home computer was the best-selling computer model of all time?|Commodore 64
Computing|2|Which Apple computer was launched with a famous "1984" TV advert?|Macintosh
Computing|2|Which company made the first commercially successful personal computer, the IBM PC — what does IBM stand for?|International Business Machines
Computing|2|Which Xerox research centre pioneered the graphical user interface?|Xerox PARC
Computing|2|Who invented the computer mouse?|Douglas Engelbart
Computing|2|What does "QWERTY" refer to?|The standard keyboard layout (first six letters)
Computing|2|Which keyboard shortcut copies text on Windows?|Ctrl + C
Computing|2|Which keyboard shortcut undoes on Windows?|Ctrl + Z
Computing|2|Which keyboard shortcut pastes on Windows?|Ctrl + V
Computing|2|Which key combination opens Task Manager options on Windows?|Ctrl + Alt + Delete
Computing|2|What is the name of Apple's voice assistant?|Siri
Computing|2|What is the name of Amazon's voice assistant?|Alexa
Computing|2|What is the name of Microsoft's discontinued voice assistant named after a Halo character?|Cortana
Computing|2|What is the name of Microsoft's web browser that replaced Internet Explorer?|Microsoft Edge
Computing|2|What is the name of Google's web browser?|Chrome
Computing|2|What is the name of Apple's web browser?|Safari
Computing|2|Which open-source browser is made by Mozilla?|Firefox
Computing|2|Which was the first widely used graphical web browser, released in 1993?|Mosaic
Computing|2|Which web browser dominated the mid-1990s before Internet Explorer?|Netscape Navigator
Computing|2|What is the name of Microsoft's spreadsheet program?|Excel
Computing|2|What is the name of Microsoft's presentation program?|PowerPoint
Computing|2|What is the name of Apple's video-calling app?|FaceTime
Computing|2|What is the name of Microsoft's console brand?|Xbox
Computing|2|What is the name of Sony's games console brand?|PlayStation
Computing|2|What is the name of Nintendo's hybrid console released in 2017?|Nintendo Switch
Computing|2|What was the name of Apple's portable music player launched in 2001?|iPod
Computing|2|What was the name of Sony's portable cassette player launched in 1979?|Walkman
Computing|2|What was the name of the Canadian smartphone with a physical keyboard, popular in the 2000s?|BlackBerry
Computing|2|Which Finnish company dominated mobile phones in the early 2000s?|Nokia
Computing|2|Which Nokia phone was famous for being nearly indestructible and the Snake game?|Nokia 3310
Computing|2|What was the first text message sent in 1992?|"Merry Christmas"
Computing|2|Who sent the first email between computers on a network?|Ray Tomlinson
Computing|2|Which symbol did Ray Tomlinson choose to separate user and host in email addresses?|The "at" sign (@)
Computing|2|What was the precursor network of the internet, funded by the US Department of Defense?|ARPANET
Computing|2|What is the name for an online video-game streaming platform owned by Amazon?|Twitch
Computing|2|What is the name for a person who creates content for YouTube?|YouTuber
Computing|2|What is the name for a digital currency that uses blockchain, created by Satoshi Nakamoto?|Bitcoin
Computing|2|In what year was Bitcoin launched?|2009
Computing|2|What is the name for a unique digital token on a blockchain, popular in 2021?|NFT (non-fungible token)
Computing|2|What is the name for AI that generates text, images or audio?|Generative AI
Computing|2|What is "LLM" short for in AI?|Large language model
Computing|2|Which company created ChatGPT?|OpenAI
Computing|2|Which company created the Claude AI assistant?|Anthropic
Computing|2|Which Google AI company's program AlphaGo beat a Go world champion in 2016?|DeepMind
Computing|2|Which IBM computer beat Garry Kasparov at chess in 1997?|Deep Blue
Computing|2|Which IBM computer won the quiz show Jeopardy! in 2011?|Watson
Computing|2|What is the term for a computer system modelled on the human brain's neurons?|Neural network
Computing|2|What is the term for an AI producing confident but false information?|Hallucination
Computing|2|Which Czech word, meaning "forced labour", gave us "robot"?|Robota
Computing|2|Which Czech playwright introduced the word "robot" in his play R.U.R.?|Karel Čapek
Computing|2|Which science fiction author wrote the Three Laws of Robotics?|Isaac Asimov
Inventions|1|Who is credited with inventing the telephone in 1876?|Alexander Graham Bell
Inventions|1|Who invented the light bulb in a commercially practical form in 1879?|Thomas Edison (and Joseph Swan)
Inventions|2|Who invented the phonograph?|Thomas Edison
Inventions|2|Who invented the alternating current induction motor?|Nikola Tesla
Inventions|2|Who invented radio transmission across the Atlantic in 1901?|Guglielmo Marconi
Inventions|2|Who invented the printing press with movable type in Europe?|Johannes Gutenberg
Inventions|2|Who invented the steam engine improvements that drove the Industrial Revolution?|James Watt
Inventions|2|Who built the first successful steam locomotive "Rocket"?|George and Robert Stephenson
Inventions|2|Who made the first powered aeroplane flight in 1903?|The Wright brothers
Inventions|2|Where did the Wright brothers make their first powered flight?|Kitty Hawk, North Carolina
Inventions|2|Who invented the jet engine in Britain?|Frank Whittle
Inventions|2|Who invented the hovercraft?|Christopher Cockerell
Inventions|2|Who invented the bagless vacuum cleaner?|James Dyson
Inventions|2|Who invented the cat's eye road reflector?|Percy Shaw
Inventions|2|Who invented the pneumatic tyre for bicycles in 1888?|John Boyd Dunlop
Inventions|2|Who invented the first practical motor car in 1885?|Karl Benz
Inventions|2|Who introduced the moving assembly line for car production?|Henry Ford
Inventions|2|Which Ford car was the first mass-produced affordable car?|Model T
Inventions|2|Who invented the diesel engine?|Rudolf Diesel
Inventions|2|Who first publicly demonstrated a working television system in 1926?|John Logie Baird
Inventions|2|Who invented the electric battery (voltaic pile)?|Alessandro Volta
Inventions|2|Who invented the lightning rod?|Benjamin Franklin
Inventions|2|Who invented the telegraph code of dots and dashes?|Samuel Morse
Inventions|2|Who invented dynamite?|Alfred Nobel
Inventions|2|Who invented the cotton gin?|Eli Whitney
Inventions|2|Who invented the spinning jenny?|James Hargreaves
Inventions|2|Who invented the flying shuttle?|John Kay
Inventions|2|Who invented the safety lamp for miners?|Humphry Davy
Inventions|2|Who invented the revolver?|Samuel Colt
Inventions|2|Who invented the machine gun in 1884, firing automatically?|Hiram Maxim
Inventions|2|Who invented the sewing machine with a lockstitch, patented in 1846?|Elias Howe
Inventions|2|Who invented the ballpoint pen?|László Bíró
Inventions|2|Who invented the World Wide Web?|Tim Berners-Lee
Inventions|2|Who invented the zip fastener's modern form?|Gideon Sundback
Inventions|2|Who invented the first practical typewriter?|Christopher Latham Sholes
Inventions|2|Who invented the stethoscope?|René Laennec
Inventions|2|Who invented the thermometer with a mercury scale, giving his name to a scale?|Daniel Gabriel Fahrenheit
Inventions|2|Who invented the barometer?|Evangelista Torricelli
Inventions|2|Which Dutch microscopist was the first to observe bacteria?|Antonie van Leeuwenhoek
Inventions|2|Who invented the reflecting telescope?|Isaac Newton
Inventions|2|Who published the first widely recognised periodic table in 1869?|Dmitri Mendeleev
Inventions|2|Who invented the polio vaccine (injected)?|Jonas Salk
Inventions|2|Who developed the smallpox vaccine?|Edward Jenner
Inventions|2|Who discovered penicillin?|Alexander Fleming
Inventions|2|Who invented the frozen food process using flash freezing?|Clarence Birdseye
Inventions|2|Who invented the microwave oven after noticing a melted chocolate bar?|Percy Spencer
Inventions|2|Who invented the Rubik's Cube?|Ernő Rubik
Inventions|2|Who invented the game Tetris?|Alexey Pajitnov
Inventions|2|Who invented the Post-it note adhesive?|Spencer Silver (with Art Fry)
Inventions|2|Who founded the Lego company?|Ole Kirk Christiansen
Inventions|2|Who invented the Pluto Platter, forerunner of the Frisbee?|Walter Frederick Morrison
Inventions|2|Who invented the Kevlar fibre?|Stephanie Kwolek
Inventions|2|Who invented the windscreen wiper?|Mary Anderson
Inventions|2|Who invented the dishwasher?|Josephine Cochrane
Inventions|2|Who invented the paper bag machine for flat-bottomed bags?|Margaret Knight
Inventions|2|Who invented the frequency-hopping technology behind Wi-Fi, also a Hollywood actress?|Hedy Lamarr
Inventions|2|Which American inventor patented a three-position traffic signal in 1923?|Garrett Morgan
Inventions|2|Who invented the Global Positioning System's satellite network — which country's military built GPS?|-
Inventions|2|Which country's military developed GPS?|United States
Inventions|2|Which country launched the first artificial satellite, Sputnik 1?|Soviet Union
Inventions|2|What was invented in China during the Han dynasty, traditionally credited to Cai Lun?|Paper
Inventions|2|Which four great inventions of ancient China are traditionally listed?|Paper, printing, gunpowder and the compass
Inventions|2|Which ancient civilisation invented the wheel around 3500 BC?|Mesopotamia (Sumerians)
Inventions|2|Which ancient Greek device is considered an early analogue computer?|Antikythera mechanism
Inventions|2|Which ancient Greek inventor gave his name to a water-lifting screw?|Archimedes
Inventions|2|What was the first commercially available video game console, released in 1972?|Magnavox Odyssey
Inventions|2|What was the first commercially successful arcade video game?|Pong
Inventions|2|Which company released Pong?|Atari
Inventions|2|Which Japanese company created Pac-Man?|Namco
Inventions|2|Which Japanese company created Space Invaders?|Taito
Inventions|2|Which handheld console launched by Nintendo in 1989 came bundled with Tetris?|Game Boy
Inventions|2|Which Sega mascot is a blue hedgehog?|Sonic the Hedgehog
Inventions|2|Which Nintendo character is a plumber?|Mario
Inventions|2|What was Mario's original name in Donkey Kong?|Jumpman
Inventions|2|Who created Mario and Zelda?|Shigeru Miyamoto
Inventions|2|What is the name of the princess in The Legend of Zelda?|Zelda
Inventions|2|What is the name of the hero in The Legend of Zelda?|Link
Inventions|2|Which block-building game was created by Markus Persson?|Minecraft
Inventions|2|Which company bought Minecraft in 2014?|Microsoft
Inventions|2|Which company makes the Fortnite game?|Epic Games
Inventions|2|Which game series features Lara Croft?|Tomb Raider
Inventions|2|Which game series features Master Chief?|Halo
Inventions|2|Which game series features Kratos?|God of War
Inventions|2|Which game series is set in Los Santos and Liberty City?|Grand Theft Auto
Inventions|2|Which Scottish company created Grand Theft Auto?|Rockstar North (originally DMA Design)
Inventions|2|Which game features creatures caught in Poké Balls?|Pokémon
Inventions|2|Which Pokémon is number 1 in the National Pokédex?|Bulbasaur
Inventions|2|Which electric mouse is the mascot of Pokémon?|Pikachu
Inventions|2|Which life-simulation game series was created by Will Wright?|The Sims
Inventions|2|Which game was released in 2016 using augmented reality to catch Pokémon?|Pokémon Go
Inventions|2|Which multiplayer online game set in Azeroth was released in 2004?|World of Warcraft
Inventions|2|Which football video game series was renamed EA Sports FC in 2023?|FIFA
Engineering|2|Which engineer designed the Clifton Suspension Bridge and the SS Great Britain?|Isambard Kingdom Brunel
Engineering|2|Which railway did Brunel engineer between London and Bristol?|Great Western Railway
Engineering|2|Which engineer designed the iron tower built for the 1889 Paris World's Fair?|Gustave Eiffel
Engineering|2|Which engineer built the London sewer system after the "Great Stink"?|Joseph Bazalgette
Engineering|2|Which Scottish engineer built many roads, canals and bridges, nicknamed the "Colossus of Roads"?|Thomas Telford
Engineering|2|Which tunnel connects England and France under the sea?|Channel Tunnel
Engineering|2|In what year did the Channel Tunnel open?|1994
Engineering|2|Which canal connects the Mediterranean and the Red Sea?|Suez Canal
Engineering|2|Which canal connects the Atlantic and Pacific oceans?|Panama Canal
Engineering|2|Which supersonic airliner flew from 1976 to 2003?|Concorde
Engineering|2|What is the largest passenger airliner ever built?|Airbus A380
Engineering|2|Which Boeing airliner was nicknamed the "Jumbo Jet"?|Boeing 747
Engineering|2|What was the name of the British airship that crashed in 1930?|R101
Engineering|2|What was the name of the German airship that burned in New Jersey in 1937?|Hindenburg
Engineering|2|What was the name of the first nuclear-powered submarine?|USS Nautilus
Engineering|2|Which Japanese high-speed train began service in 1964?|Shinkansen (bullet train)
Engineering|2|Which British steam locomotive was the first to officially reach 100 mph?|Flying Scotsman
Engineering|2|Which British steam locomotive holds the world speed record for steam at 126 mph?|Mallard
Engineering|2|Which car set the land speed record of 763 mph in 1997?|ThrustSSC
Engineering|2|Which British driver set the world land speed record in ThrustSSC?|Andy Green
Engineering|2|Which British car was designed by Alec Issigonis and launched in 1959?|Mini
Engineering|2|Which German car was known as the "People's Car"?|Volkswagen Beetle
Engineering|2|Which Italian company makes cars with a prancing horse badge?|Ferrari
Engineering|2|Which Italian company makes cars with a raging bull badge?|Lamborghini
Engineering|2|Which British car company's badge has a "Spirit of Ecstasy" mascot?|Rolls-Royce
Engineering|2|Which German car brand's badge has four interlocking rings?|Audi
Engineering|2|Which Japanese car brand's badge represents the Pleiades star cluster?|Subaru
Engineering|2|Which car company produced the DeLorean in Northern Ireland?|DeLorean Motor Company
Engineering|2|Which electric car company is led by Elon Musk?|Tesla
Engineering|2|Which spaceflight company was founded by Elon Musk in 2002?|SpaceX
Engineering|2|Which spaceflight company was founded by Jeff Bezos?|Blue Origin
Engineering|2|What is the name of SpaceX's reusable rocket first flown in 2010?|Falcon 9
Engineering|2|What is the name of SpaceX's satellite internet constellation?|Starlink
Engineering|2|Which telescope launched in 2021 as Hubble's successor?|James Webb Space Telescope
Engineering|2|What is the name of the giant particle collider at CERN?|Large Hadron Collider
Engineering|2|Which particle was confirmed at CERN in 2012?|Higgs boson
Engineering|2|What is the name of the tallest building in the world, in Dubai?|Burj Khalifa
Engineering|2|What is the name of the dam on the Yangtze, the world's largest power station?|Three Gorges Dam
Engineering|2|Which US dam on the Colorado River was completed in 1936?|Hoover Dam
Engineering|2|Which bridge in San Francisco is painted "International Orange"?|Golden Gate Bridge
Engineering|2|Which Scottish bridge is a famous red cantilever railway bridge?|Forth Bridge
Engineering|2|Which London bridge opens to let ships pass?|Tower Bridge
Engineering|2|Which London footbridge was nicknamed "the wobbly bridge"?|Millennium Bridge
Engineering|2|Which London Ferris wheel opened in 2000?|London Eye
Engineering|2|Which building in Paris has its pipes and services on the outside?|Centre Pompidou
Engineering|2|What is the name of the world's first underground railway, opened in 1863?|Metropolitan Railway (London Underground)
Engineering|2|Which London Underground line is coloured red on the map?|Central line
Engineering|2|Which London Underground line is coloured yellow on the map?|Circle line
Engineering|2|Which London Underground line is coloured black on the map?|Northern line
Engineering|2|Which London Underground line is coloured brown on the map?|Bakerloo line
Engineering|2|Which London Underground line is coloured light blue on the map?|Victoria line
Engineering|2|Which London Underground line is coloured dark blue on the map?|Piccadilly line
Engineering|2|Which London Underground line is coloured green on the map?|District line
Engineering|2|Which London Underground line is coloured pink on the map?|Hammersmith & City line
Engineering|2|Which London Underground line is coloured grey on the map?|Jubilee line
Engineering|2|Which London Underground line is coloured maroon on the map?|Metropolitan line
Engineering|2|Which London Underground line is coloured turquoise on the map?|Waterloo & City line
Engineering|2|Which London rail line opened in 2022 named after a monarch?|Elizabeth line
Engineering|2|Who designed the famous London Underground diagrammatic map in 1931?|Harry Beck
Engineering|2|Which British engineer designed the Spitfire?|R. J. Mitchell
Engineering|2|Which British engineer invented the bouncing bomb?|Barnes Wallis
Engineering|2|Which RAF squadron flew the bouncing bomb raid?|617 Squadron (the Dambusters)
Engineering|2|Which British aircraft was the first jet airliner to enter service, in 1952?|de Havilland Comet
Engineering|2|Which British jump jet could take off vertically?|Harrier
""", 4)
for sub, d, q, a in rows:
    if a == "-" or "—" in q:
        continue
    b.add(sub, int(d), q, a)

b.write()
