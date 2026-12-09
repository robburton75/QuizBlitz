"""Gap-fill: UK domestic sport and golf's Open, year by year."""
from qlib import Bank

b = Bank("sport_gaps_uk_domestic.csv", "Sport")

def parse(text):
    out = []
    for line in text.strip().splitlines():
        y, w = line.split("|")
        out.append((int(y), w))
    return out

def yearly(sub, rows, q, diff_fn):
    for y, w in rows:
        b.add(sub, diff_fn(y), q.format(y=y, prev=y - 1), w)

fa = parse("""1946|Derby County
1947|Charlton Athletic
1948|Manchester United
1949|Wolverhampton Wanderers
1950|Arsenal
1951|Newcastle United
1952|Newcastle United
1953|Blackpool
1954|West Bromwich Albion
1955|Newcastle United
1956|Manchester City
1957|Aston Villa
1958|Bolton Wanderers
1959|Nottingham Forest
1960|Wolverhampton Wanderers
1961|Tottenham Hotspur
1962|Tottenham Hotspur
1963|Manchester United
1964|West Ham United
1965|Liverpool
1966|Everton
1967|Tottenham Hotspur
1968|West Bromwich Albion
1969|Manchester City
1970|Chelsea
1971|Arsenal
1972|Leeds United
1973|Sunderland
1974|Liverpool
1975|West Ham United
1976|Southampton
1977|Manchester United
1978|Ipswich Town
1979|Arsenal
1980|West Ham United
1981|Tottenham Hotspur
1982|Tottenham Hotspur
1983|Manchester United
1984|Everton
1985|Manchester United
1986|Liverpool
1987|Coventry City
1988|Wimbledon
1989|Liverpool
1990|Manchester United
1991|Tottenham Hotspur
1992|Liverpool
1993|Arsenal
1994|Manchester United
1995|Everton
1996|Manchester United
1997|Chelsea
1998|Arsenal
1999|Manchester United
2000|Chelsea
2001|Liverpool
2002|Arsenal
2003|Arsenal
2004|Manchester United
2005|Arsenal
2006|Liverpool
2007|Chelsea
2008|Portsmouth
2009|Chelsea
2010|Chelsea
2011|Manchester City
2012|Chelsea
2013|Wigan Athletic
2014|Arsenal
2015|Arsenal
2016|Manchester United
2017|Arsenal
2018|Chelsea
2019|Manchester City
2020|Arsenal
2021|Leicester City
2022|Liverpool
2023|Manchester City
2024|Manchester United
2025|Crystal Palace""")
yearly("FA Cup", fa, "Which club won the FA Cup final in {y}?", lambda y: 2 if y >= 1990 else (3 if y >= 1965 else 4))

league = parse("""1947|Liverpool
1948|Arsenal
1949|Portsmouth
1950|Portsmouth
1951|Tottenham Hotspur
1952|Manchester United
1953|Arsenal
1954|Wolverhampton Wanderers
1955|Chelsea
1956|Manchester United
1957|Manchester United
1958|Wolverhampton Wanderers
1959|Wolverhampton Wanderers
1960|Burnley
1961|Tottenham Hotspur
1962|Ipswich Town
1963|Everton
1964|Liverpool
1965|Manchester United
1966|Liverpool
1967|Manchester United
1968|Manchester City
1969|Leeds United
1970|Everton
1971|Arsenal
1972|Derby County
1973|Liverpool
1974|Leeds United
1975|Derby County
1976|Liverpool
1977|Liverpool
1978|Nottingham Forest
1979|Liverpool
1980|Liverpool
1981|Aston Villa
1982|Liverpool
1983|Liverpool
1984|Liverpool
1985|Everton
1986|Liverpool
1987|Everton
1988|Liverpool
1989|Arsenal
1990|Liverpool
1991|Arsenal
1992|Leeds United
1993|Manchester United
1994|Manchester United
1995|Blackburn Rovers
1996|Manchester United
1997|Manchester United
1998|Arsenal
1999|Manchester United
2000|Manchester United
2001|Manchester United
2002|Arsenal
2003|Manchester United
2004|Arsenal
2005|Chelsea
2006|Chelsea
2007|Manchester United
2008|Manchester United
2009|Manchester United
2010|Chelsea
2011|Manchester United
2012|Manchester City
2013|Manchester United
2014|Manchester City
2015|Chelsea
2016|Leicester City
2017|Chelsea
2018|Manchester City
2019|Manchester City
2020|Liverpool
2021|Manchester City
2022|Manchester City
2023|Manchester City
2024|Manchester City
2025|Liverpool""")
for y, w in league:
    comp = "Premier League" if y >= 1993 else "First Division"
    b.add("English League Champions", 2 if y >= 1993 else (3 if y >= 1970 else 4),
          f"Which club won the English {comp} title in the {y - 1}–{str(y)[2:]} season?", w)

