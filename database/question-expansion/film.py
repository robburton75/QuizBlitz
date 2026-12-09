from qlib import Bank, table

b = Bank("film_expansion.csv", "Film")

bp = table("""
1940|Gone with the Wind
1941|Rebecca
1942|How Green Was My Valley
1943|Mrs. Miniver
1944|Casablanca
1945|Going My Way
1946|The Lost Weekend
1947|The Best Years of Our Lives
1948|Gentleman's Agreement
1949|Hamlet
1950|All the King's Men
1951|All About Eve
1952|An American in Paris
1953|The Greatest Show on Earth
1954|From Here to Eternity
1955|On the Waterfront
1956|Marty
1957|Around the World in 80 Days
1958|The Bridge on the River Kwai
1959|Gigi
1960|Ben-Hur
1961|The Apartment
1962|West Side Story
1963|Lawrence of Arabia
1964|Tom Jones
1965|My Fair Lady
1966|The Sound of Music
1967|A Man for All Seasons
1968|In the Heat of the Night
1969|Oliver!
1970|Midnight Cowboy
1971|Patton
1972|The French Connection
1973|The Godfather
1974|The Sting
1975|The Godfather Part II
1976|One Flew Over the Cuckoo's Nest
1977|Rocky
1978|Annie Hall
1979|The Deer Hunter
1980|Kramer vs. Kramer
1981|Ordinary People
1982|Chariots of Fire
1983|Gandhi
1984|Terms of Endearment
1985|Amadeus
1986|Out of Africa
1987|Platoon
1988|The Last Emperor
1989|Rain Man
1990|Driving Miss Daisy
1991|Dances with Wolves
1992|The Silence of the Lambs
1993|Unforgiven
1994|Schindler's List
1995|Forrest Gump
1996|Braveheart
1997|The English Patient
1998|Titanic
1999|Shakespeare in Love
2000|American Beauty
2001|Gladiator
2002|A Beautiful Mind
2003|Chicago
2004|The Lord of the Rings: The Return of the King
2005|Million Dollar Baby
2006|Crash
2007|The Departed
2008|No Country for Old Men
2009|Slumdog Millionaire
2010|The Hurt Locker
2011|The King's Speech
2012|The Artist
2013|Argo
2014|12 Years a Slave
2015|Birdman
2016|Spotlight
2017|Moonlight
2018|The Shape of Water
2019|Green Book
2020|Parasite
2021|Nomadland
2022|CODA
2023|Everything Everywhere All at Once
2024|Oppenheimer
2025|Anora
""", 2)
for yr, film in bp:
    y = int(yr)
    d = 2 if y >= 1990 else 3 if y >= 1960 else 4
    b.add("Best Picture Winners", d, f"Which film won the Oscar for Best Picture at the {yr} Academy Awards ceremony?", film)

