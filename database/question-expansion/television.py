from qlib import Bank, table

b = Bank("television_expansion.csv", "Television")

# character | show | difficulty
chars = table("""
Basil Fawlty|Fawlty Towers|1
Manuel|Fawlty Towers|1
Sybil Fawlty|Fawlty Towers|2
Del Boy Trotter|Only Fools and Horses|1
Rodney Trotter|Only Fools and Horses|1
Trigger|Only Fools and Horses|1
Boycie|Only Fools and Horses|2
Uncle Albert|Only Fools and Horses|2
Captain Mainwaring|Dad's Army|1
Lance Corporal Jones|Dad's Army|1
Private Pike|Dad's Army|2
Private Frazer|Dad's Army|2
Victor Meldrew|One Foot in the Grave|1
Hyacinth Bucket|Keeping Up Appearances|1
Edmund Blackadder|Blackadder|1
Baldrick|Blackadder|1
Rimmer|Red Dwarf|2
Dave Lister|Red Dwarf|2
Kryten|Red Dwarf|2
Edina Monsoon|Absolutely Fabulous|1
Patsy Stone|Absolutely Fabulous|2
Father Ted Crilly|Father Ted|1
Father Dougal McGuire|Father Ted|1
Mrs Doyle|Father Ted|2
David Brent|The Office (UK)|1
Gareth Keenan|The Office (UK)|2
Michael Scott|The Office (US)|1
Dwight Schrute|The Office (US)|1
Jim Halpert|The Office (US)|1
Alan Partridge|I'm Alan Partridge|1
Mark Corrigan and Jeremy Usborne|Peep Show|2
Bernard Black|Black Books|2
Roy and Moss|The IT Crowd|2
Malcolm Tucker|The Thick of It|2
Nessa Jenkins|Gavin & Stacey|2
Smithy|Gavin & Stacey|2
Brent's rival Neil Godwin — skip|-|9
Tim Canterbury|The Office (UK)|2
Dorothy Zbornak|The Golden Girls|2
Blanche Devereaux|The Golden Girls|2
Rose Nylund|The Golden Girls|2
Sam Malone|Cheers|2
Frasier Crane|Cheers|2
Norm Peterson|Cheers|2
Niles Crane|Frasier|1
Daphne Moon|Frasier|2
Martin Crane|Frasier|2
Rachel Green|Friends|1
Ross Geller|Friends|1
Monica Geller|Friends|1
Chandler Bing|Friends|1
Joey Tribbiani|Friends|1
Phoebe Buffay|Friends|1
Gunther|Friends|2
Jerry Seinfeld (as himself)|Seinfeld|1
Cosmo Kramer|Seinfeld|1
George Costanza|Seinfeld|1
Elaine Benes|Seinfeld|1
Sheldon Cooper|The Big Bang Theory|1
Leonard Hofstadter|The Big Bang Theory|1
Penny|The Big Bang Theory|1
Ted Mosby|How I Met Your Mother|1
Barney Stinson|How I Met Your Mother|1
Leslie Knope|Parks and Recreation|1
Ron Swanson|Parks and Recreation|1
Jake Peralta|Brooklyn Nine-Nine|1
Captain Raymond Holt|Brooklyn Nine-Nine|2
Liz Lemon|30 Rock|2
Jack Donaghy|30 Rock|2
Hawkeye Pierce|M*A*S*H|2
Radar O'Reilly|M*A*S*H|2
Arthur "Fonzie" Fonzarelli|Happy Days|2
Archie Bunker|All in the Family|3
Lucy Ricardo|I Love Lucy|2
Tony Soprano|The Sopranos|1
Walter White|Breaking Bad|1
Jesse Pinkman|Breaking Bad|1
Saul Goodman|Breaking Bad and Better Call Saul|1
Don Draper|Mad Men|1
Peggy Olson|Mad Men|2
Jimmy McNulty|The Wire|2
Omar Little|The Wire|2
Fox Mulder|The X-Files|1
Dana Scully|The X-Files|1
Dale Cooper|Twin Peaks|2
Laura Palmer|Twin Peaks|2
Jack Bauer|24|1
Jack Shephard|Lost|2
Gregory House|House|1
Meredith Grey|Grey's Anatomy|1
J.D. (John Dorian)|Scrubs|2
Josiah Bartlet|The West Wing|2
Josh Lyman|The West Wing|3
Frank Underwood|House of Cards|2
Carrie Mathison|Homeland|2
Buffy Summers|Buffy the Vampire Slayer|1
Eleven|Stranger Things|1
Jim Hopper|Stranger Things|2
Dustin Henderson|Stranger Things|2
Daenerys Targaryen|Game of Thrones|1
Jon Snow|Game of Thrones|1
Tyrion Lannister|Game of Thrones|1
Cersei Lannister|Game of Thrones|1
Arya Stark|Game of Thrones|1
Rick Grimes|The Walking Dead|1
Daryl Dixon|The Walking Dead|2
Dexter Morgan|Dexter|1
Logan Roy|Succession|2
Kendall Roy|Succession|2
Ted Lasso|Ted Lasso|1
Roy Kent|Ted Lasso|2
Villanelle|Killing Eve|1
Eve Polastri|Killing Eve|2
Ted Hastings|Line of Duty|1
Steve Arnott|Line of Duty|2
Kate Fleming|Line of Duty|2
Tommy Shelby|Peaky Blinders|1
Arthur Shelby|Peaky Blinders|2
Polly Gray|Peaky Blinders|2
Ross Poldark|Poldark|1
Lady Mary Crawley|Downton Abbey|1
Mr Carson|Downton Abbey|2
Violet Crawley, Dowager Countess|Downton Abbey|1
Sister Julienne|Call the Midwife|2
Jimmy Nesbitt's character Adam Williams — skip|-|9
DCI Jane Tennison|Prime Suspect|2
DCI Tom Barnaby|Midsomer Murders|2
Inspector Jack Frost|A Touch of Frost|2
DCI Gene Hunt|Life on Mars|1
Sam Tyler|Life on Mars|2
DI Alec Hardy|Broadchurch|2
DS Ellie Miller|Broadchurch|2
John Luther|Luther|1
DI Robbie Lewis|Lewis|2
Jessica Fletcher|Murder, She Wrote|1
Columbo|Columbo|1
Jim Rockford|The Rockford Files|3
Thomas Magnum|Magnum, P.I.|2
Kojak|Kojak|2
Hannibal Smith|The A-Team|2
B.A. Baracus|The A-Team|1
Michael Knight|Knight Rider|1
KITT|Knight Rider|1
Mitch Buchannon|Baywatch|2
J.R. Ewing|Dallas|1
Alexis Carrington|Dynasty|2
Dot Cotton|EastEnders|1
Phil Mitchell|EastEnders|1
Peggy Mitchell|EastEnders|2
Den Watts|EastEnders|2
Pat Butcher|EastEnders|2
Ian Beale|EastEnders|1
Ken Barlow|Coronation Street|1
Rita Sullivan|Coronation Street|2
Hilda Ogden|Coronation Street|2
Bet Lynch|Coronation Street|2
Jack and Vera Duckworth|Coronation Street|2
Roy Cropper|Coronation Street|2
Gail Platt|Coronation Street|2
Zak Dingle|Emmerdale|2
Harold Bishop|Neighbours|2
Scott and Charlene|Neighbours|2
Alf Stewart|Home and Away|2
Jim Bergerac|Bergerac|2
Hetty Wainthropp|Hetty Wainthropp Investigates|3
Lovejoy|Lovejoy|2
Arthur Daley|Minder|2
Compo|Last of the Summer Wine|2
Norman Stanley Fletcher|Porridge|2
Frank Spencer|Some Mothers Do 'Ave 'Em|1
Arkwright|Open All Hours|2
Rigsby|Rising Damp|2
Tom and Barbara Good|The Good Life|2
Margo and Jerry Leadbetter|The Good Life|2
Reggie Perrin|The Fall and Rise of Reginald Perrin|3
Sir Humphrey Appleby|Yes Minister|2
Jim Hacker|Yes Minister|2
René Artois|'Allo 'Allo!|1
Mr Humphries|Are You Being Served?|2
Ben Harper|My Family|2
Jim Royle|The Royle Family|1
Vicky Pollard|Little Britain|1
Lou and Andy|Little Britain|2
Catherine Tate's character Lauren Cooper|The Catherine Tate Show|2
Alan Harper|Two and a Half Men|2
Kevin the Teenager|Harry Enfield and Chums|2
Ali G|Da Ali G Show|2
Brian Potter|Phoenix Nights|2
Gavin Shipman|Gavin & Stacey|1
Kenny Powers — skip|-|9
Will McKenzie|The Inbetweeners|1
Jay Cartwright|The Inbetweeners|1
Mrs Brown (Agnes Brown)|Mrs. Brown's Boys|1
Del Boy's van brand Reliant Regal — skip|-|9
Doc Martin (Martin Ellingham)|Doc Martin|1
Sergeant Wilson|Dad's Army|2
Private Godfrey|Dad's Army|3
Lucy Ricardo — dup|-|9
Homer Simpson|The Simpsons|1
Bart Simpson|The Simpsons|1
Mr Burns|The Simpsons|1
Ned Flanders|The Simpsons|1
Apu Nahasapeemapetilon|The Simpsons|2
Peter Griffin|Family Guy|1
Stewie Griffin|Family Guy|1
Eric Cartman|South Park|1
Kenny McCormick|South Park|1
Bender|Futurama|1
Philip J. Fry|Futurama|2
Hank Hill|King of the Hill|2
Bob Belcher|Bob's Burgers|2
Rick Sanchez|Rick and Morty|1
BoJack Horseman|BoJack Horseman|2
Fred Flintstone|The Flintstones|1
George Jetson|The Jetsons|2
Scooby-Doo|Scooby-Doo, Where Are You!|1
SpongeBob SquarePants|SpongeBob SquarePants|1
Patrick Star|SpongeBob SquarePants|1
Squidward Tentacles|SpongeBob SquarePants|1
Bluey Heeler|Bluey|1
Bandit Heeler|Bluey|2
Peppa Pig|Peppa Pig|1
George Pig|Peppa Pig|1
Fireman Sam|Fireman Sam|1
Postman Pat|Postman Pat|1
Bob the Builder|Bob the Builder|1
Wallace and Gromit — skip|-|9
Zippy, George and Bungle|Rainbow|1
Dipsy, Tinky Winky, Laa-Laa and Po|Teletubbies|1
Iggle Piggle|In the Night Garden|1
Mr Benn|Mr Benn|2
Bagpuss|Bagpuss|1
Dougal the dog|The Magic Roundabout|2
Zebedee|The Magic Roundabout|2
Windy Miller|Camberwick Green|3
Captain Pugwash|Captain Pugwash|2
Pingu|Pingu|1
Danger Mouse|Danger Mouse|1
Penfold|Danger Mouse|2
Count Duckula|Count Duckula|2
SuperTed|SuperTed|2
Henry's Cat — skip|-|9
Morph|Take Hart|2
Gordon the Gopher|Going Live! — skip|9
Basil Brush|The Basil Brush Show|1
Sooty and Sweep|The Sooty Show|1
Orville the duck|The Keith Harris Show|3
Jeff Tracy|Thunderbirds|2
Lady Penelope|Thunderbirds|1
Captain Scarlet|Captain Scarlet and the Mysterons|2
Mr Spock|Star Trek|1
Captain James T. Kirk|Star Trek|1
Captain Jean-Luc Picard|Star Trek: The Next Generation|1
Data|Star Trek: The Next Generation|2
Captain Kathryn Janeway|Star Trek: Voyager|2
Kermit the Frog|The Muppet Show|1
Miss Piggy|The Muppet Show|1
Statler and Waldorf|The Muppet Show|2
Big Bird|Sesame Street|1
Cookie Monster|Sesame Street|1
Oscar the Grouch|Sesame Street|1
Elmo|Sesame Street|1
The Doctor|Doctor Who|1
Davros|Doctor Who|2
K9|Doctor Who|2
Captain Jack Harkness|Doctor Who and Torchwood|2
Jed Bartlet — dup|-|9
Carrie Bradshaw|Sex and the City|1
Samantha Jones|Sex and the City|2
Lorelai Gilmore|Gilmore Girls|2
Bree Van de Kamp|Desperate Housewives|2
Blair Waldorf|Gossip Girl|2
Ryan Atwood|The O.C.|2
Will Smith (as himself)|The Fresh Prince of Bel-Air|1
Carlton Banks|The Fresh Prince of Bel-Air|1
Steve Urkel|Family Matters|2
Zack Morris|Saved by the Bell|2
Doogie Howser|Doogie Howser, M.D.|2
Al Bundy|Married... with Children|2
Malcolm|Malcolm in the Middle|1
Hal|Malcolm in the Middle|2
Tony Soprano's psychiatrist Dr Melfi|The Sopranos|2
Wednesday Addams|Wednesday|1
Joel Miller|The Last of Us|1
Carmy Berzatto|The Bear|2
Mark Scout|Severance|2
Rhaenyra Targaryen|House of the Dragon|2
Beth Harmon|The Queen's Gambit|1
Rachel Weisz's — skip|-|9
Gi-hun (Player 456)|Squid Game|1
Professor (Sergio Marquina)|Money Heist|2
Nate Jacobs|Euphoria|3
Rue Bennett|Euphoria|2
Rose Matafeo — skip|-|9
Bridget Jones — skip|-|9
Daphne Bridgerton|Bridgerton|1
John Dutton|Yellowstone|2
Homelander|The Boys|1
Butcher|The Boys|2
Geralt of Rivia|The Witcher|1
The Mandalorian (Din Djarin)|The Mandalorian|1
Grogu|The Mandalorian|1
Logan Roy — dup|-|9
Moira Rose|Schitt's Creek|1
Kim Wexler|Better Call Saul|2
Otis Milburn|Sex Education|2
Dr Jean Milburn|Sex Education|2
Shiv Roy|Succession|2
Nick Brody|Homeland|3
Selina Meyer|Veep|2
Marge Gunderson — skip|-|9
Lorne Malvo|Fargo|3
Rust Cohle|True Detective|2
Nucky Thompson|Boardwalk Empire|2
Tommy Shelby's horse — skip|-|9
Jamie Fraser|Outlander|1
Uhtred of Bebbanburg|The Last Kingdom|2
Ragnar Lothbrok|Vikings|1
Paul Hollywood — skip|-|9
Spike|Buffy the Vampire Slayer|2
Mr Bean|Mr. Bean|1
Hank Moody|Californication|3
""", 3)
for ch, show, d in chars:
    if show == "-" or d == "9" or "skip" in show:
        continue
    c = ch
    if "(" in c and not c.startswith(("J.D.", "Professor", "The Mandalorian", "Mrs Brown", "Doc Martin", "Gi-hun")):
        c = c[:c.index("(")].strip()
    plural = " and " in c or ("," in c and "Countess" not in c)
    verb = "do" if plural else "does"
    if "Simpsons" in show or show in ("Family Guy", "South Park", "Futurama", "King of the Hill", "Bob's Burgers", "Rick and Morty", "BoJack Horseman", "The Flintstones", "The Jetsons", "SpongeBob SquarePants", "Bluey", "Peppa Pig", "Danger Mouse", "Count Duckula", "Pingu", "Scooby-Doo, Where Are You!"):
        q = f"In which animated TV series {verb} {c} appear?"
    else:
        q = f"In which TV series {verb} the character{'s' if plural else ''} {c} appear?"
    b.add("Characters", int(d), q, show)