lc = parse("""2010|Manchester United
2011|Birmingham City
2012|Liverpool
2013|Swansea City
2014|Manchester City
2015|Chelsea
2016|Manchester City
2017|Manchester United
2018|Manchester City
2019|Manchester City
2020|Manchester City
2021|Manchester City
2022|Liverpool
2023|Manchester United
2024|Liverpool
2025|Newcastle United""")
yearly("League Cup", lc, "Which club won the English League Cup final in {y}?", lambda y: 3)

gn = parse("""1967|Foinavon
1973|Red Rum
1974|Red Rum
1975|L'Escargot
1976|Rag Trade
1977|Red Rum
1978|Lucius
1979|Rubstic
1980|Ben Nevis
1981|Aldaniti
1982|Grittar
1983|Corbiere
1984|Hallo Dandy
1985|Last Suspect
1986|West Tip
1987|Maori Venture
1988|Rhyme 'n' Reason
1989|Little Polveir
1990|Mr Frisk
1991|Seagram
1992|Party Politics
1994|Miinnehoma
1995|Royal Athlete
1996|Rough Quest
1997|Lord Gyllene
1998|Earth Summit
1999|Bobbyjo
2000|Papillon
2001|Red Marauder
2002|Bindaree
2003|Monty's Pass
2004|Amberleigh House
2005|Hedgehunter
2006|Numbersixvalverde
2007|Silver Birch
2008|Comply or Die
2009|Mon Mome
2010|Don't Push It
2011|Ballabriggs
2012|Neptune Collonges
2013|Auroras Encore
2014|Pineau de Re
2015|Many Clouds
2016|Rule The World
2017|One For Arthur
2018|Tiger Roll
2019|Tiger Roll
2021|Minella Times
2022|Noble Yeats
2023|Corach Rambler
2024|I Am Maximus
2025|Nick Rockett""")
yearly("Horse Racing", gn, "Which horse won the Grand National in {y}?", lambda y: 2 if y in (1973, 1974, 1977, 1981, 2018, 2019) else 3)

derby = parse("""1970|Nijinsky
1971|Mill Reef
1981|Shergar
2000|Sinndar
2001|Galileo
2002|High Chaparral
2003|Kris Kin
2004|North Light
2005|Motivator
2006|Sir Percy
2007|Authorized
2008|New Approach
2009|Sea the Stars
2010|Workforce
2011|Pour Moi
2012|Camelot
2013|Ruler of the World
2014|Australia
2015|Golden Horn
2016|Harzand
2017|Wings of Eagles
2018|Masar
2019|Anthony Van Dyck
2020|Serpentine
2021|Adayar
2022|Desert Crown
2023|Auguste Rodin
2024|City of Troy
2025|Lambourn""")
yearly("Horse Racing", derby, "Which horse won the Epsom Derby in {y}?", lambda y: 3)