films = table("""
Jaws|Steven Spielberg|1975|1
E.T. the Extra-Terrestrial|Steven Spielberg|1982|1
Jurassic Park|Steven Spielberg|1993|1
Raiders of the Lost Ark|Steven Spielberg|1981|1
Saving Private Ryan|Steven Spielberg|1998|2
Close Encounters of the Third Kind|Steven Spielberg|1977|2
Catch Me If You Can|Steven Spielberg|2002|2
Minority Report|Steven Spielberg|2002|3
War of the Worlds (2005)|Steven Spielberg|2005|3
Lincoln|Steven Spielberg|2012|3
Bridge of Spies|Steven Spielberg|2015|3
Ready Player One|Steven Spielberg|2018|3
The Fabelmans|Steven Spielberg|2022|3
Pulp Fiction|Quentin Tarantino|1994|1
Reservoir Dogs|Quentin Tarantino|1992|2
Kill Bill: Volume 1|Quentin Tarantino|2003|2
Inglourious Basterds|Quentin Tarantino|2009|2
Django Unchained|Quentin Tarantino|2012|2
Jackie Brown|Quentin Tarantino|1997|3
The Hateful Eight|Quentin Tarantino|2015|3
Once Upon a Time in Hollywood|Quentin Tarantino|2019|2
The Dark Knight|Christopher Nolan|2008|1
Inception|Christopher Nolan|2010|1
Interstellar|Christopher Nolan|2014|1
Memento|Christopher Nolan|2000|2
The Prestige|Christopher Nolan|2006|2
Dunkirk|Christopher Nolan|2017|2
Tenet|Christopher Nolan|2020|2
Batman Begins|Christopher Nolan|2005|2
Goodfellas|Martin Scorsese|1990|2
Taxi Driver|Martin Scorsese|1976|2
Raging Bull|Martin Scorsese|1980|2
The Wolf of Wall Street|Martin Scorsese|2013|2
Casino|Martin Scorsese|1995|3
Gangs of New York|Martin Scorsese|2002|3
Shutter Island|Martin Scorsese|2010|2
The Aviator|Martin Scorsese|2004|3
The Irishman|Martin Scorsese|2019|3
Killers of the Flower Moon|Martin Scorsese|2023|3
Hugo|Martin Scorsese|2011|3
Psycho|Alfred Hitchcock|1960|1
The Birds|Alfred Hitchcock|1963|2
Vertigo|Alfred Hitchcock|1958|2
Rear Window|Alfred Hitchcock|1954|2
North by Northwest|Alfred Hitchcock|1959|2
The 39 Steps (1935)|Alfred Hitchcock|1935|3
Dial M for Murder|Alfred Hitchcock|1954|3
Strangers on a Train|Alfred Hitchcock|1951|3
Notorious|Alfred Hitchcock|1946|4
2001: A Space Odyssey|Stanley Kubrick|1968|2
A Clockwork Orange|Stanley Kubrick|1971|2
The Shining|Stanley Kubrick|1980|2
Full Metal Jacket|Stanley Kubrick|1987|2
Dr. Strangelove|Stanley Kubrick|1964|3
Barry Lyndon|Stanley Kubrick|1975|3
Eyes Wide Shut|Stanley Kubrick|1999|3
Spartacus|Stanley Kubrick|1960|3
The Godfather|Francis Ford Coppola|1972|1
Apocalypse Now|Francis Ford Coppola|1979|2
The Conversation|Francis Ford Coppola|1974|4
Star Wars (1977)|George Lucas|1977|1
American Graffiti|George Lucas|1973|3
Alien|Ridley Scott|1979|1
Blade Runner|Ridley Scott|1982|2
Gladiator|Ridley Scott|2000|1
Thelma & Louise|Ridley Scott|1991|2
Black Hawk Down|Ridley Scott|2001|3
The Martian|Ridley Scott|2015|2
Napoleon (2023)|Ridley Scott|2023|3
The Terminator|James Cameron|1984|1
Terminator 2: Judgment Day|James Cameron|1991|2
Aliens|James Cameron|1986|2
Titanic|James Cameron|1997|1
Avatar|James Cameron|2009|1
True Lies|James Cameron|1994|3
The Abyss|James Cameron|1989|3
The Lord of the Rings: The Fellowship of the Ring|Peter Jackson|2001|1
The Hobbit: An Unexpected Journey|Peter Jackson|2012|2
King Kong (2005)|Peter Jackson|2005|3
Heavenly Creatures|Peter Jackson|1994|4
Fargo|Joel and Ethan Coen|1996|2
The Big Lebowski|Joel and Ethan Coen|1998|2
O Brother, Where Art Thou?|Joel and Ethan Coen|2000|2
No Country for Old Men|Joel and Ethan Coen|2007|2
True Grit (2010)|Joel and Ethan Coen|2010|3
Raising Arizona|Joel and Ethan Coen|1987|3
Fight Club|David Fincher|1999|1
Se7en|David Fincher|1995|2
The Social Network|David Fincher|2010|2
Gone Girl|David Fincher|2014|2
Zodiac|David Fincher|2007|3
The Curious Case of Benjamin Button|David Fincher|2008|3
Back to the Future|Robert Zemeckis|1985|1
Forrest Gump|Robert Zemeckis|1994|1
Who Framed Roger Rabbit|Robert Zemeckis|1988|2
Cast Away|Robert Zemeckis|2000|2
The Polar Express|Robert Zemeckis|2004|3
Schindler's List|Steven Spielberg|1993|1
The Matrix|The Wachowskis|1999|1
Edward Scissorhands|Tim Burton|1990|1
Beetlejuice|Tim Burton|1988|2
Batman (1989)|Tim Burton|1989|2
Charlie and the Chocolate Factory (2005)|Tim Burton|2005|2
Sweeney Todd: The Demon Barber of Fleet Street|Tim Burton|2007|2
Corpse Bride|Tim Burton|2005|3
Big Fish|Tim Burton|2003|3
Sleepy Hollow|Tim Burton|1999|3
Mars Attacks!|Tim Burton|1996|3
The Grand Budapest Hotel|Wes Anderson|2014|2
Moonrise Kingdom|Wes Anderson|2012|3
The Royal Tenenbaums|Wes Anderson|2001|3
Fantastic Mr. Fox|Wes Anderson|2009|3
Isle of Dogs|Wes Anderson|2018|3
Asteroid City|Wes Anderson|2023|3
Lost in Translation|Sofia Coppola|2003|2
Barbie|Greta Gerwig|2023|1
Lady Bird|Greta Gerwig|2017|2
Little Women (2019)|Greta Gerwig|2019|2
Get Out|Jordan Peele|2017|2
Us|Jordan Peele|2019|3
Nope|Jordan Peele|2022|3
Black Panther|Ryan Coogler|2018|2
Creed|Ryan Coogler|2015|3
Sinners|Ryan Coogler|2025|3
Dune (2021)|Denis Villeneuve|2021|2
Arrival|Denis Villeneuve|2016|2
Blade Runner 2049|Denis Villeneuve|2017|2
Sicario|Denis Villeneuve|2015|3
Prisoners|Denis Villeneuve|2013|3
Parasite|Bong Joon-ho|2019|2
Snowpiercer|Bong Joon-ho|2013|3
Okja|Bong Joon-ho|2017|3
Crouching Tiger, Hidden Dragon|Ang Lee|2000|2
Life of Pi|Ang Lee|2012|2
Brokeback Mountain|Ang Lee|2005|2
Sense and Sensibility (1995)|Ang Lee|1995|3
Pan's Labyrinth|Guillermo del Toro|2006|2
The Shape of Water|Guillermo del Toro|2017|2
Hellboy (2004)|Guillermo del Toro|2004|3
Gravity|Alfonso Cuarón|2013|2
Roma|Alfonso Cuarón|2018|2
Harry Potter and the Prisoner of Azkaban|Alfonso Cuarón|2004|2
Children of Men|Alfonso Cuarón|2006|3
Birdman|Alejandro González Iñárritu|2014|2
The Revenant|Alejandro González Iñárritu|2015|2
Babel|Alejandro González Iñárritu|2006|3
Amores perros|Alejandro González Iñárritu|2000|4
Slumdog Millionaire|Danny Boyle|2008|1
Trainspotting|Danny Boyle|1996|1
28 Days Later|Danny Boyle|2002|2
127 Hours|Danny Boyle|2010|2
Sunshine (2007)|Danny Boyle|2007|3
Lock, Stock and Two Smoking Barrels|Guy Ritchie|1998|1
Snatch|Guy Ritchie|2000|1
Sherlock Holmes (2009)|Guy Ritchie|2009|2
Aladdin (2019)|Guy Ritchie|2019|3
The Gentlemen|Guy Ritchie|2019|2
Four Weddings and a Funeral|Mike Newell|1994|2
Notting Hill|Roger Michell|1999|2
Love Actually|Richard Curtis|2003|1
About Time|Richard Curtis|2013|2
Bridget Jones's Diary|Sharon Maguire|2001|3
Shaun of the Dead|Edgar Wright|2004|1
Hot Fuzz|Edgar Wright|2007|1
The World's End|Edgar Wright|2013|2
Baby Driver|Edgar Wright|2017|2
Scott Pilgrim vs. the World|Edgar Wright|2010|2
Skyfall|Sam Mendes|2012|2
1917|Sam Mendes|2019|2
Spectre|Sam Mendes|2015|2
Road to Perdition|Sam Mendes|2002|3
Casino Royale (2006)|Martin Campbell|2006|3
GoldenEye|Martin Campbell|1995|3
No Time to Die|Cary Joji Fukunaga|2021|3
The King's Speech|Tom Hooper|2010|2
Les Misérables (2012)|Tom Hooper|2012|2
Billy Elliot|Stephen Daldry|2000|2
The Full Monty|Peter Cattaneo|1997|2
Atonement|Joe Wright|2007|2
Pride & Prejudice (2005)|Joe Wright|2005|2
Darkest Hour|Joe Wright|2017|3
Paddington|Paul King|2014|2
Wonka|Paul King|2023|2
Harry Potter and the Philosopher's Stone|Chris Columbus|2001|1
Home Alone|Chris Columbus|1990|1
Mrs. Doubtfire|Chris Columbus|1993|2
Harry Potter and the Goblet of Fire|Mike Newell|2005|3
Harry Potter and the Deathly Hallows – Part 2|David Yates|2011|2
Fantastic Beasts and Where to Find Them|David Yates|2016|3
The Silence of the Lambs|Jonathan Demme|1991|2
Philadelphia|Jonathan Demme|1993|3
The Shawshank Redemption|Frank Darabont|1994|1
The Green Mile|Frank Darabont|1999|2
Rocky|John G. Avildsen|1976|2
The Karate Kid (1984)|John G. Avildsen|1984|3
Top Gun|Tony Scott|1986|1
Top Gun: Maverick|Joseph Kosinski|2022|2
Mission: Impossible (1996)|Brian De Palma|1996|2
Scarface (1983)|Brian De Palma|1983|2
Carrie (1976)|Brian De Palma|1976|3
The Untouchables|Brian De Palma|1987|3
Die Hard|John McTiernan|1988|1
Predator|John McTiernan|1987|2
The Hunt for Red October|John McTiernan|1990|3
Halloween (1978)|John Carpenter|1978|2
The Thing (1982)|John Carpenter|1982|2
Escape from New York|John Carpenter|1981|3
A Nightmare on Elm Street (1984)|Wes Craven|1984|2
Scream (1996)|Wes Craven|1996|2
The Exorcist|William Friedkin|1973|2
The French Connection|William Friedkin|1971|3
Rosemary's Baby|Roman Polanski|1968|3
Chinatown|Roman Polanski|1974|2
The Pianist|Roman Polanski|2002|2
Platoon|Oliver Stone|1986|2
Wall Street|Oliver Stone|1987|2
JFK|Oliver Stone|1991|2
Born on the Fourth of July|Oliver Stone|1989|3
Ghostbusters (1984)|Ivan Reitman|1984|1
Groundhog Day|Harold Ramis|1993|2
Caddyshack|Harold Ramis|1980|3
The Breakfast Club|John Hughes|1985|1
Ferris Bueller's Day Off|John Hughes|1986|1
Sixteen Candles|John Hughes|1984|3
Planes, Trains and Automobiles|John Hughes|1987|3
When Harry Met Sally...|Rob Reiner|1989|2
This Is Spinal Tap|Rob Reiner|1984|2
Stand by Me|Rob Reiner|1986|2
The Princess Bride|Rob Reiner|1987|2
A Few Good Men|Rob Reiner|1992|2
Misery|Rob Reiner|1990|2
Pretty Woman|Garry Marshall|1990|2
Dirty Dancing|Emile Ardolino|1987|3
Grease|Randal Kleiser|1978|3
Saturday Night Fever|John Badham|1977|3
Mamma Mia!|Phyllida Lloyd|2008|2
The Iron Lady|Phyllida Lloyd|2011|3
Annie Hall|Woody Allen|1977|2
Manhattan|Woody Allen|1979|3
Midnight in Paris|Woody Allen|2011|3
Match Point|Woody Allen|2005|3
Some Like It Hot|Billy Wilder|1959|2
The Apartment|Billy Wilder|1960|3
Sunset Boulevard|Billy Wilder|1950|3
Double Indemnity|Billy Wilder|1944|4
Citizen Kane|Orson Welles|1941|1
Touch of Evil|Orson Welles|1958|4
It's a Wonderful Life|Frank Capra|1946|2
Mr. Smith Goes to Washington|Frank Capra|1939|3
The Wizard of Oz|Victor Fleming|1939|2
Gone with the Wind|Victor Fleming|1939|2
Casablanca|Michael Curtiz|1942|2
Lawrence of Arabia|David Lean|1962|2
The Bridge on the River Kwai|David Lean|1957|2
Doctor Zhivago|David Lean|1965|2
Brief Encounter|David Lean|1945|2
Great Expectations (1946)|David Lean|1946|3
Oliver Twist (1948)|David Lean|1948|4
The Third Man|Carol Reed|1949|2
Oliver!|Carol Reed|1968|3
Kind Hearts and Coronets|Robert Hamer|1949|4
The Ladykillers (1955)|Alexander Mackendrick|1955|4
Whisky Galore! (1949)|Alexander Mackendrick|1949|4
The Red Shoes|Michael Powell and Emeric Pressburger|1948|3
A Matter of Life and Death|Michael Powell and Emeric Pressburger|1946|4
Seven Samurai|Akira Kurosawa|1954|2
Rashomon|Akira Kurosawa|1950|3
Ran|Akira Kurosawa|1985|3
Yojimbo|Akira Kurosawa|1961|3
Spirited Away|Hayao Miyazaki|2001|1
My Neighbor Totoro|Hayao Miyazaki|1988|2
Princess Mononoke|Hayao Miyazaki|1997|2
Howl's Moving Castle|Hayao Miyazaki|2004|2
Kiki's Delivery Service|Hayao Miyazaki|1989|3
The Boy and the Heron|Hayao Miyazaki|2023|2
Ponyo|Hayao Miyazaki|2008|3
La Dolce Vita|Federico Fellini|1960|3
8½|Federico Fellini|1963|3
Bicycle Thieves|Vittorio De Sica|1948|3
Cinema Paradiso|Giuseppe Tornatore|1988|3
Life Is Beautiful|Roberto Benigni|1997|2
The Good, the Bad and the Ugly|Sergio Leone|1966|2
A Fistful of Dollars|Sergio Leone|1964|2
Once Upon a Time in the West|Sergio Leone|1968|3
Amélie|Jean-Pierre Jeunet|2001|2
Breathless (1960)|Jean-Luc Godard|1960|3
The 400 Blows|François Truffaut|1959|3
Léon: The Professional|Luc Besson|1994|2
The Fifth Element|Luc Besson|1997|2
The Seventh Seal|Ingmar Bergman|1957|3
Persona|Ingmar Bergman|1966|4
Metropolis|Fritz Lang|1927|3
M (1931)|Fritz Lang|1931|4
Nosferatu (1922)|F. W. Murnau|1922|3
Run Lola Run|Tom Tykwer|1998|3
The Lives of Others|Florian Henckel von Donnersmarck|2006|3
Downfall|Oliver Hirschbiegel|2004|3
Das Boot|Wolfgang Petersen|1981|3
Pan's Labyrinth (Spanish title El laberinto del fauno)|Guillermo del Toro|2006|4
All About My Mother|Pedro Almodóvar|1999|3
Volver|Pedro Almodóvar|2006|3
City of God|Fernando Meirelles|2002|3
Oldboy (2003)|Park Chan-wook|2003|3
The Handmaiden|Park Chan-wook|2016|3
Crocodile Dundee|Peter Faiman|1986|3
Mad Max: Fury Road|George Miller|2015|2
Mad Max (1979)|George Miller|1979|2
Babe|Chris Noonan|1995|3
Happy Feet|George Miller|2006|3
Moulin Rouge!|Baz Luhrmann|2001|2
Romeo + Juliet|Baz Luhrmann|1996|2
The Great Gatsby (2013)|Baz Luhrmann|2013|2
Elvis (2022)|Baz Luhrmann|2022|2
The Piano|Jane Campion|1993|3
The Power of the Dog|Jane Campion|2021|3
Jojo Rabbit|Taika Waititi|2019|2
Thor: Ragnarok|Taika Waititi|2017|2
What We Do in the Shadows (2014 film)|Taika Waititi and Jemaine Clement|2014|3
Hunt for the Wilderpeople|Taika Waititi|2016|3
Toy Story|John Lasseter|1995|2
Finding Nemo|Andrew Stanton|2003|2
WALL-E|Andrew Stanton|2008|2
Up|Pete Docter|2009|2
Inside Out|Pete Docter|2015|2
Monsters, Inc.|Pete Docter|2001|2
Soul|Pete Docter|2020|3
The Incredibles|Brad Bird|2004|2
Ratatouille|Brad Bird|2007|2
The Iron Giant|Brad Bird|1999|3
Coco|Lee Unkrich|2017|2
Toy Story 3|Lee Unkrich|2010|3
Frozen|Chris Buck and Jennifer Lee|2013|2
The Lion King (1994)|Roger Allers and Rob Minkoff|1994|3
Shrek|Andrew Adamson and Vicky Jenson|2001|3
Wallace & Gromit: The Curse of the Were-Rabbit|Nick Park and Steve Box|2005|3
Chicken Run|Peter Lord and Nick Park|2000|3
Avengers: Endgame|Anthony and Joe Russo|2019|2
Captain America: The Winter Soldier|Anthony and Joe Russo|2014|3
The Avengers (2012)|Joss Whedon|2012|2
Iron Man|Jon Favreau|2008|2
Elf|Jon Favreau|2003|2
The Jungle Book (2016)|Jon Favreau|2016|3
Guardians of the Galaxy|James Gunn|2014|2
Superman (2025)|James Gunn|2025|3
Spider-Man (2002)|Sam Raimi|2002|2
The Evil Dead|Sam Raimi|1981|2
Wonder Woman (2017)|Patty Jenkins|2017|2
Joker|Todd Phillips|2019|2
The Hangover|Todd Phillips|2009|2
Man of Steel|Zack Snyder|2013|3
300|Zack Snyder|2006|2
Superman (1978)|Richard Donner|1978|3
The Goonies|Richard Donner|1985|2
Lethal Weapon|Richard Donner|1987|2
The Omen (1976)|Richard Donner|1976|3
Gremlins|Joe Dante|1984|2
Poltergeist|Tobe Hooper|1982|3
Ghost|Jerry Zucker|1990|2
Airplane!|Jim Abrahams, David Zucker and Jerry Zucker|1980|3
The Naked Gun|David Zucker|1988|3
Dumb and Dumber|Peter Farrelly|1994|3
There's Something About Mary|Peter and Bobby Farrelly|1998|3
Green Book|Peter Farrelly|2018|3
Meet the Parents|Jay Roach|2000|3
Austin Powers: International Man of Mystery|Jay Roach|1997|3
Anchorman: The Legend of Ron Burgundy|Adam McKay|2004|3
The Big Short|Adam McKay|2015|3
Bridesmaids|Paul Feig|2011|3
Mean Girls|Mark Waters|2004|3
Clueless|Amy Heckerling|1995|3
Legally Blonde|Robert Luketic|2001|3
The Devil Wears Prada|David Frankel|2006|3
La La Land|Damien Chazelle|2016|2
Whiplash|Damien Chazelle|2014|2
Babylon (2022)|Damien Chazelle|2022|3
The Greatest Showman|Michael Gracey|2017|3
Bohemian Rhapsody (2018 film)|Bryan Singer|2018|3
Rocketman|Dexter Fletcher|2019|3
A Star Is Born (2018)|Bradley Cooper|2018|2
Maestro|Bradley Cooper|2023|3
Braveheart|Mel Gibson|1995|2
The Passion of the Christ|Mel Gibson|2004|3
Apocalypto|Mel Gibson|2006|3
Hacksaw Ridge|Mel Gibson|2016|3
Dances with Wolves|Kevin Costner|1990|2
Unforgiven|Clint Eastwood|1992|2
Million Dollar Baby|Clint Eastwood|2004|2
Gran Torino|Clint Eastwood|2008|2
American Sniper|Clint Eastwood|2014|3
Mystic River|Clint Eastwood|2003|3
Good Will Hunting|Gus Van Sant|1997|2
Milk|Gus Van Sant|2008|3
Boyhood|Richard Linklater|2014|2
Before Sunrise|Richard Linklater|1995|3
School of Rock|Richard Linklater|2003|2
Dazed and Confused|Richard Linklater|1993|3
Magnolia|Paul Thomas Anderson|1999|3
There Will Be Blood|Paul Thomas Anderson|2007|2
Boogie Nights|Paul Thomas Anderson|1997|3
Phantom Thread|Paul Thomas Anderson|2017|3
One Battle After Another|Paul Thomas Anderson|2025|3
Being John Malkovich|Spike Jonze|1999|3
Her|Spike Jonze|2013|2
Eternal Sunshine of the Spotless Mind|Michel Gondry|2004|2
Do the Right Thing|Spike Lee|1989|2
Malcolm X|Spike Lee|1992|2
BlacKkKlansman|Spike Lee|2018|3
Moonlight|Barry Jenkins|2016|2
12 Years a Slave|Steve McQueen|2013|2
Hunger (2008)|Steve McQueen|2008|3
Selma|Ava DuVernay|2014|3
Nomadland|Chloé Zhao|2020|2
Eternals|Chloé Zhao|2021|3
Hamnet|Chloé Zhao|2025|3
The Hurt Locker|Kathryn Bigelow|2008|2
Zero Dark Thirty|Kathryn Bigelow|2012|2
Point Break (1991)|Kathryn Bigelow|1991|3
Everything Everywhere All at Once|Daniel Kwan and Daniel Scheinert|2022|2
Oppenheimer|Christopher Nolan|2023|1
Anora|Sean Baker|2024|2
The Florida Project|Sean Baker|2017|3
Poor Things|Yorgos Lanthimos|2023|2
The Favourite|Yorgos Lanthimos|2018|2
The Lobster|Yorgos Lanthimos|2015|3
Saltburn|Emerald Fennell|2023|2
Promising Young Woman|Emerald Fennell|2020|3
Aftersun|Charlotte Wells|2022|3
The Zone of Interest|Jonathan Glazer|2023|3
Under the Skin|Jonathan Glazer|2013|3
Sexy Beast|Jonathan Glazer|2000|3
Ex Machina|Alex Garland|2014|2
Civil War (2024)|Alex Garland|2024|3
Annihilation|Alex Garland|2018|3
Hereditary|Ari Aster|2018|3
Midsommar|Ari Aster|2019|3
The Witch|Robert Eggers|2015|3
The Lighthouse|Robert Eggers|2019|3
The Northman|Robert Eggers|2022|3
Nosferatu (2024)|Robert Eggers|2024|3
District 9|Neill Blomkamp|2009|3
Drive|Nicolas Winding Refn|2011|3
Nightcrawler|Dan Gilroy|2014|3
Knives Out|Rian Johnson|2019|2
Star Wars: The Last Jedi|Rian Johnson|2017|3
Looper|Rian Johnson|2012|3
Star Wars: The Force Awakens|J. J. Abrams|2015|2
Star Trek (2009)|J. J. Abrams|2009|2
Super 8|J. J. Abrams|2011|3
The Empire Strikes Back|Irvin Kershner|1980|3
Return of the Jedi|Richard Marquand|1983|3
Rogue One|Gareth Edwards|2016|3
Godzilla (2014)|Gareth Edwards|2014|3
The Sixth Sense|M. Night Shyamalan|1999|2
Signs|M. Night Shyamalan|2002|3
Unbreakable|M. Night Shyamalan|2000|3
Split|M. Night Shyamalan|2016|3
The Usual Suspects|Bryan Singer|1995|2
X-Men (2000)|Bryan Singer|2000|3
Speed|Jan de Bont|1994|2
Twister (1996)|Jan de Bont|1996|3
Independence Day|Roland Emmerich|1996|2
The Day After Tomorrow|Roland Emmerich|2004|3
Armageddon|Michael Bay|1998|2
Transformers|Michael Bay|2007|2
Pearl Harbor|Michael Bay|2001|3
The Rock|Michael Bay|1996|3
Con Air|Simon West|1997|3
Face/Off|John Woo|1997|3
Total Recall (1990)|Paul Verhoeven|1990|2
RoboCop (1987)|Paul Verhoeven|1987|2
Basic Instinct|Paul Verhoeven|1992|3
Starship Troopers|Paul Verhoeven|1997|3
The Fugitive|Andrew Davis|1993|3
Rain Man|Barry Levinson|1988|2
Good Morning, Vietnam|Barry Levinson|1987|3
Dead Poets Society|Peter Weir|1989|2
The Truman Show|Peter Weir|1998|2
Master and Commander: The Far Side of the World|Peter Weir|2003|3
Witness (1985)|Peter Weir|1985|3
Picnic at Hanging Rock|Peter Weir|1975|3
Gandhi|Richard Attenborough|1982|2
Shadowlands|Richard Attenborough|1993|3
A Bridge Too Far|Richard Attenborough|1977|3
Chariots of Fire|Hugh Hudson|1981|2
The Killing Fields|Roland Joffé|1984|3
The Mission|Roland Joffé|1986|3
Educating Rita|Lewis Gilbert|1983|3
Alfie (1966)|Lewis Gilbert|1966|3
Kes|Ken Loach|1969|2
I, Daniel Blake|Ken Loach|2016|2
The Wind That Shakes the Barley|Ken Loach|2006|3
Secrets & Lies|Mike Leigh|1996|3
Vera Drake|Mike Leigh|2004|3
Withnail and I|Bruce Robinson|1987|2
Gregory's Girl|Bill Forsyth|1981|3
Local Hero|Bill Forsyth|1983|3
Monty Python and the Holy Grail|Terry Gilliam and Terry Jones|1975|2
Life of Brian|Terry Jones|1979|2
Brazil (1985)|Terry Gilliam|1985|3
12 Monkeys|Terry Gilliam|1995|3
A Fish Called Wanda|Charles Crichton|1988|2
The Italian Job (1969)|Peter Collinson|1969|2
Get Carter (1971)|Mike Hodges|1971|3
Zulu|Cy Endfield|1964|3
The Great Escape|John Sturges|1963|2
The Magnificent Seven (1960)|John Sturges|1960|3
The Dam Busters|Michael Anderson|1955|3
Goldfinger|Guy Hamilton|1964|2
Dr. No|Terence Young|1962|2
From Russia with Love|Terence Young|1963|3
The Spy Who Loved Me|Lewis Gilbert|1977|3
You Only Live Twice|Lewis Gilbert|1967|3
Mary Poppins|Robert Stevenson|1964|2
The Sound of Music|Robert Wise|1965|1
West Side Story (1961)|Robert Wise and Jerome Robbins|1961|2
The Day the Earth Stood Still (1951)|Robert Wise|1951|4
Singin' in the Rain|Gene Kelly and Stanley Donen|1952|2
Breakfast at Tiffany's|Blake Edwards|1961|2
The Pink Panther (1963)|Blake Edwards|1963|3
Ben-Hur (1959)|William Wyler|1959|2
Roman Holiday|William Wyler|1953|3
The Graduate|Mike Nichols|1967|2
Who's Afraid of Virginia Woolf?|Mike Nichols|1966|3
Working Girl|Mike Nichols|1988|3
Bonnie and Clyde|Arthur Penn|1967|3
Easy Rider|Dennis Hopper|1969|3
Butch Cassidy and the Sundance Kid|George Roy Hill|1969|2
The Sting|George Roy Hill|1973|2
One Flew Over the Cuckoo's Nest|Miloš Forman|1975|2
Amadeus|Miloš Forman|1984|2
The Deer Hunter|Michael Cimino|1978|3
Midnight Express|Alan Parker|1978|3
Bugsy Malone|Alan Parker|1976|2
Fame (1980)|Alan Parker|1980|3
The Commitments|Alan Parker|1991|3
Evita (1996)|Alan Parker|1996|3
Mississippi Burning|Alan Parker|1988|3
Jerry Maguire|Cameron Crowe|1996|2
Almost Famous|Cameron Crowe|2000|2
Field of Dreams|Phil Alden Robinson|1989|3
Big|Penny Marshall|1988|2
A League of Their Own|Penny Marshall|1992|3
Sleepless in Seattle|Nora Ephron|1993|2
You've Got Mail|Nora Ephron|1998|2
Julie & Julia|Nora Ephron|2009|3
Thelma & Louise (screenplay)|Callie Khouri|1991|4
The Sixth Sense (screenplay)|M. Night Shyamalan|1999|4
""", 4)
for title, director, yr, d in films:
    if "(screenplay)" in title or "Spanish title" in title:
        continue
    t = title
    if t.endswith(")") and "(" in t and any(c.isdigit() for c in t[t.rindex("("):]) or t.endswith(("film)", "stop-motion)")):
        t = t[:t.rindex("(")].strip()
    b.add("Directors", int(d), f"Who directed the {yr} film '{t}'?", director)
    if int(d) <= 2 and t == title:
        b.add("Release Years", min(4, int(d) + 1), f"In which year was the film '{t}' first released?" if t not in ("The Lion King", "Little Women", "Les Misérables", "Batman", "Scarface", "Superman", "Halloween", "Mad Max", "Star Wars", "Ghostbusters", "Dune", "Casino Royale", "A Star Is Born", "Joker", "Spider-Man", "The Avengers", "Wonder Woman", "Sherlock Holmes", "Aladdin", "The Thing", "Total Recall", "RoboCop", "Scream", "Mission: Impossible", "The Karate Kid", "King Kong", "True Grit", "War of the Worlds", "Pride & Prejudice", "Charlie and the Chocolate Factory", "Elvis", "Napoleon", "Nosferatu", "Superman") else f"In which year was the film '{title}' released?", yr if t not in () else yr)

