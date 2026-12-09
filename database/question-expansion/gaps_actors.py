"""Gap-fill: actor <-> character (film and TV), Oscar-winning roles, recurring roles."""
from qlib import Bank, table

f = Bank("film_gaps_actors_roles.csv", "Film")
t = Bank("television_gaps_actors_roles.csv", "Television")

# actor | character | Oscar ceremony year | film | category
oscar_roles = table("""
Daniel Day-Lewis|Christy Brown|1990|My Left Foot|Best Actor
Jeremy Irons|Claus von Bülow|1991|Reversal of Fortune|Best Actor
Anthony Hopkins|Hannibal Lecter|1992|The Silence of the Lambs|Best Actor
Al Pacino|Frank Slade|1993|Scent of a Woman|Best Actor
Tom Hanks|Andrew Beckett|1994|Philadelphia|Best Actor
Tom Hanks|Forrest Gump|1995|Forrest Gump|Best Actor
Nicolas Cage|Ben Sanderson|1996|Leaving Las Vegas|Best Actor
Geoffrey Rush|David Helfgott|1997|Shine|Best Actor
Jack Nicholson|Melvin Udall|1998|As Good as It Gets|Best Actor
Roberto Benigni|Guido Orefice|1999|Life Is Beautiful|Best Actor
Kevin Spacey|Lester Burnham|2000|American Beauty|Best Actor
Russell Crowe|Maximus|2001|Gladiator|Best Actor
Denzel Washington|Alonzo Harris|2002|Training Day|Best Actor
Adrien Brody|Władysław Szpilman|2003|The Pianist|Best Actor
Sean Penn|Jimmy Markum|2004|Mystic River|Best Actor
Jamie Foxx|Ray Charles|2005|Ray|Best Actor
Philip Seymour Hoffman|Truman Capote|2006|Capote|Best Actor
Forest Whitaker|Idi Amin|2007|The Last King of Scotland|Best Actor
Daniel Day-Lewis|Daniel Plainview|2008|There Will Be Blood|Best Actor
Sean Penn|Harvey Milk|2009|Milk|Best Actor
Jeff Bridges|Bad Blake|2010|Crazy Heart|Best Actor
Colin Firth|King George VI|2011|The King's Speech|Best Actor
Jean Dujardin|George Valentin|2012|The Artist|Best Actor
Daniel Day-Lewis|Abraham Lincoln|2013|Lincoln|Best Actor
Matthew McConaughey|Ron Woodroof|2014|Dallas Buyers Club|Best Actor
Eddie Redmayne|Stephen Hawking|2015|The Theory of Everything|Best Actor
Leonardo DiCaprio|Hugh Glass|2016|The Revenant|Best Actor
Casey Affleck|Lee Chandler|2017|Manchester by the Sea|Best Actor
Gary Oldman|Winston Churchill|2018|Darkest Hour|Best Actor
Rami Malek|Freddie Mercury|2019|Bohemian Rhapsody|Best Actor
Joaquin Phoenix|Arthur Fleck (the Joker)|2020|Joker|Best Actor
Anthony Hopkins|Anthony|2021|The Father|Best Actor
Will Smith|Richard Williams|2022|King Richard|Best Actor
Brendan Fraser|Charlie|2023|The Whale|Best Actor
Cillian Murphy|J. Robert Oppenheimer|2024|Oppenheimer|Best Actor
Adrien Brody|László Tóth|2025|The Brutalist|Best Actor
Jessica Tandy|Daisy Werthan|1990|Driving Miss Daisy|Best Actress
Kathy Bates|Annie Wilkes|1991|Misery|Best Actress
Jodie Foster|Clarice Starling|1992|The Silence of the Lambs|Best Actress
Emma Thompson|Margaret Schlegel|1993|Howards End|Best Actress
Holly Hunter|Ada McGrath|1994|The Piano|Best Actress
Susan Sarandon|Sister Helen Prejean|1996|Dead Man Walking|Best Actress
Frances McDormand|Marge Gunderson|1997|Fargo|Best Actress
Helen Hunt|Carol Connelly|1998|As Good as It Gets|Best Actress
Gwyneth Paltrow|Viola de Lesseps|1999|Shakespeare in Love|Best Actress
Hilary Swank|Brandon Teena|2000|Boys Don't Cry|Best Actress
Julia Roberts|Erin Brockovich|2001|Erin Brockovich|Best Actress
Nicole Kidman|Virginia Woolf|2003|The Hours|Best Actress
Charlize Theron|Aileen Wuornos|2004|Monster|Best Actress
Hilary Swank|Maggie Fitzgerald|2005|Million Dollar Baby|Best Actress
Reese Witherspoon|June Carter|2006|Walk the Line|Best Actress
Helen Mirren|Queen Elizabeth II|2007|The Queen|Best Actress
Marion Cotillard|Édith Piaf|2008|La Vie en Rose|Best Actress
Kate Winslet|Hanna Schmitz|2009|The Reader|Best Actress
Sandra Bullock|Leigh Anne Tuohy|2010|The Blind Side|Best Actress
Natalie Portman|Nina Sayers|2011|Black Swan|Best Actress
Meryl Streep|Margaret Thatcher|2012|The Iron Lady|Best Actress
Jennifer Lawrence|Tiffany Maxwell|2013|Silver Linings Playbook|Best Actress
Cate Blanchett|Jasmine Francis|2014|Blue Jasmine|Best Actress
Julianne Moore|Alice Howland|2015|Still Alice|Best Actress
Emma Stone|Mia Dolan|2017|La La Land|Best Actress
Frances McDormand|Mildred Hayes|2018|Three Billboards Outside Ebbing, Missouri|Best Actress
Olivia Colman|Queen Anne|2019|The Favourite|Best Actress
Renée Zellweger|Judy Garland|2020|Judy|Best Actress
Jessica Chastain|Tammy Faye Bakker|2022|The Eyes of Tammy Faye|Best Actress
Michelle Yeoh|Evelyn Wang|2023|Everything Everywhere All at Once|Best Actress
Emma Stone|Bella Baxter|2024|Poor Things|Best Actress
Mikey Madison|Ani (Anora)|2025|Anora|Best Actress
Heath Ledger|The Joker|2009|The Dark Knight|Best Supporting Actor
Javier Bardem|Anton Chigurh|2008|No Country for Old Men|Best Supporting Actor
Christoph Waltz|Hans Landa|2010|Inglourious Basterds|Best Supporting Actor
J. K. Simmons|Terence Fletcher|2015|Whiplash|Best Supporting Actor
Mark Rylance|Rudolf Abel|2016|Bridge of Spies|Best Supporting Actor
Mahershala Ali|Juan|2017|Moonlight|Best Supporting Actor
Sam Rockwell|Jason Dixon|2018|Three Billboards Outside Ebbing, Missouri|Best Supporting Actor
Brad Pitt|Cliff Booth|2020|Once Upon a Time in Hollywood|Best Supporting Actor
Troy Kotsur|Frank Rossi|2022|CODA|Best Supporting Actor
Ke Huy Quan|Waymond Wang|2023|Everything Everywhere All at Once|Best Supporting Actor
Robert Downey Jr.|Lewis Strauss|2024|Oppenheimer|Best Supporting Actor
Kieran Culkin|Benji Kaplan|2025|A Real Pain|Best Supporting Actor
Anne Hathaway|Fantine|2013|Les Misérables|Best Supporting Actress
Lupita Nyong'o|Patsey|2014|12 Years a Slave|Best Supporting Actress
Allison Janney|LaVona Golden|2018|I, Tonya|Best Supporting Actress
Laura Dern|Nora Fanshaw|2020|Marriage Story|Best Supporting Actress
Ariana DeBose|Anita|2022|West Side Story|Best Supporting Actress
Jamie Lee Curtis|Deirdre Beaubeirdre|2023|Everything Everywhere All at Once|Best Supporting Actress
Da'Vine Joy Randolph|Mary Lamb|2024|The Holdovers|Best Supporting Actress
Zoe Saldaña|Rita Mora Castro|2025|Emilia Pérez|Best Supporting Actress
Penélope Cruz|María Elena|2009|Vicky Cristina Barcelona|Best Supporting Actress
Octavia Spencer|Minny Jackson|2012|The Help|Best Supporting Actress
Jennifer Hudson|Effie White|2007|Dreamgirls|Best Supporting Actress
""", 5)
for actor, ch, yr, film, cat in oscar_roles:
    c = ch.split(" (")[0]
    d = 2 if int(yr) >= 2005 else 3
    f.add("Oscar-Winning Roles", d, f"Which character did {actor} play to win {cat} at the {yr} Oscars?", ch)
    f.add("Oscar-Winning Roles", d, f"Who won {cat} at the {yr} Oscars for playing {c} in '{film}'?", actor)