# show | fictional setting | difficulty
settings = table("""
Coronation Street|Weatherfield|1
EastEnders|Walford|1
Emmerdale|Yorkshire Dales village of Emmerdale|9
Neighbours|Erinsborough (Ramsay Street)|2
Home and Away|Summer Bay|1
Brookside|Liverpool|2
Hollyoaks|Chester|2
Only Fools and Horses|Peckham|1
Dad's Army|Walmington-on-Sea|2
Fawlty Towers|Torquay|1
Last of the Summer Wine|Holmfirth|2
Gavin & Stacey|Barry Island|1
Doc Martin|Portwenn|2
The Vicar of Dibley|Dibley|1
Father Ted|Craggy Island|1
Ballykissangel|Ballykissangel|9
Heartbeat|Aidensfield|2
Twin Peaks|Twin Peaks, Washington|9
The Office (UK)|Slough|1
The Office (US)|Scranton, Pennsylvania|1
Parks and Recreation|Pawnee, Indiana|2
The Simpsons|Springfield|1
South Park|South Park, Colorado|1
Family Guy|Quahog, Rhode Island|2
Cheers|Boston|1
Frasier|Seattle|1
Friends|New York City|1
Seinfeld|New York City|1
Breaking Bad|Albuquerque, New Mexico|1
The Wire|Baltimore|1
The Sopranos|New Jersey|1
Stranger Things|Hawkins, Indiana|1
Gilmore Girls|Stars Hollow|2
Desperate Housewives|Wisteria Lane|1
Peaky Blinders|Birmingham|1
Downton Abbey|Yorkshire|2
Broadchurch|Dorset|2
Happy Valley|Calder Valley, West Yorkshire|2
Shetland|Shetland Islands|1
Line of Duty|AC-12 (anti-corruption unit)|9
Balamory|Balamory|1
Postman Pat|Greendale|1
Fireman Sam|Pontypandy|1
Trumpton|Trumpton|9
Ted Lasso|AFC Richmond|9
Schitt's Creek|Schitt's Creek|9
Northern Exposure|Cicely, Alaska|3
Dallas|Southfork Ranch|1
Happy Days|Milwaukee|2
M*A*S*H|Korea|1
Baywatch|Los Angeles County beaches|9
Lost|A mysterious island|9
Derry Girls|Derry (Londonderry)|1
Shameless|Chatsworth Estate, Manchester|2
The Royle Family|Manchester|2
The Inbetweeners|Rudge Park Comprehensive|2
Grange Hill|Grange Hill School|9
Waterloo Road|Waterloo Road school|9
Bergerac|Jersey|1
Hamish Macbeth|Lochdubh|3
Monarch of the Glen|Glenbogle|3
Call the Midwife|Poplar, East London|2
Poldark|Cornwall|1
Yellowstone|Montana|2
The Wonder Years|Suburban America|9
Wednesday|Nevermore Academy|1
Sex Education|Moordale|2
Hustle — skip|-|9
""", 3)
for show, place, d in settings:
    if d == "9" or place == "-":
        continue
    b.add("Settings", int(d), f"Where is the TV series '{show}' set?", place)