roles = table("""
Jack Sparrow|Pirates of the Caribbean|Johnny Depp|1
Edward Scissorhands|Edward Scissorhands|Johnny Depp|1
Willy Wonka (2005)|Charlie and the Chocolate Factory|Johnny Depp|2
Forrest Gump|Forrest Gump|Tom Hanks|1
Woody (voice)|Toy Story|Tom Hanks|1
Captain John Miller|Saving Private Ryan|Tom Hanks|3
Chuck Noland|Cast Away|Tom Hanks|3
Robert Langdon|The Da Vinci Code|Tom Hanks|2
Josh Baskin|Big|Tom Hanks|3
Jack Dawson|Titanic|Leonardo DiCaprio|1
Rose DeWitt Bukater|Titanic|Kate Winslet|1
Dom Cobb|Inception|Leonardo DiCaprio|2
Jordan Belfort|The Wolf of Wall Street|Leonardo DiCaprio|2
Hugh Glass|The Revenant|Leonardo DiCaprio|2
Jay Gatsby (2013)|The Great Gatsby|Leonardo DiCaprio|2
Frank Abagnale Jr.|Catch Me If You Can|Leonardo DiCaprio|2
Calvin Candie|Django Unchained|Leonardo DiCaprio|3
Rick Dalton|Once Upon a Time in Hollywood|Leonardo DiCaprio|3
Vito Corleone|The Godfather|Marlon Brando|1
Michael Corleone|The Godfather|Al Pacino|1
Young Vito Corleone|The Godfather Part II|Robert De Niro|2
Tony Montana|Scarface|Al Pacino|1
Travis Bickle|Taxi Driver|Robert De Niro|2
Jake LaMotta|Raging Bull|Robert De Niro|2
Jimmy Conway|Goodfellas|Robert De Niro|3
Henry Hill|Goodfellas|Ray Liotta|2
Tommy DeVito|Goodfellas|Joe Pesci|3
Hannibal Lecter|The Silence of the Lambs|Anthony Hopkins|1
Clarice Starling|The Silence of the Lambs|Jodie Foster|2
Norman Bates|Psycho|Anthony Perkins|2
Marion Crane|Psycho|Janet Leigh|3
Holly Golightly|Breakfast at Tiffany's|Audrey Hepburn|1
Eliza Doolittle|My Fair Lady|Audrey Hepburn|2
Maria von Trapp|The Sound of Music|Julie Andrews|1
Mary Poppins (1964)|Mary Poppins|Julie Andrews|1
Mary Poppins (2018)|Mary Poppins Returns|Emily Blunt|2
Dorothy Gale|The Wizard of Oz|Judy Garland|1
Scarlett O'Hara|Gone with the Wind|Vivien Leigh|2
Rhett Butler|Gone with the Wind|Clark Gable|2
Rick Blaine|Casablanca|Humphrey Bogart|2
Ilsa Lund|Casablanca|Ingrid Bergman|2
Charles Foster Kane|Citizen Kane|Orson Welles|2
George Bailey|It's a Wonderful Life|James Stewart|2
Sugar Kane Kowalczyk|Some Like It Hot|Marilyn Monroe|2
T. E. Lawrence|Lawrence of Arabia|Peter O'Toole|2
Judah Ben-Hur|Ben-Hur|Charlton Heston|2
Benjamin Braddock|The Graduate|Dustin Hoffman|2
Mrs. Robinson|The Graduate|Anne Bancroft|3
Raymond Babbitt|Rain Man|Dustin Hoffman|2
Charlie Babbitt|Rain Man|Tom Cruise|3
Maverick|Top Gun|Tom Cruise|1
Ethan Hunt|Mission: Impossible|Tom Cruise|1
Jerry Maguire|Jerry Maguire|Tom Cruise|2
Lestat|Interview with the Vampire|Tom Cruise|3
Rocky Balboa|Rocky|Sylvester Stallone|1
John Rambo|First Blood|Sylvester Stallone|1
The Terminator|The Terminator|Arnold Schwarzenegger|1
John McClane|Die Hard|Bruce Willis|1
Hans Gruber|Die Hard|Alan Rickman|2
Severus Snape|Harry Potter|Alan Rickman|1
Harry Potter|Harry Potter|Daniel Radcliffe|1
Hermione Granger|Harry Potter|Emma Watson|1
Ron Weasley|Harry Potter|Rupert Grint|1
Albus Dumbledore (first two films)|Harry Potter|Richard Harris|2
Albus Dumbledore (from Prisoner of Azkaban)|Harry Potter|Michael Gambon|2
Lord Voldemort|Harry Potter|Ralph Fiennes|1
Rubeus Hagrid|Harry Potter|Robbie Coltrane|1
Minerva McGonagall|Harry Potter|Maggie Smith|1
Sirius Black|Harry Potter|Gary Oldman|2
Bellatrix Lestrange|Harry Potter|Helena Bonham Carter|2
Dolores Umbridge|Harry Potter|Imelda Staunton|2
Draco Malfoy|Harry Potter|Tom Felton|2
Luna Lovegood|Harry Potter|Evanna Lynch|3
Gilderoy Lockhart|Harry Potter|Kenneth Branagh|3
Remus Lupin|Harry Potter|David Thewlis|3
Frodo Baggins|The Lord of the Rings|Elijah Wood|1
Gandalf|The Lord of the Rings|Ian McKellen|1
Aragorn|The Lord of the Rings|Viggo Mortensen|2
Legolas|The Lord of the Rings|Orlando Bloom|1
Gollum|The Lord of the Rings|Andy Serkis|1
Samwise Gamgee|The Lord of the Rings|Sean Astin|2
Arwen|The Lord of the Rings|Liv Tyler|2
Galadriel|The Lord of the Rings|Cate Blanchett|2
Saruman|The Lord of the Rings|Christopher Lee|2
Boromir|The Lord of the Rings|Sean Bean|2
Bilbo Baggins|The Hobbit|Martin Freeman|2
Luke Skywalker|Star Wars|Mark Hamill|1
Han Solo|Star Wars|Harrison Ford|1
Princess Leia|Star Wars|Carrie Fisher|1
Obi-Wan Kenobi (original trilogy)|Star Wars|Alec Guinness|2
Obi-Wan Kenobi (prequel trilogy)|Star Wars|Ewan McGregor|2
Darth Vader (voice)|Star Wars|James Earl Jones|2
Anakin Skywalker (Episodes II and III)|Star Wars|Hayden Christensen|2
Padmé Amidala|Star Wars|Natalie Portman|2
Rey|Star Wars|Daisy Ridley|2
Kylo Ren|Star Wars|Adam Driver|2
Finn|Star Wars|John Boyega|2
Lando Calrissian (original trilogy)|Star Wars|Billy Dee Williams|3
Indiana Jones|Raiders of the Lost Ark|Harrison Ford|1
Rick Deckard|Blade Runner|Harrison Ford|2
Ellen Ripley|Alien|Sigourney Weaver|1
Sarah Connor|The Terminator|Linda Hamilton|2
Marty McFly|Back to the Future|Michael J. Fox|1
Doc Emmett Brown|Back to the Future|Christopher Lloyd|1
Neo|The Matrix|Keanu Reeves|1
Morpheus|The Matrix|Laurence Fishburne|2
Trinity|The Matrix|Carrie-Anne Moss|2
Agent Smith|The Matrix|Hugo Weaving|2
John Wick|John Wick|Keanu Reeves|1
Tyler Durden|Fight Club|Brad Pitt|1
Achilles|Troy|Brad Pitt|2
Benjamin Button|The Curious Case of Benjamin Button|Brad Pitt|2
Lt. Aldo Raine|Inglourious Basterds|Brad Pitt|3
Hans Landa|Inglourious Basterds|Christoph Waltz|2
Maximus|Gladiator|Russell Crowe|1
Commodus|Gladiator|Joaquin Phoenix|2
John Nash|A Beautiful Mind|Russell Crowe|2
Arthur Fleck|Joker|Joaquin Phoenix|1
The Joker (2008)|The Dark Knight|Heath Ledger|1
The Joker (1989)|Batman|Jack Nicholson|2
Bruce Wayne|The Dark Knight|Christian Bale|1
Bruce Wayne (2022)|The Batman|Robert Pattinson|2
Bruce Wayne (1989)|Batman|Michael Keaton|2
Catwoman (1992)|Batman Returns|Michelle Pfeiffer|2
Bane|The Dark Knight Rises|Tom Hardy|2
Jack Torrance|The Shining|Jack Nicholson|1
Randle McMurphy|One Flew Over the Cuckoo's Nest|Jack Nicholson|2
Nurse Ratched|One Flew Over the Cuckoo's Nest|Louise Fletcher|3
Alex DeLarge|A Clockwork Orange|Malcolm McDowell|2
Patrick Bateman|American Psycho|Christian Bale|2
Andy Dufresne|The Shawshank Redemption|Tim Robbins|2
Ellis "Red" Redding|The Shawshank Redemption|Morgan Freeman|2
Vincent Vega|Pulp Fiction|John Travolta|2
Jules Winnfield|Pulp Fiction|Samuel L. Jackson|1
Mia Wallace|Pulp Fiction|Uma Thurman|2
The Bride (Beatrix Kiddo)|Kill Bill|Uma Thurman|2
Danny Zuko|Grease|John Travolta|1
Sandy Olsson|Grease|Olivia Newton-John|1
Tony Manero|Saturday Night Fever|John Travolta|2
Johnny Castle|Dirty Dancing|Patrick Swayze|1
Frances "Baby" Houseman|Dirty Dancing|Jennifer Grey|2
Vivian Ward|Pretty Woman|Julia Roberts|1
Erin Brockovich|Erin Brockovich|Julia Roberts|2
Anna Scott|Notting Hill|Julia Roberts|2
William Thacker|Notting Hill|Hugh Grant|2
Bridget Jones|Bridget Jones's Diary|Renée Zellweger|1
Mark Darcy|Bridget Jones's Diary|Colin Firth|2
Daniel Cleaver|Bridget Jones's Diary|Hugh Grant|2
King George VI|The King's Speech|Colin Firth|2
Elle Woods|Legally Blonde|Reese Witherspoon|1
Miranda Priestly|The Devil Wears Prada|Meryl Streep|1
Margaret Thatcher|The Iron Lady|Meryl Streep|2
Donna Sheridan|Mamma Mia!|Meryl Streep|2
Sophie Sheridan|Mamma Mia!|Amanda Seyfried|2
Cady Heron|Mean Girls|Lindsay Lohan|2
Regina George|Mean Girls|Rachel McAdams|2
Cher Horowitz|Clueless|Alicia Silverstone|2
Katniss Everdeen|The Hunger Games|Jennifer Lawrence|1
Bella Swan|Twilight|Kristen Stewart|1
Edward Cullen|Twilight|Robert Pattinson|1
Tony Stark / Iron Man|Iron Man|Robert Downey Jr.|1
Steve Rogers / Captain America|Captain America: The First Avenger|Chris Evans|1
Thor|Thor|Chris Hemsworth|1
Loki|Thor|Tom Hiddleston|1
Natasha Romanoff / Black Widow|Iron Man 2|Scarlett Johansson|1
Bruce Banner / Hulk (2012)|The Avengers|Mark Ruffalo|2
Thanos|Avengers: Infinity War|Josh Brolin|2
T'Challa / Black Panther|Black Panther|Chadwick Boseman|1
Peter Parker / Spider-Man (2002)|Spider-Man|Tobey Maguire|2
Peter Parker / Spider-Man (2017)|Spider-Man: Homecoming|Tom Holland|1
Doctor Strange|Doctor Strange|Benedict Cumberbatch|1
Wolverine|X-Men|Hugh Jackman|1
Professor Charles Xavier (2000)|X-Men|Patrick Stewart|2
Magneto (2000)|X-Men|Ian McKellen|2
Deadpool|Deadpool|Ryan Reynolds|1
Wonder Woman|Wonder Woman|Gal Gadot|1
Superman (1978)|Superman|Christopher Reeve|1
Superman (2013)|Man of Steel|Henry Cavill|2
Harley Quinn|Suicide Squad|Margot Robbie|1
Barbie|Barbie|Margot Robbie|1
Ken|Barbie|Ryan Gosling|1
J. Robert Oppenheimer|Oppenheimer|Cillian Murphy|1
Lewis Strauss|Oppenheimer|Robert Downey Jr.|3
Sebastian Wilder|La La Land|Ryan Gosling|2
Mia Dolan|La La Land|Emma Stone|2
Bella Baxter|Poor Things|Emma Stone|2
Freddie Mercury|Bohemian Rhapsody|Rami Malek|1
Elton John|Rocketman|Taron Egerton|2
Elvis Presley|Elvis|Austin Butler|2
Paul Atreides|Dune|Timothée Chalamet|1
Willy Wonka (2023)|Wonka|Timothée Chalamet|2
Willy Wonka (1971)|Willy Wonka & the Chocolate Factory|Gene Wilder|2
Truman Burbank|The Truman Show|Jim Carrey|1
Ace Ventura|Ace Ventura: Pet Detective|Jim Carrey|1
The Grinch (2000)|How the Grinch Stole Christmas|Jim Carrey|2
Stanley Ipkiss|The Mask|Jim Carrey|2
Mrs. Doubtfire|Mrs. Doubtfire|Robin Williams|1
John Keating|Dead Poets Society|Robin Williams|2
Genie (voice, 1992)|Aladdin|Robin Williams|1
Sean Maguire|Good Will Hunting|Robin Williams|2
Will Hunting|Good Will Hunting|Matt Damon|2
Jason Bourne|The Bourne Identity|Matt Damon|1
Mark Watney|The Martian|Matt Damon|2
Buddy|Elf|Will Ferrell|1
Ron Burgundy|Anchorman|Will Ferrell|2
Shrek (voice)|Shrek|Mike Myers|1
Donkey (voice)|Shrek|Eddie Murphy|1
Austin Powers|Austin Powers|Mike Myers|1
Axel Foley|Beverly Hills Cop|Eddie Murphy|1
Buzz Lightyear (voice)|Toy Story|Tim Allen|1
Elsa (voice)|Frozen|Idina Menzel|1
Anna (voice)|Frozen|Kristen Bell|2
Olaf (voice)|Frozen|Josh Gad|2
adult Simba (voice, 1994)|The Lion King|Matthew Broderick|3
Mufasa (voice, 1994)|The Lion King|James Earl Jones|2
Scar (voice, 1994)|The Lion King|Jeremy Irons|2
Dory (voice)|Finding Nemo|Ellen DeGeneres|1
Marlin (voice)|Finding Nemo|Albert Brooks|3
Carl Fredricksen (voice)|Up|Ed Asner|3
Mr. Incredible (voice)|The Incredibles|Craig T. Nelson|3
Edna Mode (voice)|The Incredibles|Brad Bird|3
Remy (voice)|Ratatouille|Patton Oswalt|3
Gru (voice)|Despicable Me|Steve Carell|1
Po (voice)|Kung Fu Panda|Jack Black|1
Moana (voice)|Moana|Auliʻi Cravalho|2
Maui (voice)|Moana|Dwayne Johnson|1
Fiona (voice)|Shrek|Cameron Diaz|1
Puss in Boots (voice)|Shrek 2|Antonio Banderas|1
Wallace (voice)|Wallace & Gromit: A Grand Day Out|Peter Sallis|2
James Bond|Dr. No|Sean Connery|1
James Bond (2006)|Casino Royale|Daniel Craig|1
James Bond|GoldenEye|Pierce Brosnan|1
James Bond|Live and Let Die|Roger Moore|1
James Bond|The Living Daylights|Timothy Dalton|2
James Bond|On Her Majesty's Secret Service|George Lazenby|2
M|GoldenEye|Judi Dench|2
Q|Skyfall|Ben Whishaw|2
Eve Moneypenny|Skyfall|Naomie Harris|3
Auric Goldfinger|Goldfinger|Gert Fröbe|3
Raoul Silva|Skyfall|Javier Bardem|2
Anton Chigurh|No Country for Old Men|Javier Bardem|2
Le Chiffre|Casino Royale|Mads Mikkelsen|2
the henchman Jaws|The Spy Who Loved Me|Richard Kiel|3
Honey Ryder|Dr. No|Ursula Andress|2
The Dude|The Big Lebowski|Jeff Bridges|2
Marge Gunderson|Fargo|Frances McDormand|2
Mildred Hayes|Three Billboards Outside Ebbing, Missouri|Frances McDormand|2
Fern|Nomadland|Frances McDormand|3
Daniel Plainview|There Will Be Blood|Daniel Day-Lewis|2
Abraham Lincoln (2012)|Lincoln|Daniel Day-Lewis|2
Bill the Butcher|Gangs of New York|Daniel Day-Lewis|3
Christy Brown|My Left Foot|Daniel Day-Lewis|3
Hawkeye (1992)|The Last of the Mohicans|Daniel Day-Lewis|3
Oskar Schindler|Schindler's List|Liam Neeson|2
Amon Göth|Schindler's List|Ralph Fiennes|2
Bryan Mills|Taken|Liam Neeson|1
William Wallace|Braveheart|Mel Gibson|1
Martin Riggs|Lethal Weapon|Mel Gibson|2
Mad Max (1979)|Mad Max|Mel Gibson|2
Max Rockatansky (2015)|Mad Max: Fury Road|Tom Hardy|2
Imperator Furiosa (2015)|Mad Max: Fury Road|Charlize Theron|2
Aileen Wuornos|Monster|Charlize Theron|3
Lisbeth Salander (2011)|The Girl with the Dragon Tattoo|Rooney Mara|3
Amy Dunne|Gone Girl|Rosamund Pike|2
Nina Sayers|Black Swan|Natalie Portman|2
Mathilda|Léon: The Professional|Natalie Portman|2
Leeloo|The Fifth Element|Milla Jovovich|2
Korben Dallas|The Fifth Element|Bruce Willis|2
Malcolm Crowe|The Sixth Sense|Bruce Willis|2
Cole Sear|The Sixth Sense|Haley Joel Osment|2
Annie Wilkes|Misery|Kathy Bates|2
Molly Brown|Titanic|Kathy Bates|3
Sam Wheat|Ghost|Patrick Swayze|2
Molly Jensen|Ghost|Demi Moore|2
Oda Mae Brown|Ghost|Whoopi Goldberg|2
Deloris Van Cartier|Sister Act|Whoopi Goldberg|2
Rachel Marron|The Bodyguard|Whitney Houston|2
Frank Farmer|The Bodyguard|Kevin Costner|2
Lt. John Dunbar|Dances with Wolves|Kevin Costner|2
Robin Hood (1991)|Robin Hood: Prince of Thieves|Kevin Costner|2
Sheriff of Nottingham (1991)|Robin Hood: Prince of Thieves|Alan Rickman|2
Hans Solo-like smuggler Kenobi|Star Wars|-|0
Gordon Gekko|Wall Street|Michael Douglas|2
Catherine Tramell|Basic Instinct|Sharon Stone|2
Thelma Dickinson|Thelma & Louise|Geena Davis|2
Louise Sawyer|Thelma & Louise|Susan Sarandon|2
Harry Burns|When Harry Met Sally...|Billy Crystal|2
Sally Albright|When Harry Met Sally...|Meg Ryan|2
Kathleen Kelly|You've Got Mail|Meg Ryan|3
Phil Connors|Groundhog Day|Bill Murray|2
Peter Venkman|Ghostbusters|Bill Murray|2
Ferris Bueller|Ferris Bueller's Day Off|Matthew Broderick|2
Kevin McCallister|Home Alone|Macaulay Culkin|1
the burglar Harry|Home Alone|Joe Pesci|2
the burglar Marv|Home Alone|Daniel Stern|3
Elliott|E.T. the Extra-Terrestrial|Henry Thomas|3
Gertie|E.T. the Extra-Terrestrial|Drew Barrymore|2
Chief Martin Brody|Jaws|Roy Scheider|2
Quint|Jaws|Robert Shaw|3
Matt Hooper|Jaws|Richard Dreyfuss|3
Alan Grant|Jurassic Park|Sam Neill|2
Ian Malcolm|Jurassic Park|Jeff Goldblum|2
Ellie Sattler|Jurassic Park|Laura Dern|2
John Hammond|Jurassic Park|Richard Attenborough|2
Owen Grady|Jurassic World|Chris Pratt|2
Peter Quill / Star-Lord|Guardians of the Galaxy|Chris Pratt|1
Gamora|Guardians of the Galaxy|Zoe Saldaña|2
Neytiri|Avatar|Zoe Saldaña|2
Jake Sully|Avatar|Sam Worthington|2
Dominic Toretto|The Fast and the Furious|Vin Diesel|1
Brian O'Conner|The Fast and the Furious|Paul Walker|2
Groot (voice)|Guardians of the Galaxy|Vin Diesel|2
Jack Reacher|Jack Reacher|Tom Cruise|2
Lara Croft (2001)|Lara Croft: Tomb Raider|Angelina Jolie|1
Maleficent|Maleficent|Angelina Jolie|1
Mr. Smith|Mr. & Mrs. Smith (2005)|Brad Pitt|3
Danny Ocean|Ocean's Eleven (2001)|George Clooney|2
Rusty Ryan|Ocean's Eleven (2001)|Brad Pitt|3
Ulysses Everett McGill|O Brother, Where Art Thou?|George Clooney|3
Ryan Stone|Gravity|Sandra Bullock|2
Annie Porter|Speed|Sandra Bullock|2
Jack Traven|Speed|Keanu Reeves|2
Leigh Anne Tuohy|The Blind Side|Sandra Bullock|3
Juno MacGuff|Juno|Elliot Page|2
Mark Zuckerberg|The Social Network|Jesse Eisenberg|2
Lex Luthor (2016)|Batman v Superman: Dawn of Justice|Jesse Eisenberg|3
Andrew Neiman|Whiplash|Miles Teller|2
Terence Fletcher|Whiplash|J. K. Simmons|2
Jamal Malik|Slumdog Millionaire|Dev Patel|2
Mark Renton|Trainspotting|Ewan McGregor|1
Begbie|Trainspotting|Robert Carlyle|2
Sick Boy|Trainspotting|Jonny Lee Miller|3
Spud|Trainspotting|Ewen Bremner|3
Gaz|The Full Monty|Robert Carlyle|2
Billy Elliot|Billy Elliot|Jamie Bell|2
Paddington (voice)|Paddington|Ben Whishaw|2
Phoenix Buchanan|Paddington 2|Hugh Grant|2
Shaun|Shaun of the Dead|Simon Pegg|1
Nicholas Angel|Hot Fuzz|Simon Pegg|2
Ed|Shaun of the Dead|Nick Frost|2
Turkish|Snatch|Jason Statham|2
Mickey O'Neil|Snatch|Brad Pitt|2
Bricktop|Snatch|Alan Ford|3
Sherlock Holmes (2009)|Sherlock Holmes|Robert Downey Jr.|2
King Arthur|Monty Python and the Holy Grail|Graham Chapman|3
Brian Cohen|Life of Brian|Graham Chapman|3
Otto|A Fish Called Wanda|Kevin Kline|3
Charlie Croker (1969)|The Italian Job|Michael Caine|1
Jack Carter (1971)|Get Carter|Michael Caine|2
Alfie (1966)|Alfie|Michael Caine|2
Alfred Pennyworth|Batman Begins|Michael Caine|2
Lt. Gonville Bromhead|Zulu|Michael Caine|3
Ebenezer Scrooge|The Muppet Christmas Carol|Michael Caine|2
Virgil Hilts|The Great Escape|Steve McQueen|2
Frank Bullitt|Bullitt|Steve McQueen|2
Butch Cassidy|Butch Cassidy and the Sundance Kid|Paul Newman|2
The Sundance Kid|Butch Cassidy and the Sundance Kid|Robert Redford|2
Henry Gondorff|The Sting|Paul Newman|3
Johnny Hooker|The Sting|Robert Redford|3
"Fast Eddie" Felson|The Hustler|Paul Newman|3
Cool Hand Luke|Cool Hand Luke|Paul Newman|2
The Man with No Name|A Fistful of Dollars|Clint Eastwood|1
"Dirty" Harry Callahan|Dirty Harry|Clint Eastwood|1
Atticus Finch|To Kill a Mockingbird|Gregory Peck|2
Joe Bradley|Roman Holiday|Gregory Peck|3
Terry Malloy|On the Waterfront|Marlon Brando|2
Stanley Kowalski|A Streetcar Named Desire|Marlon Brando|2
Blanche DuBois (1951)|A Streetcar Named Desire|Vivien Leigh|3
Colonel Kurtz|Apocalypse Now|Marlon Brando|2
Captain Benjamin Willard|Apocalypse Now|Martin Sheen|3
Lt. Col. Kilgore|Apocalypse Now|Robert Duvall|3
Jim Stark|Rebel Without a Cause|James Dean|2
Margo Channing|All About Eve|Bette Davis|3
Norma Desmond|Sunset Boulevard|Gloria Swanson|3
Lisa Fremont|Rear Window|Grace Kelly|3
L. B. "Jeff" Jefferies|Rear Window|James Stewart|3
Roger Thornhill|North by Northwest|Cary Grant|3
Mrs. Danvers|Rebecca|Judith Anderson|4
Laurie Strode|Halloween|Jamie Lee Curtis|2
Evelyn Wang|Everything Everywhere All at Once|Michelle Yeoh|2
Ani|Anora|Mikey Madison|3
Lydia Tár|Tár|Cate Blanchett|3
Queen Elizabeth I (1998)|Elizabeth|Cate Blanchett|2
Queen Elizabeth II|The Queen|Helen Mirren|2
Queen Anne|The Favourite|Olivia Colman|2
Princess Diana|Spencer|Kristen Stewart|3
Winston Churchill|Darkest Hour|Gary Oldman|2
George Smiley (2011)|Tinker Tailor Soldier Spy|Gary Oldman|3
Commissioner Gordon|Batman Begins|Gary Oldman|2
Count Dracula (1992)|Bram Stoker's Dracula|Gary Oldman|2
Stephen Hawking|The Theory of Everything|Eddie Redmayne|2
Newt Scamander|Fantastic Beasts and Where to Find Them|Eddie Redmayne|2
Alan Turing|The Imitation Game|Benedict Cumberbatch|2
Arthur Shelby|Peaky Blinders|-|0
Solomon Northup|12 Years a Slave|Chiwetel Ejiofor|3
adult Chiron|Moonlight|Trevante Rhodes|4
Juan|Moonlight|Mahershala Ali|3
Don Shirley|Green Book|Mahershala Ali|3
Chris Washington|Get Out|Daniel Kaluuya|2
Kim Ki-taek|Parasite|Song Kang-ho|3
Long John Silver|Muppet Treasure Island|Tim Curry|3
Dr. Frank-N-Furter|The Rocky Horror Picture Show|Tim Curry|2
Pennywise (2017)|It|Bill Skarsgård|2
Carrie White (1976)|Carrie|Sissy Spacek|2
Regan MacNeil|The Exorcist|Linda Blair|2
Freddy Krueger|A Nightmare on Elm Street|Robert Englund|2
Ghostface's first victim Casey Becker|Scream|Drew Barrymore|2
Sidney Prescott|Scream|Neve Campbell|2
""", 4)
FRANCHISE = {"Harry Potter", "The Lord of the Rings", "Star Wars", "The Hobbit"}
for char, film, actor, d in roles:
    if actor == "-" or d == "0":
        continue
    c, note = char, ""
    if "(" in c:
        c, note = c[:c.index("(")].strip(), c[c.index("(") + 1:-1]
    voice = note.startswith("voice")
    if voice:
        note = note.split(", ")[1] if ", " in note else ""
    verb = "voiced" if voice else "played"
    if film in FRANCHISE:
        where = f"the {film} films" + (f" ({note})" if note else "")
    elif note[:4].isdigit():
        where = f"the {note} film '{film}'"
    elif note:
        where = f"'{film}' ({note})"
    else:
        where = f"'{film}'"
    b.add("Actors & Roles", int(d), f"Who {verb} {c} in {where}?", actor)