# Recurring roles: character | ordered list of screen actors | medium phrase
recurring = {
    "James Bond (in the official Eon film series)": ["Sean Connery", "George Lazenby", "Roger Moore", "Timothy Dalton", "Pierce Brosnan", "Daniel Craig"],
    "the Doctor in Doctor Who (main numbered Doctors)": ["William Hartnell", "Patrick Troughton", "Jon Pertwee", "Tom Baker", "Peter Davison", "Colin Baker", "Sylvester McCoy", "Paul McGann", "Christopher Eccleston", "David Tennant", "Matt Smith", "Peter Capaldi", "Jodie Whittaker", "David Tennant", "Ncuti Gatwa"],
}
ordn = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth", "thirteenth", "fourteenth", "fifteenth"]
for i, a in enumerate(recurring["James Bond (in the official Eon film series)"]):
    f.add("Recurring Roles", 1 if i in (0, 5) else 2, f"Who was the {ordn[i]} actor to play James Bond in the official Eon film series?", a)
f.add("Recurring Roles", 2, "How many actors have played James Bond in the official Eon film series?", "Six")
f.add("Recurring Roles", 2, "Which actor played James Bond in only one official film, On Her Majesty's Secret Service?", "George Lazenby")
f.add("Recurring Roles", 2, "Which actor played James Bond in the most official Eon films (seven)?", "Roger Moore")
for i, a in enumerate(recurring["the Doctor in Doctor Who (main numbered Doctors)"]):
    if i == 13:
        t.add("Recurring Roles", 2, "Who played the Fourteenth Doctor in Doctor Who?", "David Tennant")
        continue
    t.add("Recurring Roles", 2 if i in (0, 3, 9, 10, 12) else 3, f"Who played the {ordn[i].capitalize()} Doctor in Doctor Who?", a)