six = parse("""2000|England
2001|England
2002|France
2003|England
2004|France
2005|Wales
2006|France
2007|France
2008|Wales
2009|Ireland
2010|France
2011|England
2012|Wales
2013|Wales
2014|Ireland
2015|Ireland
2016|England
2017|England
2018|Ireland
2019|Wales
2020|England
2021|Wales
2022|France
2023|Ireland
2024|Ireland
2025|France""")
yearly("Rugby", six, "Which country won the men's Six Nations Championship in {y}?", lambda y: 2 if y >= 2015 else 3)

snooker = parse("""1977|John Spencer
1978|Ray Reardon
1979|Terry Griffiths
1980|Cliff Thorburn
1981|Steve Davis
1982|Alex Higgins
1983|Steve Davis
1984|Steve Davis
1985|Dennis Taylor
1986|Joe Johnson
1987|Steve Davis
1988|Steve Davis
1989|Steve Davis
1990|Stephen Hendry
1991|John Parrott
1992|Stephen Hendry
1993|Stephen Hendry
1994|Stephen Hendry
1995|Stephen Hendry
1996|Stephen Hendry
1997|Ken Doherty
1998|John Higgins
1999|Stephen Hendry
2000|Mark Williams
2001|Ronnie O'Sullivan
2002|Peter Ebdon
2003|Mark Williams
2004|Ronnie O'Sullivan
2005|Shaun Murphy
2006|Graeme Dott
2007|John Higgins
2008|Ronnie O'Sullivan
2009|John Higgins
2010|Neil Robertson
2011|John Higgins
2012|Ronnie O'Sullivan
2013|Ronnie O'Sullivan
2014|Mark Selby
2015|Stuart Bingham
2016|Mark Selby
2017|Mark Selby
2018|Mark Williams
2019|Judd Trump
2020|Ronnie O'Sullivan
2021|Mark Selby
2022|Ronnie O'Sullivan
2023|Luca Brecel
2024|Kyren Wilson
2025|Zhao Xintong""")
yearly("Snooker", snooker, "Who won the World Snooker Championship at the Crucible in {y}?", lambda y: 2 if y >= 2010 else 3)

darts = parse("""1994|Dennis Priestley
1995|Phil Taylor
1996|Phil Taylor
1997|Phil Taylor
1998|Phil Taylor
1999|Phil Taylor
2000|Phil Taylor
2001|Phil Taylor
2002|Phil Taylor
2003|John Part
2004|Phil Taylor
2005|Phil Taylor
2006|Phil Taylor
2007|Raymond van Barneveld
2008|John Part
2009|Phil Taylor
2010|Phil Taylor
2011|Adrian Lewis
2012|Adrian Lewis
2013|Phil Taylor
2014|Michael van Gerwen
2015|Gary Anderson
2016|Gary Anderson
2017|Michael van Gerwen
2018|Rob Cross
2019|Michael van Gerwen
2020|Peter Wright
2021|Gerwyn Price
2022|Peter Wright
2023|Michael Smith
2024|Luke Humphries
2025|Luke Littler""")
yearly("Darts", darts, "Who won the PDC World Darts Championship final played in {y}?", lambda y: 2 if y >= 2014 else 3)

spoty = parse("""1980|Robin Cousins
1981|Ian Botham
1982|Daley Thompson
1983|Steve Cram
1984|Jayne Torvill and Christopher Dean
1985|Barry McGuigan
1986|Nigel Mansell
1987|Fatima Whitbread
1988|Steve Davis
1989|Nick Faldo
1990|Paul Gascoigne
1991|Liz McColgan
1992|Nigel Mansell
1993|Linford Christie
1994|Damon Hill
1995|Jonathan Edwards
1996|Damon Hill
1997|Greg Rusedski
1998|Michael Owen
1999|Lennox Lewis
2000|Steve Redgrave
2001|David Beckham
2002|Paula Radcliffe
2003|Jonny Wilkinson
2004|Kelly Holmes
2005|Andrew Flintoff
2006|Zara Phillips
2007|Joe Calzaghe
2008|Chris Hoy
2009|Ryan Giggs
2010|Tony McCoy
2011|Mark Cavendish
2012|Bradley Wiggins
2013|Andy Murray
2014|Lewis Hamilton
2015|Andy Murray
2016|Andy Murray
2017|Mo Farah
2018|Geraint Thomas
2019|Ben Stokes
2020|Lewis Hamilton
2021|Emma Raducanu
2022|Beth Mead
2023|Mary Earps
2024|Keely Hodgkinson""")
yearly("Sports Personality", spoty, "Who won BBC Sports Personality of the Year in {y}?", lambda y: 2 if y >= 2000 else 3)