facts = table("""
Film Trivia|1|What is the name of the fictional African country in Black Panther?|Wakanda
Film Trivia|1|What is the name of the hobbit who carries the One Ring to Mordor?|Frodo Baggins
Film Trivia|1|What type of animal is Simba in The Lion King?|Lion
Film Trivia|1|In Finding Nemo, what type of fish is Nemo?|Clownfish
Film Trivia|1|In Toy Story, what is the name of the boy who owns Woody and Buzz?|Andy
Film Trivia|1|What is the name of the snowman in Frozen?|Olaf
Film Trivia|1|What colour is Shrek?|Green
Film Trivia|1|What is the name of the lion in The Chronicles of Narnia?|Aslan
Film Trivia|1|In which city is the film Ratatouille set?|Paris
Film Trivia|1|What is the name of the shark in Jaws, as nicknamed by the film crew?|Bruce
Film Trivia|2|What is the name of the school Harry Potter attends?|Hogwarts School of Witchcraft and Wizardry
Film Trivia|2|What is the name of the ship in Alien?|Nostromo
Film Trivia|2|What is the name of the computer in 2001: A Space Odyssey?|HAL 9000
Film Trivia|2|What is the name of the hotel in The Shining?|The Overlook Hotel
Film Trivia|2|What is the name of the island in Jurassic Park?|Isla Nublar
Film Trivia|2|What is the name of the town in Jaws?|Amity Island
Film Trivia|2|What is the name of the town in Back to the Future?|Hill Valley
Film Trivia|2|What speed must the DeLorean reach to travel through time in Back to the Future?|88 mph
Film Trivia|2|What powers the DeLorean's time circuits in Back to the Future, needing 1.21 gigawatts?|Flux capacitor
Film Trivia|2|What is the name of the town in It's a Wonderful Life?|Bedford Falls
Film Trivia|2|What is the name of Rick's bar in Casablanca?|Rick's Café Américain
Film Trivia|2|What was Charles Foster Kane's last word in Citizen Kane?|Rosebud
Film Trivia|2|What is the name of the fictional newspaper Clark Kent works for?|Daily Planet
Film Trivia|2|What is the name of Han Solo's ship in Star Wars?|Millennium Falcon
Film Trivia|2|What is the name of Luke Skywalker's home planet?|Tatooine
Film Trivia|2|What is the name of the Wookiee who is Han Solo's co-pilot?|Chewbacca
Film Trivia|2|Which planet is destroyed by the Death Star in A New Hope?|Alderaan
Film Trivia|2|On which ice planet does The Empire Strikes Back open?|Hoth
Film Trivia|2|What is the name of the small green Jedi Master who trains Luke on Dagobah?|Yoda
Film Trivia|2|What is the name of the forest moon where the Ewoks live?|Endor
Film Trivia|2|What is the name of the volcanic planet where Anakin and Obi-Wan duel in Revenge of the Sith?|Mustafar
Film Trivia|2|What is the name of Indiana Jones's father in The Last Crusade?|Henry Jones Sr.
Film Trivia|2|Which actor played Indiana Jones's father?|Sean Connery
Film Trivia|2|What is Indiana Jones afraid of?|Snakes
Film Trivia|2|In The Wizard of Oz, what colour are Dorothy's slippers?|Ruby red
Film Trivia|2|In The Wizard of Oz, what is the name of Dorothy's dog?|Toto
Film Trivia|2|What does the Tin Man want from the Wizard of Oz?|A heart
Film Trivia|2|What does the Scarecrow want from the Wizard of Oz?|A brain
Film Trivia|2|What does the Cowardly Lion want from the Wizard of Oz?|Courage
Film Trivia|2|In The Matrix, which colour pill does Neo take?|Red
Film Trivia|2|In which fictional district is The Hunger Games' Katniss from?|District 12
Film Trivia|2|What is the name of the fictional country ruled by Princess Mia's family in The Princess Diaries?|Genovia
Film Trivia|2|What is the name of the robot in WALL-E that WALL-E falls in love with?|EVE
Film Trivia|2|What is the name of the girl in Monsters, Inc.?|Boo
Film Trivia|2|What is the name of the cowgirl in Toy Story 2?|Jessie
Film Trivia|2|What is the name of the evil teddy bear in Toy Story 3?|Lotso
Film Trivia|2|What is the name of Elsa and Anna's kingdom in Frozen?|Arendelle
Film Trivia|2|What is the name of the warthog in The Lion King?|Pumbaa
Film Trivia|2|What is the name of the meerkat in The Lion King?|Timon
Film Trivia|2|What is the name of Ariel's crab friend in The Little Mermaid?|Sebastian
Film Trivia|2|What is the name of the sea witch in The Little Mermaid?|Ursula
Film Trivia|2|What is the name of Aladdin's monkey?|Abu
Film Trivia|2|What is the name of Jafar's parrot in Aladdin?|Iago
Film Trivia|2|What is the name of the villain in Beauty and the Beast?|Gaston
Film Trivia|2|What is the name of the candelabra in Beauty and the Beast?|Lumière
Film Trivia|2|What is the name of the teapot in Beauty and the Beast?|Mrs. Potts
Film Trivia|2|What is the name of the dragon in Mulan?|Mushu
Film Trivia|2|What is the name of the villain in 101 Dalmatians?|Cruella de Vil
Film Trivia|2|What is the name of the bear in The Jungle Book who sings "The Bare Necessities"?|Baloo
Film Trivia|2|What is the name of the panther in The Jungle Book?|Bagheera
Film Trivia|2|What is the name of the tiger in The Jungle Book?|Shere Khan
Film Trivia|2|What is the name of the deer in the 1942 Disney film about a young fawn?|Bambi
Film Trivia|2|What is the name of Pinocchio's conscience in the Disney film?|Jiminy Cricket
Film Trivia|2|Which Disney film features the song "Let It Go"?|Frozen
Film Trivia|2|Which Disney film features the song "Hakuna Matata"?|The Lion King
Film Trivia|2|Which Disney film features the song "Under the Sea"?|The Little Mermaid
Film Trivia|2|Which Disney film features the song "A Whole New World"?|Aladdin
Film Trivia|2|Which Disney film features the song "How Far I'll Go"?|Moana
Film Trivia|2|Which Disney film features the song "We Don't Talk About Bruno"?|Encanto
Film Trivia|2|Which Disney film features the song "Circle of Life"?|The Lion King
Film Trivia|2|Which Disney film features the song "Bibbidi-Bobbidi-Boo"?|Cinderella
Film Trivia|2|Which Disney film features the song "Supercalifragilisticexpialidocious"?|Mary Poppins
Film Trivia|2|Which Disney film features the song "Colors of the Wind"?|Pocahontas
Film Trivia|2|Which Disney film features the song "Reflection"?|Mulan
Film Trivia|2|Which Disney film features the song "Someday My Prince Will Come"?|Snow White and the Seven Dwarfs
Film Trivia|2|Which Pixar film features the song "Remember Me"?|Coco
Film Trivia|2|Which Pixar film features "You've Got a Friend in Me"?|Toy Story
Film Trivia|2|What was the first full-length cel-animated feature film released by Disney, in 1937?|Snow White and the Seven Dwarfs
Film Trivia|2|What was the first fully computer-animated feature film?|Toy Story
Film Trivia|2|What was the first feature-length "talkie" film, released in 1927?|The Jazz Singer
Film Trivia|2|Which studio's logo features a roaring lion?|Metro-Goldwyn-Mayer (MGM)
Film Trivia|2|Which film studio uses a desk lamp in its logo?|Pixar
Film Trivia|2|Which British studio made the Wallace & Gromit films?|Aardman Animations
Film Trivia|2|Which Japanese animation studio made Spirited Away?|Studio Ghibli
Film Trivia|2|What is the name of the golden statuette awarded at the Academy Awards?|Oscar
Film Trivia|2|What is the top prize at the Cannes Film Festival?|Palme d'Or
Film Trivia|2|What is the top prize at the Venice Film Festival?|Golden Lion
Film Trivia|2|What is the top prize at the Berlin International Film Festival?|Golden Bear
Film Trivia|2|What is the name of the British film awards ceremony?|BAFTAs
Film Trivia|2|What are the "Razzies"?|Awards for the worst films
Film Trivia|2|Which three films are tied for the most Oscars won, with 11 each?|Ben-Hur, Titanic and The Return of the King
Film Trivia|3|Which film was the first to win all "Big Five" Oscars?|It Happened One Night
Film Trivia|3|Which actor has won the most Oscars for Best Actor, with three?|Daniel Day-Lewis
Film Trivia|3|Which actress has won the most acting Oscars, with four?|Katharine Hepburn
Film Trivia|3|Who was the first Black actor to win the Oscar for Best Actor?|Sidney Poitier
Film Trivia|3|Who was the first Black woman to win the Oscar for Best Actress?|Halle Berry
Film Trivia|3|Who was the first woman to win the Oscar for Best Director?|Kathryn Bigelow
Film Trivia|3|Which was the first non-English-language film to win Best Picture?|Parasite
Film Trivia|3|Which silent film won the first Best Picture Oscar?|Wings
Film Trivia|3|Who hosted the Academy Awards a record 19 times?|Bob Hope
Film Trivia|3|Which film was mistakenly announced as Best Picture at the 2017 Oscars before Moonlight?|La La Land
Film Trivia|3|Who was the youngest person to win the Oscar for Best Director?|Damien Chazelle
Film Trivia|3|Which film's tagline is "In space no one can hear you scream"?|Alien
Film Trivia|3|Which film's tagline is "Just when you thought it was safe to go back in the water"?|Jaws 2
Film Trivia|3|Which film's tagline is "Be afraid. Be very afraid"?|The Fly (1986)
Film Trivia|3|Which film's tagline is "Who you gonna call?"|Ghostbusters
Film Trivia|3|In which film does the line "Here's looking at you, kid" appear?|Casablanca
Film Trivia|3|In which film does the line "I'll be back" appear?|The Terminator
Film Trivia|3|In which film does the line "May the Force be with you" first appear?|Star Wars (1977)
Film Trivia|3|In which film does the line "You're gonna need a bigger boat" appear?|Jaws
Film Trivia|3|In which film does the line "Houston, we have a problem" appear?|Apollo 13
Film Trivia|3|In which film does the line "Life is like a box of chocolates" appear?|Forrest Gump
Film Trivia|3|In which film does the line "Frankly, my dear, I don't give a damn" appear?|Gone with the Wind
Film Trivia|3|In which film does the line "There's no place like home" appear?|The Wizard of Oz
Film Trivia|3|In which film does the line "Show me the money!" appear?|Jerry Maguire
Film Trivia|3|In which film does the line "I see dead people" appear?|The Sixth Sense
Film Trivia|3|In which film does the line "You can't handle the truth!" appear?|A Few Good Men
Film Trivia|3|In which film does the line "Hasta la vista, baby" appear?|Terminator 2: Judgment Day
Film Trivia|3|In which film does the line "Why so serious?" appear?|The Dark Knight
Film Trivia|3|In which film does the line "I'm the king of the world!" appear?|Titanic
Film Trivia|3|In which film does the line "To infinity and beyond!" appear?|Toy Story
Film Trivia|3|In which film does the line "Just keep swimming" appear?|Finding Nemo
Film Trivia|3|In which film does the line "Nobody puts Baby in a corner" appear?|Dirty Dancing
Film Trivia|3|In which film does the line "Say hello to my little friend!" appear?|Scarface
Film Trivia|3|In which film does the line "I'm going to make him an offer he can't refuse" appear?|The Godfather
Film Trivia|3|In which film does the line "You talking to me?" appear?|Taxi Driver
Film Trivia|3|In which film does the line "Here's Johnny!" appear?|The Shining
Film Trivia|3|In which film does the line "I feel the need... the need for speed!" appear?|Top Gun
Film Trivia|3|In which film does the line "Roads? Where we're going, we don't need roads" appear?|Back to the Future
Film Trivia|3|In which film does the line "E.T. phone home" appear?|E.T. the Extra-Terrestrial
Film Trivia|3|In which film does the line "My precious" appear?|The Lord of the Rings
Film Trivia|3|In which film does the line "Are you not entertained?" appear?|Gladiator
Film Trivia|3|In which film does the line "Elementary, my dear Watson" never actually appear in Conan Doyle's books but is famous from films?|Sherlock Holmes films
Film Trivia|3|In which film does the line "Mrs. Robinson, you're trying to seduce me" appear?|The Graduate
Film Trivia|3|In which film does the line "Hello. My name is Inigo Montoya" appear?|The Princess Bride
Film Trivia|3|In which film does the line "Wax on, wax off" appear?|The Karate Kid
Film Trivia|3|In which film does the line "Yippee-ki-yay" appear?|Die Hard
Film Trivia|3|In which film does the line "They may take our lives, but they'll never take our freedom!" appear?|Braveheart
Film Trivia|3|In which film does the line "This is Sparta!" appear?|300
Film Trivia|3|In which film does the line "I am serious... and don't call me Shirley" appear?|Airplane!
Film Trivia|3|In which film does the line "You were only supposed to blow the bloody doors off!" appear?|The Italian Job
Film Trivia|3|In which film does the line "He's not the Messiah, he's a very naughty boy!" appear?|Life of Brian
Film Trivia|3|In which film does the line "Tis but a scratch" appear?|Monty Python and the Holy Grail
Film Trivia|3|In which film does the line "I'll have what she's having" appear?|When Harry Met Sally...
Film Trivia|3|In which film does the line "Carpe diem. Seize the day, boys" appear?|Dead Poets Society
Film Trivia|3|In which film does the line "Keep your friends close, but your enemies closer" appear?|The Godfather Part II
Film Trivia|3|In which film does the line "Bond. James Bond." first appear?|Dr. No
Film Trivia|3|In which film does Bond say "No, Mr. Bond, I expect you to die!" — no, which villain says it?|Auric Goldfinger
Film Trivia|3|In which film does the line "Rosebud" famously appear?|Citizen Kane
Film Trivia|3|In which film does the line "Snap out of it!" appear, said by Cher?|Moonstruck
Film Trivia|3|In which film does the line "Inconceivable!" appear?|The Princess Bride
Film Trivia|3|In which film does the line "Go ahead, make my day" appear?|Sudden Impact
Film Trivia|3|In which film does the line "Fasten your seatbelts. It's going to be a bumpy night" appear?|All About Eve
Film Trivia|3|In which film does the line "Mama always said life was like a box of chocolates" appear?|Forrest Gump
Film Trivia|3|In which film does the line "I am Groot" appear?|Guardians of the Galaxy
Film Trivia|3|In which film does the line "Wakanda forever!" appear?|Black Panther
Film Trivia|3|In which film does the line "I am inevitable" appear?|Avengers: Endgame
Film Trivia|3|Which actor played James Bond in seven official Eon films, more than any other?|Roger Moore
Film Trivia|3|Which Bond film was the first to star Daniel Craig?|Casino Royale (2006)
Film Trivia|3|Which Bond film features the villain Blofeld's volcano lair and was set in Japan?|You Only Live Twice
Film Trivia|3|Which Bond film features the villain with a golden gun?|The Man with the Golden Gun
Film Trivia|3|Who played the villain Scaramanga in The Man with the Golden Gun?|Christopher Lee
Film Trivia|3|Which Bond film features Oddjob and his deadly bowler hat?|Goldfinger
Film Trivia|3|Which Bond film was the first to star Pierce Brosnan?|GoldenEye
Film Trivia|3|Which Bond film was Sean Connery's unofficial 1983 return?|Never Say Never Again
Film Trivia|3|Who sang the theme song for Skyfall?|Adele
Film Trivia|3|Who sang the theme song for No Time to Die?|Billie Eilish
Film Trivia|3|Who sang the theme song for Goldfinger?|Shirley Bassey
Film Trivia|3|Who sang the theme song for Live and Let Die?|Paul McCartney and Wings
Film Trivia|3|Who sang the theme song for A View to a Kill?|Duran Duran
Film Trivia|3|Who sang the theme song for GoldenEye?|Tina Turner
Film Trivia|3|Who sang the theme song for Spectre, "Writing's on the Wall"?|Sam Smith
Film Trivia|3|Who sang the theme song for Casino Royale, "You Know My Name"?|Chris Cornell
Film Trivia|3|Who sang the theme song for The Living Daylights?|a-ha
Film Trivia|3|Who sang the theme song for The World Is Not Enough?|Garbage
Film Trivia|3|Who sang the theme song for Die Another Day?|Madonna
Film Trivia|3|Who sang the theme song for Licence to Kill?|Gladys Knight
Film Trivia|3|Who sang the theme song for The Spy Who Loved Me, "Nobody Does It Better"?|Carly Simon
Film Trivia|3|Who sang the theme song for For Your Eyes Only?|Sheena Easton
Film Trivia|3|Who sang the theme song for Quantum of Solace, "Another Way to Die"?|Jack White and Alicia Keys
Film Trivia|3|Who sang the theme song for Moonraker and Diamonds Are Forever?|Shirley Bassey
Film Trivia|3|Who sang the theme song for You Only Live Twice?|Nancy Sinatra
Film Trivia|3|Who sang the theme song for Tomorrow Never Dies?|Sheryl Crow
Film Trivia|3|Who sang "My Heart Will Go On" for Titanic?|Celine Dion
Film Trivia|3|Which film features the song "Don't You (Forget About Me)" by Simple Minds?|The Breakfast Club
Film Trivia|3|Which film features the song "(I've Had) The Time of My Life"?|Dirty Dancing
Film Trivia|3|Which film features the song "Take My Breath Away"?|Top Gun
Film Trivia|3|Which film features the song "Eye of the Tiger"?|Rocky III
Film Trivia|3|Which film features the song "Unchained Melody" during a pottery scene?|Ghost
Film Trivia|3|Which film features the song "Stayin' Alive" in its opening scene?|Saturday Night Fever
Film Trivia|3|Which film features the song "Footloose" by Kenny Loggins?|Footloose
Film Trivia|3|Which film features the song "Flashdance... What a Feeling"?|Flashdance
Film Trivia|3|Which film features the song "Ghostbusters" by Ray Parker Jr.?|Ghostbusters
Film Trivia|3|Which film features the song "Everything Is Awesome"?|The Lego Movie
Film Trivia|3|Which film features the song "Shallow"?|A Star Is Born (2018)
Film Trivia|3|Which film features the song "City of Stars"?|La La Land
Film Trivia|3|Which film features the song "This Is Me"?|The Greatest Showman
Film Trivia|3|Which film features the song "I'm Just Ken"?|Barbie
Film Trivia|3|Which film features the song "Mrs. Robinson" by Simon & Garfunkel?|The Graduate
Film Trivia|3|Which film features the song "Raindrops Keep Fallin' on My Head"?|Butch Cassidy and the Sundance Kid
Film Trivia|3|Which film features the song "Over the Rainbow"?|The Wizard of Oz
Film Trivia|3|Which film features the song "Moon River"?|Breakfast at Tiffany's
Film Trivia|3|Which film features the song "Somewhere Only We Know" in its trailers? — skip|-
Film Trivia|3|How many films are in the main Harry Potter series?|Eight
Film Trivia|3|How many Infinity Stones are there in the Marvel Cinematic Universe?|Six
Film Trivia|3|What is the first film of the Marvel Cinematic Universe?|Iron Man (2008)
Film Trivia|3|Which Marvel film ends with Thanos snapping his fingers?|Avengers: Infinity War
Film Trivia|3|What is the name of Thor's hammer?|Mjölnir
Film Trivia|3|What metal is Captain America's shield made of?|Vibranium
Film Trivia|3|What is the name of Tony Stark's AI assistant?|J.A.R.V.I.S.
Film Trivia|3|What is the name of the Hogwarts house that Harry Potter is sorted into?|Gryffindor
Film Trivia|3|What is the name of the street where the Dursleys live?|Privet Drive
Film Trivia|3|What is the name of the wizarding bank in Harry Potter?|Gringotts
Film Trivia|3|What is the name of the wizard prison in Harry Potter?|Azkaban
Film Trivia|3|What is the name of the fictional land in the Narnia films?|Narnia
Film Trivia|3|What is the name of the fictional kingdom in Shrek?|Far Far Away
Film Trivia|3|What is the name of the volcano where the One Ring was forged?|Mount Doom
Film Trivia|3|What is the name of the dragon in The Hobbit?|Smaug
Film Trivia|3|What is the name of Sauron's tower?|Barad-dûr
Film Trivia|3|What is Gollum's original name?|Sméagol
Film Trivia|3|Which boxer does Rocky fight for the title in the first Rocky film?|Apollo Creed
Film Trivia|3|What is the name of the Russian boxer in Rocky IV?|Ivan Drago
Film Trivia|3|What is the first rule of Fight Club?|You do not talk about Fight Club
Film Trivia|3|What is the name of the Na'vi's moon in Avatar?|Pandora
Film Trivia|3|What is the name of the desert planet in Dune?|Arrakis
Film Trivia|3|What precious substance is mined on Arrakis in Dune?|Spice (melange)
Film Trivia|3|What is the name of the AI that controls the machines in the Terminator films?|Skynet
Film Trivia|3|What type of car is the time machine in Back to the Future?|DeLorean DMC-12
Film Trivia|3|What type of car is Herbie in the Disney films?|Volkswagen Beetle
Film Trivia|3|What type of car is "Eleanor" in Gone in 60 Seconds (2000)?|Ford Mustang Shelby GT500
Film Trivia|3|What make of car does James Bond famously drive in Goldfinger?|Aston Martin DB5
Film Trivia|3|What make of cars are used in the 1969 film The Italian Job's chase?|Mini Cooper
Film Trivia|3|What is the name of the car in Chitty Chitty Bang Bang?|Chitty Chitty Bang Bang
Film Trivia|3|Who wrote the novel on which Chitty Chitty Bang Bang is based?|Ian Fleming
Film Trivia|3|Which actress starred in both Mary Poppins and The Sound of Music?|Julie Andrews
Film Trivia|3|Which actor starred in Mary Poppins as the chimney sweep Bert?|Dick Van Dyke
Film Trivia|3|In which city is the film Notting Hill set?|London
Film Trivia|3|In which city is the film Trainspotting set?|Edinburgh
Film Trivia|3|In which city is the film The Full Monty set?|Sheffield
Film Trivia|3|In which city is the film In Bruges set?|Bruges
Film Trivia|3|In which city is the film Lost in Translation set?|Tokyo
Film Trivia|3|In which city is the film Slumdog Millionaire set?|Mumbai
Film Trivia|3|In which city is the film Roman Holiday set?|Rome
Film Trivia|3|In which US city is the film Rocky set?|Philadelphia
Film Trivia|3|In which US city is the film Sleepless in Seattle mostly set, besides Seattle?|Baltimore
Film Trivia|3|In which city is the film The Third Man set?|Vienna
Film Trivia|3|In which city is the film Casablanca set?|Casablanca
Film Trivia|3|In which country were the Lord of the Rings films shot?|New Zealand
Film Trivia|3|Which Northern Irish castle-strewn country features heavily as a filming location for Game of Thrones? — skip|-
Film Trivia|4|What was the first James Bond film?|Dr. No
Film Trivia|4|What was the first colour film to win Best Picture?|Gone with the Wind
Film Trivia|4|What was the highest-grossing film of all time before Avatar, released in 1997?|Titanic
Film Trivia|4|Which film was the first to gross over $1 billion worldwide at the box office in its original release?|Titanic
Film Trivia|4|Which film franchise features the character Ethan Hunt?|Mission: Impossible
Film Trivia|4|Which film franchise features the character Dominic Toretto?|The Fast and the Furious
Film Trivia|4|Which film franchise features the character John Kramer, also known as Jigsaw?|Saw
Film Trivia|4|Which film franchise features the character Michael Myers?|Halloween
Film Trivia|4|Which film franchise features the character Jason Voorhees?|Friday the 13th
Film Trivia|4|Which film franchise features the character Freddy Krueger?|A Nightmare on Elm Street
Film Trivia|4|Which film franchise features the character Chucky?|Child's Play
Film Trivia|4|Which film franchise features the character Ghostface?|Scream
Film Trivia|4|Who directed the 1993 film Jurassic Park and the 1975 film Jaws?|Steven Spielberg
Film Trivia|4|Who was the composer of the score for Jaws?|John Williams
Film Trivia|4|What was the name of the production company founded by Steven Spielberg, Jeffrey Katzenberg and David Geffen?|DreamWorks
Film Trivia|4|Which British director made a cameo appearance in most of his own films?|Alfred Hitchcock
Film Trivia|4|What is the name of the fictional company in Alien?|Weyland-Yutani
Film Trivia|4|What is the name of the corporation that makes replicants in Blade Runner?|Tyrell Corporation
Film Trivia|4|What is the name of the fictional corporation in RoboCop?|Omni Consumer Products (OCP)
Film Trivia|4|What is the name of the computer in WarGames?|WOPR (Joshua)
Film Trivia|4|What is the name of the ship in Pirates of the Caribbean captained by Jack Sparrow?|Black Pearl
Film Trivia|4|What is the name of Davy Jones's ship in Pirates of the Caribbean?|Flying Dutchman
Film Trivia|4|What is the name of the fictional town in Gremlins?|Kingston Falls
Film Trivia|4|What are the three rules for looking after a Mogwai in Gremlins?|No bright light, no water, no feeding after midnight
Film Trivia|4|What is the name of the Mogwai in Gremlins?|Gizmo
Film Trivia|4|What is the name of the girl in Labyrinth (1986)?|Sarah
Film Trivia|4|Which musician played Jareth the Goblin King in Labyrinth?|David Bowie
Film Trivia|4|What is the name of the boy in The NeverEnding Story who reads the book?|Bastian
Film Trivia|4|What is the name of the luck dragon in The NeverEnding Story?|Falkor
Film Trivia|4|What is the name of the robot in Short Circuit?|Johnny 5
Film Trivia|4|What is the name of the boy who befriends the Iron Giant?|Hogarth Hughes
""", 4)
for sub, d, q, a in facts:
    if a == "-" or "skip" in q or "— no," in q or "never actually appear" in q:
        continue
    b.add(sub, int(d), q, a)

b.write()