t.add("Recurring Roles", 3, "Which actor played the War Doctor in Doctor Who's 50th anniversary special?", "John Hurt")
t.add("Recurring Roles", 2, "Which actor has played two different numbered Doctors in Doctor Who?", "David Tennant (the Tenth and Fourteenth)")

multi = table("""
Batman|Adam West, Michael Keaton, Val Kilmer, George Clooney, Christian Bale, Ben Affleck and Robert Pattinson
Superman|Christopher Reeve, Brandon Routh, Henry Cavill and David Corenswet
Spider-Man|Tobey Maguire, Andrew Garfield and Tom Holland
the Joker|Cesar Romero, Jack Nicholson, Heath Ledger, Jared Leto, Joaquin Phoenix and Barry Keoghan
Hercule Poirot|Albert Finney, Peter Ustinov, David Suchet and Kenneth Branagh
Miss Marple|Margaret Rutherford, Joan Hickson, Geraldine McEwan and Julia McKenzie
Willy Wonka|Gene Wilder, Johnny Depp and Timothée Chalamet
Albus Dumbledore|Richard Harris, Michael Gambon and Jude Law
Catwoman|Julie Newmar, Michelle Pfeiffer, Halle Berry, Anne Hathaway and Zoë Kravitz
the Hulk|Lou Ferrigno, Eric Bana, Edward Norton and Mark Ruffalo
Jack Ryan|Alec Baldwin, Harrison Ford, Ben Affleck, Chris Pine and John Krasinski
Lara Croft|Angelina Jolie and Alicia Vikander
Mary Poppins|Julie Andrews and Emily Blunt
Professor X|Patrick Stewart and James McAvoy
Magneto|Ian McKellen and Michael Fassbender
Obi-Wan Kenobi|Alec Guinness and Ewan McGregor
Han Solo|Harrison Ford and Alden Ehrenreich
Captain Kirk|William Shatner and Chris Pine
Spock|Leonard Nimoy and Zachary Quinto
Hannibal Lecter|Brian Cox, Anthony Hopkins, Gaspard Ulliel and Mads Mikkelsen
M (Bond's boss)|Bernard Lee, Robert Brown, Judi Dench and Ralph Fiennes
Q (Bond's quartermaster)|Desmond Llewelyn, John Cleese and Ben Whishaw
Miss Moneypenny|Lois Maxwell, Caroline Bliss, Samantha Bond and Naomie Harris
""", 2)
for ch, actors in multi:
    names = [x.strip() for x in actors.replace(" and ", ", ").split(",")]
    label = ch[0].upper() + ch[1:]
    for a1, a2 in zip(names, names[1:]):
        f.add("Recurring Roles", 2, f"Which character has been played on screen by both {a1} and {a2}?", label)
    if len(names) >= 3:
        f.add("Recurring Roles", 3, f"Who played {ch.split(' (')[0]} on screen between {names[-3]} and {names[-1]}?", names[-2])