facts = table("""
Shows|1|Which BBC sci-fi series features a time machine called the TARDIS?|Doctor Who
Shows|2|What does TARDIS stand for?|Time And Relative Dimension In Space
Shows|1|What shape is the outside of the TARDIS?|A police box
Shows|1|What race of cyborg aliens from Skaro shout "Exterminate!"?|Daleks
Shows|2|From which planet does the Doctor come?|Gallifrey
Shows|2|In what year did Doctor Who first air?|1963
Shows|2|Who played the first Doctor in Doctor Who?|William Hartnell
Shows|2|Who was the first woman to play the Doctor in Doctor Who?|Jodie Whittaker
Shows|2|Who played the Tenth Doctor?|David Tennant
Shows|2|Who played the Eleventh Doctor?|Matt Smith
Shows|2|Who played the Ninth Doctor, in the 2005 revival?|Christopher Eccleston
Shows|2|Who played the Twelfth Doctor?|Peter Capaldi
Shows|2|Who played the Fourth Doctor, famous for his long scarf?|Tom Baker
Shows|2|Who played the Fifteenth Doctor?|Ncuti Gatwa
Shows|1|What is the name of the pub in EastEnders?|The Queen Victoria
Shows|1|What is the name of the pub in Coronation Street?|The Rovers Return
Shows|1|What is the name of the pub in Emmerdale?|The Woolpack
Shows|2|What is the name of the square at the heart of EastEnders?|Albert Square
Shows|1|What is the name of the coffee shop in Friends?|Central Perk
Shows|1|What is the name of the bar in Cheers?|Cheers
Shows|2|What is the name of the bar in How I Met Your Mother?|MacLaren's Pub
Shows|2|What is the name of the diner in Seinfeld?|Monk's Café
Shows|2|What is the name of the bar in The Simpsons?|Moe's Tavern
Shows|1|What is the name of Del Boy's business in Only Fools and Horses?|Trotters Independent Traders
Shows|1|What is the name of the hotel in Fawlty Towers?|Fawlty Towers
Shows|2|What is the name of the café in 'Allo 'Allo!?|Café René
Shows|2|What is the name of the department store in Are You Being Served?|Grace Brothers
Shows|2|What is the name of the paper company in The Office (US)?|Dunder Mifflin
Shows|2|What is the name of the paper company in The Office (UK)?|Wernham Hogg
Shows|2|What is the name of the spaceship in Red Dwarf?|Red Dwarf
Shows|2|What is the name of the starship in Star Trek?|USS Enterprise
Shows|2|What is the name of the spaceship in Firefly?|Serenity
Shows|2|What is the name of the family in Downton Abbey?|The Crawleys
Shows|2|What is the name of the family in Succession?|The Roys
Shows|2|What is the name of the family in The Sopranos?|The Sopranos
Shows|2|What is the name of the Birmingham gang in Peaky Blinders?|The Peaky Blinders (the Shelby family)
Shows|2|What is the name of the anti-corruption unit in Line of Duty?|AC-12
Shows|2|What is the name of the drug kingpin's chicken restaurant chain in Breaking Bad?|Los Pollos Hermanos
Shows|2|What is the name of Walter White's alias in Breaking Bad?|Heisenberg
Shows|2|What is the name of the alternate dimension in Stranger Things?|The Upside Down
Shows|2|What is the name of the fictional continent in Game of Thrones where the Iron Throne sits?|Westeros
Shows|2|What is the name of the capital city in Game of Thrones?|King's Landing
Shows|2|What is the name of the Stark family's home in Game of Thrones?|Winterfell
Shows|2|What is the name of Jon Snow's direwolf?|Ghost
Shows|2|What is the name of the group that guards the Wall in Game of Thrones?|The Night's Watch
Shows|2|What is the family motto of House Stark?|Winter Is Coming
Shows|2|Which author's novels inspired Game of Thrones?|George R. R. Martin
Shows|2|Which author's novels inspired Bridgerton?|Julia Quinn
Shows|2|Which author's novels inspired Outlander?|Diana Gabaldon
Shows|2|Which author's novels inspired Poldark?|Winston Graham
Shows|2|Which author's novels inspired The Handmaid's Tale series?|Margaret Atwood
Shows|2|Which author's novels inspired the TV series Normal People?|Sally Rooney
Shows|2|Which author's stories inspired the TV series Sherlock?|Arthur Conan Doyle
Shows|2|Which video game inspired the TV series The Last of Us?|The Last of Us
Shows|2|Which comic book series inspired The Walking Dead?|The Walking Dead (Robert Kirkman)
Shows|2|Which comic book series inspired The Boys?|The Boys (Garth Ennis)
Shows|2|Which Polish fantasy novels inspired The Witcher?|Andrzej Sapkowski's Witcher saga
Shows|2|Which 1990s film was the TV series Fargo inspired by?|Fargo
Shows|2|Which 1970 film was the TV series M*A*S*H based on?|MASH
Shows|2|Which spin-off of Cheers starred Kelsey Grammer?|Frasier
Shows|2|Which spin-off of Breaking Bad follows a lawyer?|Better Call Saul
Shows|2|Which spin-off of Game of Thrones focuses on House Targaryen?|House of the Dragon
Shows|2|Which spin-off of Happy Days starred Robin Williams as an alien?|Mork & Mindy
Shows|2|Which spin-off of Doctor Who was set in Cardiff?|Torchwood
Shows|2|Which spin-off of Friends followed Matt LeBlanc's character?|Joey
Shows|2|Which spin-off of Only Fools and Horses followed Boycie and Marlene?|The Green Green Grass
Shows|2|Which spin-off of Inspector Morse followed his sergeant?|Lewis
Shows|2|Which Inspector Morse prequel series starred Shaun Evans?|Endeavour
Shows|2|Which prequel series to Sex and the City followed a young Carrie?|The Carrie Diaries
Shows|2|Which prequel series to The Big Bang Theory follows Sheldon as a child?|Young Sheldon
Shows|2|Which Star Wars series features "the Child", nicknamed Baby Yoda?|The Mandalorian
Shows|2|What colour pill does Neo take — skip|-
Shows|2|What is the name of the hospital in Grey's Anatomy (originally)?|Seattle Grace Hospital
Shows|2|What is the name of the hospital in Scrubs?|Sacred Heart
Shows|2|What is the name of the hospital in Casualty?|Holby City Hospital
Shows|2|In which fictional city is Casualty set?|Holby
Shows|2|What is the name of the hospital in ER?|County General Hospital
Shows|2|What is the name of the school in Glee?|William McKinley High School
Shows|2|What is the name of the school in Saved by the Bell?|Bayside High School
Shows|2|What is the name of the high school in Buffy the Vampire Slayer?|Sunnydale High
Shows|2|What is the name of the boarding school in Wednesday?|Nevermore Academy
Shows|2|What is the name of the company in Severance?|Lumon Industries
Shows|2|What is the name of the advertising agency in Mad Men (originally)?|Sterling Cooper
Shows|2|What is the name of the law firm in Suits (originally)?|Pearson Hardman
Shows|2|What is the name of the TV show-within-a-show in 30 Rock?|TGS with Tracy Jordan
Shows|2|What is the name of the football club Ted Lasso coaches?|AFC Richmond
Shows|2|What is the name of the hotel in The White Lotus?|The White Lotus
Shows|2|What is the name of the restaurant in The Bear?|The Original Beef of Chicagoland (later The Bear)
Shows|2|What is the name of the family motel in Schitt's Creek?|Rosebud Motel
Shows|2|What is the name of the deadly game show in Squid Game whose first game is "Red Light, Green Light"?|Squid Game
Shows|2|Which South Korean series became Netflix's most-watched show in 2021?|Squid Game
Shows|2|Which Spanish series follows a heist at the Royal Mint of Spain?|Money Heist (La Casa de Papel)
Shows|2|Which Danish crime series features Sarah Lund?|The Killing (Forbrydelsen)
Shows|2|Which Danish-Swedish crime series begins with a body on the Øresund Bridge?|The Bridge (Bron/Broen)
Shows|2|Which Danish political drama follows PM Birgitte Nyborg?|Borgen
Shows|2|Which German series is set in the town of Winden?|Dark
Shows|2|Which French series follows the thief Assane Diop?|Lupin
Shows|2|Which Irish sitcom is set in 1990s Northern Ireland?|Derry Girls
Shows|2|Which sitcom features a three-man priest household on an island?|Father Ted
Shows|2|Which Welsh-Essex sitcom was co-written by James Corden and Ruth Jones?|Gavin & Stacey
Shows|2|Who co-created The Office (UK) with Stephen Merchant?|Ricky Gervais
Shows|2|Who created and starred in Fleabag?|Phoebe Waller-Bridge
Shows|2|Who created Line of Duty?|Jed Mercurio
Shows|2|Who created Peaky Blinders?|Steven Knight
Shows|2|Who created Downton Abbey?|Julian Fellowes
Shows|2|Who created Breaking Bad?|Vince Gilligan
Shows|2|Who created The Sopranos?|David Chase
Shows|2|Who created The Wire?|David Simon
Shows|2|Who created The West Wing?|Aaron Sorkin
Shows|2|Who created Mad Men?|Matthew Weiner
Shows|2|Who created The Simpsons?|Matt Groening
Shows|2|Who created Family Guy?|Seth MacFarlane
Shows|2|Who created South Park?|Trey Parker and Matt Stone
Shows|2|Who created Twin Peaks with Mark Frost?|David Lynch
Shows|2|Who created Stranger Things?|The Duffer Brothers
Shows|2|Who created Seinfeld with Jerry Seinfeld?|Larry David
Shows|2|Who created Succession?|Jesse Armstrong
Shows|2|Who created Happy Valley?|Sally Wainwright
Shows|2|Who created Gilmore Girls?|Amy Sherman-Palladino
Shows|2|Who created Buffy the Vampire Slayer?|Joss Whedon
Shows|2|Who created Grey's Anatomy?|Shonda Rhimes
Shows|2|Which actor co-created Blackadder with Richard Curtis and played the title role?|Rowan Atkinson
Shows|2|Who wrote Fawlty Towers with John Cleese?|Connie Booth
Shows|2|Who wrote Only Fools and Horses?|John Sullivan
Shows|2|Who wrote Dad's Army with David Croft?|Jimmy Perry
Shows|2|Who co-wrote Yes Minister with Antony Jay?|Jonathan Lynn
Shows|2|Who wrote The Vicar of Dibley with Paul Mayhew-Archer?|Richard Curtis
Shows|2|Who created Derry Girls?|Lisa McGee
Shows|2|Who created I May Destroy You and starred in it?|Michaela Coel
Shows|2|Who created Black Mirror?|Charlie Brooker
Shows|2|Who created Doctor Who's Daleks?|Terry Nation
Shows|2|Who created Thunderbirds with Sylvia Anderson?|Gerry Anderson
Shows|2|Who created the Muppets?|Jim Henson
Shows|2|Who created Wallace and Gromit?|Nick Park
Shows|2|Which studio makes Wallace and Gromit?|Aardman Animations
Shows|2|Who created Peppa Pig with Mark Baker?|Neville Astley
Shows|2|Who created Bluey?|Joe Brumm
Shows|2|Which Australian city is Bluey set in?|Brisbane
Shows|2|What breed of dog is Bluey?|Blue Heeler (Australian Cattle Dog)
Shows|2|What kind of creature is Gromit?|A dog (beagle)
Shows|2|What kind of creature is Bagpuss?|A cloth cat
Shows|2|What kind of animal is Basil Brush?|A fox
Shows|2|What kind of animal is Danger Mouse's sidekick Penfold?|A hamster
Shows|2|What kind of animal is Pingu?|A penguin
Shows|2|What kind of animal is Count Duckula?|A duck (vampire duck)
Shows|2|What colour is Tinky Winky?|Purple
Shows|2|What colour is Po the Teletubby?|Red
Shows|2|What colour is Laa-Laa the Teletubby?|Yellow
Shows|2|What colour is Dipsy the Teletubby?|Green
Shows|2|What is the name of Postman Pat's cat?|Jess
Shows|2|What is the name of Bob the Builder's talking digger?|Scoop
Shows|2|What is the name of Shaggy's dog in Scooby-Doo? — skip|-
Shows|2|What is the name of the van in Scooby-Doo?|The Mystery Machine
Shows|2|What is the name of SpongeBob's pet snail?|Gary
Shows|2|What is the name of the restaurant SpongeBob works at?|The Krusty Krab
Shows|2|In which underwater city does SpongeBob live?|Bikini Bottom
Shows|2|What is the name of the Simpsons' dog?|Santa's Little Helper
Shows|2|What is the name of the Simpsons' cat?|Snowball II
Shows|2|What is the name of Homer Simpson's workplace?|Springfield Nuclear Power Plant
Shows|2|What is the name of the Simpsons' baby?|Maggie
Shows|2|What is the name of the Griffin family's talking dog in Family Guy?|Brian
Shows|2|What does Homer Simpson say when he makes a mistake?|D'oh!
Shows|2|Which Simpsons character runs the Kwik-E-Mart?|Apu
Shows|2|Which Simpsons character says "Excellent" while steepling his fingers?|Mr Burns
Shows|2|What is the name of Mr Burns's assistant?|Waylon Smithers
Shows|2|What is the name of Bart Simpson's best friend?|Milhouse
Shows|2|What is the name of Springfield's clown in The Simpsons?|Krusty the Clown
Shows|2|What is Marge Simpson's maiden name?|Bouvier
Shows|2|Who voices Homer Simpson?|Dan Castellaneta
Catchphrases|1|Which sitcom character's catchphrase is "Lovely jubbly"?|Del Boy
Catchphrases|1|Which sitcom character's catchphrase is "I don't believe it!"?|Victor Meldrew
Catchphrases|1|Which sitcom character's catchphrase is "Don't panic!"?|Lance Corporal Jones
Catchphrases|1|Which sitcom character's catchphrase is "Stupid boy"?|Captain Mainwaring
Catchphrases|1|Which sitcom character's catchphrase is "We're doomed!"?|Private Frazer
Catchphrases|1|Which sitcom character's catchphrase is "I have a cunning plan"?|Baldrick
Catchphrases|1|Which sitcom character's catchphrase is "Ooh Betty"?|Frank Spencer
Catchphrases|1|Which sitcom character's catchphrase is "Listen very carefully, I shall say this only once"?|Michelle Dubois ('Allo 'Allo!)
Catchphrases|1|Which sitcom character's catchphrase is "I'm free!"?|Mr Humphries
Catchphrases|1|Which sitcom character's catchphrase is "Go on, go on, go on"?|Mrs Doyle
Catchphrases|1|Which sitcom character's catchphrase is "Smeg!" (as an exclamation)?|Dave Lister (Red Dwarf)
Catchphrases|1|Which sitcom character's catchphrase is "How you doin'?"?|Joey Tribbiani
Catchphrases|1|Which sitcom character's catchphrase is "Bazinga!"?|Sheldon Cooper
Catchphrases|1|Which sitcom character's catchphrase is "Legen... wait for it... dary!"?|Barney Stinson
Catchphrases|1|Which sitcom character's catchphrase is "Yeah but no but"?|Vicky Pollard
Catchphrases|1|Which sitcom character's catchphrase is "Am I bovvered?"?|Lauren Cooper
Catchphrases|1|Which sitcom character's catchphrase is "Oh my God, they killed Kenny!" — said by Stan and Kyle|Stan and Kyle (South Park)
Catchphrases|1|Which sitcom character's catchphrase is "Eat my shorts!"?|Bart Simpson
Catchphrases|1|Which sitcom character's catchphrase is "Ay caramba!"?|Bart Simpson
Catchphrases|1|Which sitcom character's catchphrase is "Whatchu talkin' 'bout, Willis?"?|Arnold Jackson (Diff'rent Strokes)
Catchphrases|1|Which sitcom character's catchphrase is "Did I do that?"?|Steve Urkel
Catchphrases|1|Which sitcom character's catchphrase is "Ayyy!"?|The Fonz
Catchphrases|1|Which sitcom character's catchphrase is "Nanu nanu"?|Mork
Catchphrases|1|Which sitcom character's catchphrase is "Oh, Mr Darcy" — skip|-
Catchphrases|1|Which TV detective's catchphrase is "Just one more thing"?|Columbo
Catchphrases|1|Which TV detective's catchphrase is "Who loves ya, baby?"?|Kojak
Catchphrases|1|Which A-Team character's catchphrase is "I love it when a plan comes together"?|Hannibal Smith
Catchphrases|1|Which A-Team character's catchphrase is "I pity the fool"? — associated more with Mr T|-
Catchphrases|1|Which Line of Duty character's catchphrase is "Now we're sucking diesel"?|Ted Hastings
Catchphrases|1|Which sitcom character's catchphrase is "Oh, what a lovely surprise" — skip|-
Catchphrases|1|Which sitcom character's catchphrase is "Cheers, Del" — skip|-
Catchphrases|1|Which sitcom character's catchphrase is "Ah-ha!" said to Lynn?|Alan Partridge
Catchphrases|1|Which sitcom character's catchphrase is "What's occurring?"?|Nessa Jenkins
Catchphrases|1|Which sitcom character's catchphrase is "Oh, my God!" — skip|-
Catchphrases|1|Which sitcom character's catchphrase is "It's the Bouquet residence, the lady of the house speaking"?|Hyacinth Bucket
Catchphrases|1|Which sitcom character's catchphrase is "Don't tell him, Pike!"?|Captain Mainwaring
Catchphrases|1|Which TV character's catchphrase is "Winter is coming"?|Ned Stark
Catchphrases|1|Which TV character says "Say my name"?|Walter White
Catchphrases|1|Which TV character's catchphrase is "Yabba dabba doo!"?|Fred Flintstone
Catchphrases|1|Which TV character's catchphrase is "Scooby dooby doo!"?|Scooby-Doo
Catchphrases|1|Which TV character's catchphrase is "Exterminate!"?|The Daleks
Catchphrases|1|Which TV character's catchphrase is "Live long and prosper"?|Mr Spock
Catchphrases|1|Which TV character's catchphrase is "Make it so"?|Captain Picard
Catchphrases|1|Which TV character's catchphrase is "Allons-y!"?|The Tenth Doctor
Catchphrases|1|Which TV character's catchphrase is "Thunderbirds are go!"?|Jeff Tracy
Catchphrases|1|Which TV character's catchphrase is "Boom! Boom!"?|Basil Brush
Catchphrases|1|Which TV character's catchphrase is "Can we fix it?"?|Bob the Builder
Catchphrases|1|Which TV game show's catchphrase is "Come on down!"?|The Price Is Right
Catchphrases|1|Which TV game show's catchphrase is "You are the weakest link, goodbye!"?|The Weakest Link
Catchphrases|1|Which TV game show's catchphrase is "Is that your final answer?"?|Who Wants to Be a Millionaire?
Catchphrases|1|Which TV game show's catchphrase is "I've started so I'll finish"?|Mastermind
Catchphrases|1|Which TV game show's catchphrase is "Nice to see you, to see you nice!"?|The Generation Game
Catchphrases|1|Which TV game show's catchphrase is "Super, smashing, great!"?|Bullseye
Catchphrases|1|Which TV game show's catchphrase is "Our survey said..."?|Family Fortunes
Catchphrases|1|Which TV game show's catchphrase is "Can I have a P please, Bob?"?|Blockbusters
Catchphrases|1|Which TV game show's catchphrase is "Points make prizes!"?|Bullseye — skip
Catchphrases|1|Which TV game show's catchphrase is "Ooh, you are awful... but I like you!"? — Dick Emery|-
Catchphrases|1|Which TV show's catchphrase is "You're fired!"?|The Apprentice
Catchphrases|1|Which TV show's catchphrase is "Get your coat, you've pulled" — skip|-
Catchphrases|1|Which TV show's catchphrase is "Previously on..." — skip|-
Catchphrases|1|Which TV show's catchphrase is "Here's one I made earlier"?|Blue Peter
Catchphrases|1|Which TV show's catchphrase is "It's the final countdown" — skip|-
Catchphrases|1|Which TV show's catchphrase is "Keep dancing!"?|Strictly Come Dancing
Catchphrases|1|Which TV show's catchphrase is "Ready, steady, cook!"?|Ready Steady Cook
Catchphrases|1|Which TV show's catchphrase is "On your marks, get set, bake!"?|The Great British Bake Off
Catchphrases|1|Which TV show's catchphrase is "Pick up that phone and give us a call" — skip|-
Game Shows|2|Which TV quiz show features a black chair and a "specialist subject"?|Mastermind
Game Shows|2|Who was the original host of Mastermind?|Magnus Magnusson
Game Shows|2|Who was the original host of University Challenge?|Bamber Gascoigne
Game Shows|2|Which TV quiz features a word game with letters and numbers rounds?|Countdown
Game Shows|2|What was the first programme broadcast on Channel 4?|Countdown
Game Shows|2|Who was the original host of Countdown?|Richard Whiteley
Game Shows|2|Who was the original host of Who Wants to Be a Millionaire? in the UK?|Chris Tarrant
Game Shows|2|How many lifelines did contestants originally have on Who Wants to Be a Millionaire?|Three
Game Shows|2|What were the original three lifelines on Who Wants to Be a Millionaire?|50:50, Phone a Friend and Ask the Audience
Game Shows|2|Who was the original host of The Weakest Link?|Anne Robinson
Game Shows|2|Who was the original host of Bullseye?|Jim Bowen
Game Shows|2|What was the name of Bullseye's mascot?|Bully
Game Shows|2|Who was the original host of Blockbusters in the UK?|Bob Holness
Game Shows|2|Who hosted Deal or No Deal in the UK?|Noel Edmonds
Game Shows|2|Who was the original host of The Generation Game?|Bruce Forsyth
Game Shows|2|Who was the original host of Family Fortunes?|Bob Monkhouse
Game Shows|2|Who was the original host of Catchphrase?|Roy Walker
Game Shows|2|Who was the original host of Blind Date?|Cilla Black
Game Shows|2|Who was the original host of The Crystal Maze?|Richard O'Brien
Game Shows|2|Who was the original host of Fifteen to One?|William G. Stewart
Game Shows|2|Who was the original host of The Chase?|Bradley Walsh
Game Shows|2|What is the name of the quiz in which contestants face "Chasers"?|The Chase
Game Shows|2|Which quiz show awards points for the most obscure correct answers?|Pointless
Game Shows|2|Who co-hosted Pointless with Alexander Armstrong from 2009 to 2022?|Richard Osman
Game Shows|2|Which BBC2 quiz features a "Connecting Wall"?|Only Connect
Game Shows|2|Who hosts Only Connect?|Victoria Coren Mitchell
Game Shows|2|Which comedy panel show had Stephen Fry as its original host?|QI
Game Shows|2|Which comedy panel show had Angus Deayton as its original host?|Have I Got News for You
Game Shows|2|Which comedy panel show set to music had Mark Lamarr as its original host?|Never Mind the Buzzcocks
Game Shows|2|Which comedy panel show features "Picture of the Week" — skip|-
Game Shows|2|Which comedy panel show features comedians attempting bizarre tasks set by Alex Horne?|Taskmaster
Game Shows|2|Who plays the Taskmaster himself?|Greg Davies
Game Shows|2|Which game show set in a TV studio had contestants push a button as a giant "Wipeout" — skip|-
Game Shows|2|Which game show had contestants compete in a giant "Golden Ball"?|Golden Balls
Game Shows|2|Which American game show requires answers in the form of a question?|Jeopardy!
Game Shows|2|Which American game show features a giant wheel and letter guessing?|Wheel of Fortune
Game Shows|2|Which UK game show featured gladiators like Wolf and Jet?|Gladiators
Game Shows|2|Which UK game show tests contestants in the Aztec, Medieval, Futuristic and Industrial zones?|The Crystal Maze
Game Shows|2|Which BBC show features dragons investing in businesses?|Dragons' Den
Game Shows|2|Which Japanese format is Dragons' Den based on?|Money Tigers (Manē no Tora)
Game Shows|2|Which reality show has contestants living in a house watched by cameras, named after Orwell's 1984?|Big Brother
Game Shows|2|In what year did Big Brother first air in the UK?|2000
Game Shows|2|Which reality show is set in the jungle in Australia?|I'm a Celebrity...Get Me Out of Here!
Game Shows|2|Who presented I'm a Celebrity together from 2002?|Ant and Dec
Game Shows|2|Which reality show is set in a villa with couples?|Love Island
Game Shows|2|Which talent show had judges Simon Cowell, Amanda Holden and Piers Morgan?|Britain's Got Talent
Game Shows|2|Which talent show did One Direction form on?|The X Factor
Game Shows|2|Which talent show made Susan Boyle famous?|Britain's Got Talent
Game Shows|2|Which talent show made Kelly Clarkson famous?|American Idol
Game Shows|2|Which talent show originally had chairs that turned around?|The Voice
Game Shows|2|Which BBC cookery competition tests amateur bakers in a tent?|The Great British Bake Off
Game Shows|2|What is awarded to a contestant on Bake Off for an exceptional bake?|A Paul Hollywood handshake
Game Shows|2|Who were the original presenters of The Great British Bake Off?|Mel Giedroyc and Sue Perkins
Game Shows|2|Which BBC cookery competition has the slogan "Cooking doesn't get tougher than this"?|MasterChef
Game Shows|2|Which BBC dance show has a glitterball trophy?|Strictly Come Dancing
Game Shows|2|Who were the original hosts of Strictly Come Dancing?|Bruce Forsyth and Tess Daly
Game Shows|2|Which drag queen competition is hosted by RuPaul?|RuPaul's Drag Race
Game Shows|2|Which reality show follows the Kardashian family?|Keeping Up with the Kardashians
Game Shows|2|Which reality show is set in Essex?|The Only Way Is Essex
Game Shows|2|Which reality show is set in Chelsea, London?|Made in Chelsea
Game Shows|2|Which reality show is set in Newcastle, inspired by Jersey Shore?|Geordie Shore
Game Shows|2|Which antiques show tours the UK valuing heirlooms?|Antiques Roadshow
Game Shows|2|Which property show features presenters Kirstie Allsopp and Phil Spencer?|Location, Location, Location
Game Shows|2|Which BBC show features people trying to find a home abroad, originally "A Place in the..."?|A Place in the Sun
Game Shows|2|Which Channel 4 show watches people watching TV?|Gogglebox
Game Shows|2|Which BBC motoring show featured Jeremy Clarkson, Richard Hammond and James May?|Top Gear
Game Shows|2|What was the name of the anonymous racing driver in Top Gear?|The Stig
Game Shows|2|What was the name of the Amazon motoring show by Clarkson, Hammond and May?|The Grand Tour
Game Shows|2|Which farming series follows Jeremy Clarkson's farm?|Clarkson's Farm
Presenters|2|Who presented the nature series Life on Earth (1979)?|David Attenborough
Presenters|2|Which David Attenborough series of 2001 explored the oceans?|The Blue Planet
Presenters|2|Which David Attenborough series of 2006 was the first BBC natural history series filmed in HD?|Planet Earth
Presenters|2|Who presented the astronomy show The Sky at Night for over 50 years?|Patrick Moore
Presenters|2|Who presented the 1980 science series Cosmos: A Personal Voyage?|Carl Sagan
Presenters|2|Who presented The Joy of Painting?|Bob Ross
Presenters|2|Who presented This Is Your Life with a big red book in the UK originally?|Eamonn Andrews
Presenters|2|Who presented Parkinson?|Michael Parkinson
Presenters|2|Who presented The Tonight Show from 1962 to 1992?|Johnny Carson
Presenters|2|Who presented The Oprah Winfrey Show?|Oprah Winfrey
Presenters|2|Who presented Wogan?|Terry Wogan
Presenters|2|Who presented the original Blue Peter in 1958, with Leila Williams?|Christopher Trace
Presenters|2|Who hosted Countdown's Dictionary Corner most often — skip|-
Presenters|2|Who presented Through the Keyhole with the catchphrase "Who would live in a house like this?"?|Loyd Grossman
Presenters|2|Who presented Ready Steady Cook originally?|Fern Britton
Presenters|2|Who presented the original Crimewatch with Nick Ross?|Sue Cook
Presenters|2|Who presented Jim'll Fix It — skip|-
Presenters|2|Who presented Noel's House Party?|Noel Edmonds
Presenters|2|Which pink and yellow spotted character appeared on Noel's House Party?|Mr Blobby
Presenters|2|Who presented TFI Friday?|Chris Evans
Presenters|2|Who presented The Big Breakfast with Paula Yates — first host?|Chris Evans
Presenters|2|Who presented Saturday Night Takeaway?|Ant and Dec
Presenters|2|Who presented the BBC's The Old Grey Whistle Test, nicknamed "Whispering Bob"?|Bob Harris
Presenters|2|What was the BBC's long-running weekly chart music show?|Top of the Pops
Presenters|2|In which year did Top of the Pops first air?|1964
Presenters|2|In what year did Top of the Pops end its weekly run?|2006
Presenters|2|Which Channel 4 music show was hosted by Jools Holland and Paula Yates?|The Tube
Presenters|2|Which BBC music show is hosted by Jools Holland?|Later... with Jools Holland
TV History|2|In what year did the BBC begin its regular television service from Alexandra Palace?|1936
TV History|2|Who demonstrated the first working television in 1926?|John Logie Baird
TV History|2|In what year did ITV launch?|1955
TV History|2|In what year did Channel 4 launch?|1982
TV History|2|In what year did Channel 5 launch?|1997
TV History|2|In what year did BBC Two launch?|1964
TV History|2|Which was the first UK channel to broadcast regularly in colour?|BBC Two
TV History|2|In what year did Coronation Street first air?|1960
TV History|2|In what year did EastEnders first air?|1985
TV History|2|In what year did Neighbours first air?|1985
TV History|2|In what year did Blue Peter first air?|1958
TV History|2|In what year did The Simpsons first air as a series?|1989
TV History|2|In what year did Friends first air?|1994
TV History|2|In what year did Friends end?|2004
TV History|2|In what year did Seinfeld end?|1998
TV History|2|In what year did Breaking Bad first air?|2008
TV History|2|In what year did Game of Thrones first air?|2011
TV History|2|In what year did Game of Thrones end?|2019
TV History|2|In what year did The Sopranos first air?|1999
TV History|2|In what year did Stranger Things first air?|2016
TV History|2|In what year did Fawlty Towers first air?|1975
TV History|2|How many episodes of Fawlty Towers were made?|12
TV History|2|In what year did Only Fools and Horses first air?|1981
TV History|2|In what year did Dad's Army first air?|1968
TV History|2|In what year did The Office (UK) first air?|2001
TV History|2|In what year did Line of Duty first air?|2012
TV History|2|In what year did Downton Abbey first air?|2010
TV History|2|In what year did The Great British Bake Off first air?|2010
TV History|2|In what year did Strictly Come Dancing first air?|2004
TV History|2|In what year did Who Wants to Be a Millionaire? first air in the UK?|1998
TV History|2|Which 1980 Dallas cliffhanger asked who shot whom?|Who shot J.R.?
TV History|2|Who shot J.R. in Dallas?|Kristin Shepard
TV History|2|Which finale of an American sitcom in 1983 was the most-watched US TV episode for decades?|M*A*S*H ("Goodbye, Farewell and Amen")
TV History|2|What colour was the original "Ceefax" — skip|-
TV History|2|What was the BBC's teletext service called?|Ceefax
TV History|2|What was ITV's teletext service called (originally)?|ORACLE
TV History|2|What is the name of the test card girl's clown doll?|Bubbles
TV History|2|Which streaming service released House of Cards in 2013 as its first major original drama?|Netflix
TV History|2|Which streaming service makes The Mandalorian?|Disney+
TV History|2|Which streaming service makes Ted Lasso?|Apple TV+
TV History|2|Which streaming service made The Boys?|Amazon Prime Video
TV History|2|Which US network originally aired The Sopranos?|HBO
TV History|2|Which US network originally aired Breaking Bad?|AMC
TV History|2|Which US network originally aired Friends?|NBC
TV History|2|Which UK channel originally aired Downton Abbey?|ITV
TV History|2|Which UK channel originally aired The Great British Bake Off?|BBC Two
TV History|2|Which UK channel originally aired Peep Show?|Channel 4
TV History|2|Which UK channel originally aired Line of Duty?|BBC Two
TV History|2|Which award is the TV equivalent of the Oscars in the US?|Emmy Award
TV History|2|What does BAFTA stand for?|British Academy of Film and Television Arts
""", 4)
for sub, d, q, a in facts:
    if a == "-" or "skip" in q or "skip" in a or "—" in q:
        continue
    b.add(sub, int(d), q, a)

b.write()