county = parse("""2008|Durham
2009|Durham
2010|Nottinghamshire
2011|Lancashire
2012|Warwickshire
2013|Durham
2014|Yorkshire
2015|Yorkshire
2016|Middlesex
2017|Essex
2018|Surrey
2019|Essex
2021|Warwickshire
2022|Surrey
2023|Surrey
2024|Surrey""")
yearly("Cricket", county, "Which county won cricket's County Championship in {y}?", lambda y: 3)

openg = parse("""1990|Nick Faldo
1991|Ian Baker-Finch
1992|Nick Faldo
1993|Greg Norman
1994|Nick Price
1995|John Daly
1996|Tom Lehman
1997|Justin Leonard
1998|Mark O'Meara
1999|Paul Lawrie
2000|Tiger Woods
2001|David Duval
2002|Ernie Els
2003|Ben Curtis
2004|Todd Hamilton
2005|Tiger Woods
2006|Tiger Woods
2007|Pádraig Harrington
2008|Pádraig Harrington
2009|Stewart Cink
2010|Louis Oosthuizen
2011|Darren Clarke
2012|Ernie Els
2013|Phil Mickelson
2014|Rory McIlroy
2015|Zach Johnson
2016|Henrik Stenson
2017|Jordan Spieth
2018|Francesco Molinari
2019|Shane Lowry
2021|Collin Morikawa
2022|Cameron Smith
2023|Brian Harman
2024|Xander Schauffele
2025|Scottie Scheffler""")
yearly("Golf", openg, "Who won golf's Open Championship in {y}?", lambda y: 2 if y >= 2010 else 3)