# Individual film roles: actor | character | film
film_roles = table("""
Harrison Ford|Indiana Jones|Raiders of the Lost Ark
Harrison Ford|Rick Deckard|Blade Runner
Mark Hamill|Luke Skywalker|Star Wars
Carrie Fisher|Princess Leia|Star Wars
Sigourney Weaver|Ellen Ripley|Alien
Arnold Schwarzenegger|The Terminator|The Terminator
Linda Hamilton|Sarah Connor|The Terminator
Bruce Willis|John McClane|Die Hard
Alan Rickman|Hans Gruber|Die Hard
Keanu Reeves|Neo|The Matrix
Laurence Fishburne|Morpheus|The Matrix
Keanu Reeves|John Wick|John Wick
Tom Cruise|Ethan Hunt|Mission: Impossible
Tom Cruise|Maverick|Top Gun
Matt Damon|Jason Bourne|The Bourne Identity
Michael J. Fox|Marty McFly|Back to the Future
Christopher Lloyd|Doc Brown|Back to the Future
Sylvester Stallone|Rocky Balboa|Rocky
Sylvester Stallone|John Rambo|First Blood
Clint Eastwood|Harry Callahan (Dirty Harry)|Dirty Harry
Robert De Niro|Travis Bickle|Taxi Driver
Robert De Niro|Jake LaMotta|Raging Bull
Marlon Brando|Vito Corleone|The Godfather
Al Pacino|Michael Corleone|The Godfather
Al Pacino|Tony Montana|Scarface
John Travolta|Vincent Vega|Pulp Fiction
Samuel L. Jackson|Jules Winnfield|Pulp Fiction
Uma Thurman|Mia Wallace|Pulp Fiction
Uma Thurman|The Bride (Beatrix Kiddo)|Kill Bill
Jack Nicholson|Jack Torrance|The Shining
Jack Nicholson|Randle McMurphy|One Flew Over the Cuckoo's Nest
Anthony Perkins|Norman Bates|Psycho
Janet Leigh|Marion Crane|Psycho
Vivien Leigh|Scarlett O'Hara|Gone with the Wind
Clark Gable|Rhett Butler|Gone with the Wind
Humphrey Bogart|Rick Blaine|Casablanca
Ingrid Bergman|Ilsa Lund|Casablanca
Judy Garland|Dorothy Gale|The Wizard of Oz
Audrey Hepburn|Holly Golightly|Breakfast at Tiffany's
Audrey Hepburn|Eliza Doolittle|My Fair Lady
Julie Andrews|Maria von Trapp|The Sound of Music
Dustin Hoffman|Benjamin Braddock|The Graduate
Anne Bancroft|Mrs Robinson|The Graduate
Peter O'Toole|T. E. Lawrence|Lawrence of Arabia
Charlton Heston|Judah Ben-Hur|Ben-Hur
Kirk Douglas|Spartacus|Spartacus
Jodie Foster|Iris|Taxi Driver
Tom Hanks|Woody (voice)|Toy Story
Tim Allen|Buzz Lightyear (voice)|Toy Story
Mike Myers|Shrek (voice)|Shrek
Eddie Murphy|Donkey (voice)|Shrek
Robin Williams|The Genie (voice)|Aladdin
James Earl Jones|Mufasa (voice)|The Lion King
Jeremy Irons|Scar (voice)|The Lion King
Idina Menzel|Elsa (voice)|Frozen
Johnny Depp|Captain Jack Sparrow|Pirates of the Caribbean: The Curse of the Black Pearl
Johnny Depp|Edward Scissorhands|Edward Scissorhands
Orlando Bloom|Legolas|The Lord of the Rings
Viggo Mortensen|Aragorn|The Lord of the Rings
Elijah Wood|Frodo Baggins|The Lord of the Rings
Sean Astin|Samwise Gamgee|The Lord of the Rings
Andy Serkis|Gollum|The Lord of the Rings
Ian McKellen|Gandalf|The Lord of the Rings
Martin Freeman|Bilbo Baggins|The Hobbit
Daniel Radcliffe|Harry Potter|Harry Potter and the Philosopher's Stone
Emma Watson|Hermione Granger|Harry Potter and the Philosopher's Stone
Rupert Grint|Ron Weasley|Harry Potter and the Philosopher's Stone
Alan Rickman|Severus Snape|Harry Potter and the Philosopher's Stone
Maggie Smith|Minerva McGonagall|Harry Potter and the Philosopher's Stone
Robbie Coltrane|Rubeus Hagrid|Harry Potter and the Philosopher's Stone
Ralph Fiennes|Lord Voldemort|Harry Potter and the Goblet of Fire
Gary Oldman|Sirius Black|Harry Potter and the Prisoner of Azkaban
Helena Bonham Carter|Bellatrix Lestrange|Harry Potter and the Order of the Phoenix
Jennifer Lawrence|Katniss Everdeen|The Hunger Games
Kristen Stewart|Bella Swan|Twilight
Robert Pattinson|Edward Cullen|Twilight
Robert Downey Jr.|Tony Stark (Iron Man)|Iron Man
Chris Evans|Steve Rogers (Captain America)|Captain America: The First Avenger
Chris Hemsworth|Thor|Thor
Scarlett Johansson|Natasha Romanoff (Black Widow)|Iron Man 2
Tom Hiddleston|Loki|Thor
Chadwick Boseman|T'Challa (Black Panther)|Black Panther
Benedict Cumberbatch|Doctor Strange|Doctor Strange
Josh Brolin|Thanos|Avengers: Infinity War
Samuel L. Jackson|Nick Fury|Iron Man
Ryan Reynolds|Deadpool|Deadpool
Hugh Jackman|Wolverine|X-Men
Gal Gadot|Wonder Woman|Wonder Woman
Margot Robbie|Harley Quinn|Suicide Squad
Margot Robbie|Barbie|Barbie
Ryan Gosling|Ken|Barbie
Leonardo DiCaprio|Jack Dawson|Titanic
Kate Winslet|Rose DeWitt Bukater|Titanic
Leonardo DiCaprio|Jordan Belfort|The Wolf of Wall Street
Leonardo DiCaprio|Dom Cobb|Inception
Christian Bale|Patrick Bateman|American Psycho
Matthew Broderick|Ferris Bueller|Ferris Bueller's Day Off
Patrick Swayze|Johnny Castle|Dirty Dancing
Jennifer Grey|Frances "Baby" Houseman|Dirty Dancing
John Travolta|Danny Zuko|Grease
Olivia Newton-John|Sandy Olsson|Grease
John Travolta|Tony Manero|Saturday Night Fever
Julia Roberts|Vivian Ward|Pretty Woman
Hugh Grant|William Thacker|Notting Hill
Hugh Grant|Charles|Four Weddings and a Funeral
Renée Zellweger|Bridget Jones|Bridget Jones's Diary
Colin Firth|Mark Darcy|Bridget Jones's Diary
Meryl Streep|Miranda Priestly|The Devil Wears Prada
Anne Hathaway|Andy Sachs|The Devil Wears Prada
Lindsay Lohan|Cady Heron|Mean Girls
Rachel McAdams|Regina George|Mean Girls
Reese Witherspoon|Elle Woods|Legally Blonde
Bill Murray|Phil Connors|Groundhog Day
Bill Murray|Peter Venkman|Ghostbusters
Dan Aykroyd|Ray Stantz|Ghostbusters
Jim Carrey|Ace Ventura|Ace Ventura: Pet Detective
Jim Carrey|Truman Burbank|The Truman Show
Jim Carrey|The Grinch|How the Grinch Stole Christmas
Macaulay Culkin|Kevin McCallister|Home Alone
Will Ferrell|Buddy|Elf
Sacha Baron Cohen|Borat|Borat
Mike Myers|Austin Powers|Austin Powers: International Man of Mystery
Ben Stiller|Derek Zoolander|Zoolander
Steve Carell|Gru (voice)|Despicable Me
Morgan Freeman|Ellis "Red" Redding|The Shawshank Redemption
Tim Robbins|Andy Dufresne|The Shawshank Redemption
Tom Hanks|Chuck Noland|Cast Away
Tom Hanks|Captain John H. Miller|Saving Private Ryan
Liam Neeson|Oskar Schindler|Schindler's List
Liam Neeson|Bryan Mills|Taken
Ralph Fiennes|Amon Göth|Schindler's List
Mel Gibson|William Wallace|Braveheart
Mel Gibson|Max Rockatansky|Mad Max
Charlize Theron|Imperator Furiosa|Mad Max: Fury Road
Brad Pitt|Tyler Durden|Fight Club
Edward Norton|The Narrator|Fight Club
Kevin Spacey|Verbal Kint|The Usual Suspects
Gene Hackman|Popeye Doyle|The French Connection
Roy Scheider|Chief Martin Brody|Jaws
Robert Shaw|Quint|Jaws
Richard Dreyfuss|Matt Hooper|Jaws
Sam Neill|Dr Alan Grant|Jurassic Park
Jeff Goldblum|Dr Ian Malcolm|Jurassic Park
Chris Pratt|Owen Grady|Jurassic World
Chris Pratt|Peter Quill (Star-Lord)|Guardians of the Galaxy
Zoe Saldaña|Neytiri|Avatar
Timothée Chalamet|Paul Atreides|Dune
Matthew McConaughey|Joseph Cooper|Interstellar
Joaquin Phoenix|Commodus|Gladiator
Paul Mescal|Lucius|Gladiator II
Austin Butler|Elvis Presley|Elvis
Taron Egerton|Elton John|Rocketman
Hugh Jackman|P. T. Barnum|The Greatest Showman
Emma Stone|Cruella de Vil|Cruella
Glenn Close|Cruella de Vil|101 Dalmatians
Angelina Jolie|Maleficent|Maleficent
Emma Watson|Belle|Beauty and the Beast
Lily James|Cinderella|Cinderella
Amy Adams|Giselle|Enchanted
Hugh Grant|Phoenix Buchanan|Paddington 2
Nicole Kidman|Satine|Moulin Rouge!
Ewan McGregor|Mark Renton|Trainspotting
Robert Carlyle|Begbie|Trainspotting
Bob Hoskins|Eddie Valiant|Who Framed Roger Rabbit
Michael Caine|Charlie Croker|The Italian Job
Michael Caine|Alfie Elkins|Alfie
Michael Caine|Jack Carter|Get Carter
Michael Caine|Alfred Pennyworth|Batman Begins
Sean Connery|Henry Jones Sr.|Indiana Jones and the Last Crusade
Anthony Hopkins|Odin|Thor
Christopher Lee|Saruman|The Lord of the Rings
Christopher Lee|Count Dooku|Star Wars: Episode II – Attack of the Clones
Ian McDiarmid|Emperor Palpatine|Return of the Jedi
Frank Oz|Yoda (voice)|The Empire Strikes Back
Peter Mayhew|Chewbacca|Star Wars
Daisy Ridley|Rey|Star Wars: The Force Awakens
Adam Driver|Kylo Ren|Star Wars: The Force Awakens
""", 3)
for actor, ch, film in film_roles:
    c = ch.replace(" (voice)", "")
    voice = "(voice)" in ch
    f.add("Actors & Roles", 2, f"Who {'voiced' if voice else 'played'} {c} in '{film}'?", actor)
    f.add("Actors & Roles", 2, f"Which character did {actor} {'voice' if voice else 'play'} in '{film}'?", c)

tv_roles = table("""
John Cleese|Basil Fawlty|Fawlty Towers
Prunella Scales|Sybil Fawlty|Fawlty Towers
Andrew Sachs|Manuel|Fawlty Towers
David Jason|Del Boy Trotter|Only Fools and Horses
Nicholas Lyndhurst|Rodney Trotter|Only Fools and Horses
Roger Lloyd-Pack|Trigger|Only Fools and Horses
David Jason|Inspector Jack Frost|A Touch of Frost
David Jason|Granville|Open All Hours
Ronnie Barker|Arkwright|Open All Hours
Ronnie Barker|Norman Stanley Fletcher|Porridge
Richard Briers|Tom Good|The Good Life
Penelope Keith|Margo Leadbetter|The Good Life
Arthur Lowe|Captain Mainwaring|Dad's Army
Clive Dunn|Lance Corporal Jones|Dad's Army
Richard Wilson|Victor Meldrew|One Foot in the Grave
Patricia Routledge|Hyacinth Bucket|Keeping Up Appearances
Rowan Atkinson|Edmund Blackadder|Blackadder
Tony Robinson|Baldrick|Blackadder
Rowan Atkinson|Mr Bean|Mr. Bean
Michael Crawford|Frank Spencer|Some Mothers Do 'Ave 'Em
Dermot Morgan|Father Ted Crilly|Father Ted
Ardal O'Hanlon|Father Dougal McGuire|Father Ted
Ricky Gervais|David Brent|The Office (UK)
Mackenzie Crook|Gareth Keenan|The Office (UK)
Martin Freeman|Tim Canterbury|The Office (UK)
Steve Coogan|Alan Partridge|I'm Alan Partridge
Jennifer Saunders|Edina Monsoon|Absolutely Fabulous
Joanna Lumley|Patsy Stone|Absolutely Fabulous
Dawn French|Geraldine Granger|The Vicar of Dibley
Ruth Jones|Nessa Jenkins|Gavin & Stacey
James Corden|Smithy|Gavin & Stacey
Rob Brydon|Uncle Bryn|Gavin & Stacey
David Mitchell|Mark Corrigan|Peep Show
Robert Webb|Jeremy Usborne|Peep Show
Chris O'Dowd|Roy|The IT Crowd
Richard Ayoade|Maurice Moss|The IT Crowd
Peter Capaldi|Malcolm Tucker|The Thick of It
Martin Clunes|Martin Ellingham|Doc Martin
Phoebe Waller-Bridge|Fleabag|Fleabag
Jodie Comer|Villanelle|Killing Eve
Sandra Oh|Eve Polastri|Killing Eve
Adrian Dunbar|Ted Hastings|Line of Duty
Martin Compston|Steve Arnott|Line of Duty
Vicky McClure|Kate Fleming|Line of Duty
Cillian Murphy|Tommy Shelby|Peaky Blinders
Helen McCrory|Polly Gray|Peaky Blinders
Aidan Turner|Ross Poldark|Poldark
Michelle Dockery|Lady Mary Crawley|Downton Abbey
Hugh Bonneville|Robert Crawley, Earl of Grantham|Downton Abbey
Maggie Smith|Violet Crawley, Dowager Countess|Downton Abbey
Benedict Cumberbatch|Sherlock Holmes|Sherlock
Martin Freeman|Dr John Watson|Sherlock
Idris Elba|John Luther|Luther
John Thaw|Inspector Morse|Inspector Morse
Kevin Whately|Robbie Lewis|Inspector Morse
Shaun Evans|Endeavour Morse|Endeavour
Helen Mirren|Jane Tennison|Prime Suspect
Sarah Lancashire|Catherine Cawood|Happy Valley
David Tennant|Alec Hardy|Broadchurch
Olivia Colman|Ellie Miller|Broadchurch
Olivia Colman|Queen Elizabeth II|The Crown
Claire Foy|Queen Elizabeth II|The Crown
Imelda Staunton|Queen Elizabeth II|The Crown
John Simm|Sam Tyler|Life on Mars
Philip Glenister|Gene Hunt|Life on Mars
Leonard Rossiter|Rigsby|Rising Damp
Paul Eddington|Jim Hacker|Yes Minister
Nigel Hawthorne|Sir Humphrey Appleby|Yes Minister
Gorden Kaye|René Artois|'Allo 'Allo!
Ricky Tomlinson|Jim Royle|The Royle Family
Brendan O'Carroll|Agnes Brown|Mrs. Brown's Boys
Simon Bird|Will McKenzie|The Inbetweeners
Matt LeBlanc|Joey Tribbiani|Friends
Jennifer Aniston|Rachel Green|Friends
Courteney Cox|Monica Geller|Friends
Lisa Kudrow|Phoebe Buffay|Friends
Matthew Perry|Chandler Bing|Friends
David Schwimmer|Ross Geller|Friends
Kelsey Grammer|Frasier Crane|Frasier
David Hyde Pierce|Niles Crane|Frasier
Jim Parsons|Sheldon Cooper|The Big Bang Theory
Steve Carell|Michael Scott|The Office (US)
Rainn Wilson|Dwight Schrute|The Office (US)
Amy Poehler|Leslie Knope|Parks and Recreation
Nick Offerman|Ron Swanson|Parks and Recreation
Andy Samberg|Jake Peralta|Brooklyn Nine-Nine
Neil Patrick Harris|Barney Stinson|How I Met Your Mother
Jason Alexander|George Costanza|Seinfeld
Julia Louis-Dreyfus|Elaine Benes|Seinfeld
Julia Louis-Dreyfus|Selina Meyer|Veep
Sarah Jessica Parker|Carrie Bradshaw|Sex and the City
Kim Cattrall|Samantha Jones|Sex and the City
Will Smith|Will Smith|The Fresh Prince of Bel-Air
Bryan Cranston|Walter White|Breaking Bad
Aaron Paul|Jesse Pinkman|Breaking Bad
Bob Odenkirk|Saul Goodman|Better Call Saul
James Gandolfini|Tony Soprano|The Sopranos
Jon Hamm|Don Draper|Mad Men
Elisabeth Moss|Peggy Olson|Mad Men
Elisabeth Moss|June Osborne (Offred)|The Handmaid's Tale
Dominic West|Jimmy McNulty|The Wire
Idris Elba|Stringer Bell|The Wire
Michael K. Williams|Omar Little|The Wire
David Duchovny|Fox Mulder|The X-Files
Gillian Anderson|Dana Scully|The X-Files
Gillian Anderson|Jean Milburn|Sex Education
Kyle MacLachlan|Dale Cooper|Twin Peaks
Kiefer Sutherland|Jack Bauer|24
Hugh Laurie|Gregory House|House
Martin Sheen|Josiah Bartlet|The West Wing
Kevin Spacey|Frank Underwood|House of Cards
Claire Danes|Carrie Mathison|Homeland
Damian Lewis|Nicholas Brody|Homeland
Sarah Michelle Gellar|Buffy Summers|Buffy the Vampire Slayer
Millie Bobby Brown|Eleven|Stranger Things
David Harbour|Jim Hopper|Stranger Things
Winona Ryder|Joyce Byers|Stranger Things
Emilia Clarke|Daenerys Targaryen|Game of Thrones
Kit Harington|Jon Snow|Game of Thrones
Peter Dinklage|Tyrion Lannister|Game of Thrones
Lena Headey|Cersei Lannister|Game of Thrones
Maisie Williams|Arya Stark|Game of Thrones
Sophie Turner|Sansa Stark|Game of Thrones
Sean Bean|Ned Stark|Game of Thrones
Andrew Lincoln|Rick Grimes|The Walking Dead
Norman Reedus|Daryl Dixon|The Walking Dead
Michael C. Hall|Dexter Morgan|Dexter
Brian Cox|Logan Roy|Succession
Jeremy Strong|Kendall Roy|Succession
Sarah Snook|Shiv Roy|Succession
Jason Sudeikis|Ted Lasso|Ted Lasso
Brett Goldstein|Roy Kent|Ted Lasso
Pedro Pascal|Joel Miller|The Last of Us
Bella Ramsey|Ellie|The Last of Us
Pedro Pascal|Din Djarin (the Mandalorian)|The Mandalorian
Jeremy Allen White|Carmy Berzatto|The Bear
Adam Scott|Mark Scout|Severance
Anya Taylor-Joy|Beth Harmon|The Queen's Gambit
Jenna Ortega|Wednesday Addams|Wednesday
Zendaya|Rue Bennett|Euphoria
Regé-Jean Page|Simon Basset, Duke of Hastings|Bridgerton
Kevin Costner|John Dutton|Yellowstone
Antony Starr|Homelander|The Boys
Karl Urban|Billy Butcher|The Boys
Henry Cavill|Geralt of Rivia|The Witcher
Catherine O'Hara|Moira Rose|Schitt's Creek
Eugene Levy|Johnny Rose|Schitt's Creek
Dan Levy|David Rose|Schitt's Creek
Asa Butterfield|Otis Milburn|Sex Education
Sam Heughan|Jamie Fraser|Outlander
Caitríona Balfe|Claire Fraser|Outlander
Travis Fimmel|Ragnar Lothbrok|Vikings
Matthew McConaughey|Rust Cohle|True Detective
Steve Buscemi|Nucky Thompson|Boardwalk Empire
Lee Jung-jae|Seong Gi-hun|Squid Game
Leonard Nimoy|Mr Spock|Star Trek
William Shatner|Captain James T. Kirk|Star Trek
Patrick Stewart|Captain Jean-Luc Picard|Star Trek: The Next Generation
Angela Lansbury|Jessica Fletcher|Murder, She Wrote
Peter Falk|Columbo|Columbo
Telly Savalas|Kojak|Kojak
Tom Selleck|Thomas Magnum|Magnum, P.I.
Mr. T|B.A. Baracus|The A-Team
George Peppard|Hannibal Smith|The A-Team
David Hasselhoff|Michael Knight|Knight Rider
David Hasselhoff|Mitch Buchannon|Baywatch
Larry Hagman|J.R. Ewing|Dallas
Joan Collins|Alexis Carrington|Dynasty
Henry Winkler|Arthur "Fonzie" Fonzarelli|Happy Days
Alan Alda|Hawkeye Pierce|M*A*S*H
Ted Danson|Sam Malone|Cheers
Barbara Windsor|Peggy Mitchell|EastEnders
Steve McFadden|Phil Mitchell|EastEnders
Ross Kemp|Grant Mitchell|EastEnders
Adam Woodyatt|Ian Beale|EastEnders
June Brown|Dot Cotton|EastEnders
Leslie Grantham|Den Watts|EastEnders
Anita Dobson|Angie Watts|EastEnders
Danny Dyer|Mick Carter|EastEnders
William Roache|Ken Barlow|Coronation Street
Jean Alexander|Hilda Ogden|Coronation Street
Julie Goodyear|Bet Lynch|Coronation Street
David Neilson|Roy Cropper|Coronation Street
Kylie Minogue|Charlene Robinson|Neighbours
Jason Donovan|Scott Robinson|Neighbours
Ray Meagher|Alf Stewart|Home and Away
John Nettles|Jim Bergerac|Bergerac
John Nettles|DCI Tom Barnaby|Midsomer Murders
Ian McShane|Lovejoy|Lovejoy
George Cole|Arthur Daley|Minder
Bill Owen|Compo|Last of the Summer Wine
Nicola Walker|Cassie Stuart|Unforgotten
Suranne Jones|Gemma Foster|Doctor Foster
Keeley Hawes|Julia Montague|Bodyguard
Richard Madden|David Budd|Bodyguard
Lisa McGee — skip|-|-
Saoirse-Monica Jackson|Erin Quinn|Derry Girls
Siobhán McSweeney|Sister Michael|Derry Girls
""", 3)
for actor, ch, show in tv_roles:
    if ch == "-":
        continue
    if ch != "Queen Elizabeth II":
        t.add("Actors & Roles", 2, f"Who played {ch} in the TV series '{show}'?", actor)
    if actor != ch:
        t.add("Actors & Roles", 2, f"Which character did {actor} play in the TV series '{show}'?", ch)
f.write()
t.write()