facts = [
    ("Horse Racing", 2, "Which horse won the Grand National three times in the 1970s?", "Red Rum"),
    ("Horse Racing", 2, "In which year was the Grand National declared void after a false start?", "1993"),
    ("Horse Racing", 2, "At which racecourse is the Grand National run?", "Aintree"),
    ("Horse Racing", 2, "Which jockey rode Aldaniti to victory in the 1981 Grand National after recovering from cancer?", "Bob Champion"),
    ("Horse Racing", 2, "Who became the first woman to ride the winner of the Grand National, in 2021?", "Rachael Blackmore"),
    ("Horse Racing", 2, "Which horse, winner of the 1981 Derby, was kidnapped in 1983?", "Shergar"),
    ("Horse Racing", 2, "Which jockey won the Derby a record nine times?", "Lester Piggott"),
    ("Horse Racing", 2, "Which jockey finally won the Derby on his 21st attempt, in 2007?", "Frankie Dettori"),
    ("Horse Racing", 2, "On which racecourse is the Cheltenham Gold Cup run?", "Cheltenham"),
    ("Horse Racing", 2, "Which five races make up the English Classics?", "2,000 Guineas, 1,000 Guineas, the Oaks, the Derby and the St Leger"),
    ("Horse Racing", 2, "Which English Classic is the oldest, first run in 1776?", "St Leger"),
    ("Horse Racing", 2, "At which racecourse is the St Leger run?", "Doncaster"),
    ("Horse Racing", 2, "At which racecourse is the 2,000 Guineas run?", "Newmarket"),
    ("Rowing", 2, "Between which two universities is the Boat Race contested?", "Oxford and Cambridge"),
    ("Rowing", 2, "On which river is the Boat Race rowed?", "River Thames"),
    ("Rowing", 2, "In which year was the first Boat Race held?", "1829"),
    ("Rowing", 3, "Between which two London districts is the Boat Race course?", "Putney and Mortlake"),
    ("Rowing", 3, "In which year did the Boat Race famously end in a dead heat?", "1877"),
    ("Rowing", 3, "In which year was the first Women's Boat Race held?", "1927"),
    ("Rugby", 2, "Which trophy is contested between England and Scotland in the Six Nations?", "Calcutta Cup"),
    ("Rugby", 2, "Which trophy is awarded to a home nation that beats the other three in the Six Nations?", "Triple Crown"),
    ("Rugby", 2, "What is awarded to the team that finishes bottom of the Six Nations?", "The Wooden Spoon"),
    ("Rugby", 2, "In which year did Italy join to make the Five Nations the Six Nations?", "2000"),
    ("Snooker", 2, "Which player made the first televised maximum 147 break at the Crucible in 1983?", "Cliff Thorburn"),
    ("Snooker", 2, "Who won the 1985 World Snooker final on the final black against Steve Davis?", "Dennis Taylor"),
    ("Snooker", 2, "In which city is the Crucible Theatre?", "Sheffield"),
    ("Snooker", 2, "Who holds the record for most World Snooker titles in the modern era, jointly on seven?", "Stephen Hendry and Ronnie O'Sullivan"),
    ("Darts", 2, "At which venue is the PDC World Darts Championship held?", "Alexandra Palace"),
    ("Darts", 2, "Which darts player is nicknamed \"The Power\"?", "Phil Taylor"),
    ("Darts", 2, "Which darts player is nicknamed \"Mighty Mike\"?", "Michael van Gerwen"),
    ("Darts", 2, "Which darts player is nicknamed \"Snakebite\"?", "Peter Wright"),
    ("Darts", 2, "Which darts player is nicknamed \"The Nuke\"?", "Luke Littler"),
    ("Darts", 2, "Which darts player is nicknamed \"Cool Hand Luke\"?", "Luke Humphries"),
    ("Darts", 2, "Which darts player is nicknamed \"The Iceman\"?", "Gerwyn Price"),
    ("Darts", 2, "Which darts player is nicknamed \"The Flying Scotsman\"?", "Gary Anderson"),
    ("Darts", 2, "Which darts player is nicknamed \"Barney\"?", "Raymond van Barneveld"),
    ("Darts", 2, "What is the height of a darts bullseye from the floor, in feet and inches?", "5 feet 8 inches"),
    ("Darts", 2, "What is the minimum throwing distance (oche to board face) in darts?", "7 feet 9¼ inches"),
    ("Darts", 2, "What is the highest possible checkout in darts?", "170"),
    ("Golf", 2, "What is the name of the trophy awarded to the winner of the Open Championship?", "The Claret Jug"),
    ("Golf", 2, "In which year was the first Open Championship played?", "1860"),
    ("Golf", 2, "At which Scottish course was the first Open Championship played?", "Prestwick"),
    ("Sports Personality", 2, "Who was the first winner of BBC Sports Personality of the Year, in 1954?", "Chris Chataway"),
    ("Sports Personality", 2, "Which tennis player won BBC Sports Personality of the Year three times in the 2010s?", "Andy Murray"),
    ("FA Cup", 2, "At which stadium was the first FA Cup final played at Wembley, in 1923?", "Wembley Stadium (the \"White Horse Final\")"),
    ("FA Cup", 2, "Which club won the first FA Cup, in 1872?", "Wanderers"),
    ("FA Cup", 2, "Which non-top-flight club famously knocked out Newcastle in the 1972 FA Cup with a Ronnie Radford goal?", "Hereford United"),
    ("FA Cup", 2, "Which team was nicknamed the \"Crazy Gang\" when they won the 1988 FA Cup?", "Wimbledon"),
    ("FA Cup", 2, "Which club has won the FA Cup the most times?", "Arsenal"),
]
for sub, d, q, a in facts:
    if "White Horse" in a:
        continue
    b.add(sub, d, q, a)
b.write()
