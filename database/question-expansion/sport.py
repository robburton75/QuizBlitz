from qlib import Bank, table

b = Bank("sport_expansion.csv", "Sport")

wc = table("""
1930|Uruguay|Uruguay|Argentina
1934|Italy|Italy|Czechoslovakia
1938|Italy|France|Hungary
1950|Uruguay|Brazil|Brazil
1954|West Germany|Switzerland|Hungary
1958|Brazil|Sweden|Sweden
1962|Brazil|Chile|Czechoslovakia
1966|England|England|West Germany
1970|Brazil|Mexico|Italy
1974|West Germany|West Germany|Netherlands
1978|Argentina|Argentina|Netherlands
1982|Italy|Spain|West Germany
1986|Argentina|Mexico|West Germany
1990|West Germany|Italy|Argentina
1994|Brazil|United States|Italy
1998|France|France|Brazil
2002|Brazil|South Korea and Japan|Germany
2006|Italy|Germany|France
2010|Spain|South Africa|Netherlands
2014|Germany|Brazil|Argentina
2018|France|Russia|Croatia
2022|Argentina|Qatar|France
""", 4)
for yr, win, host, ru in wc:
    y = int(yr)
    d = 2 if y >= 1990 else 3 if y >= 1966 else 4
    b.add("Football - World Cup", d, f"Which country won the {yr} FIFA World Cup?", win)
    b.add("Football - World Cup", d, f"Which country hosted the {yr} FIFA World Cup?", host if " and " not in host else host)
    if y != 1950:
        b.add("Football - World Cup", min(4, d + 1), f"Which country were runners-up at the {yr} FIFA World Cup?", ru)
for yr, win in table("""
1991|United States
1995|Norway
1999|United States
2003|Germany
2007|Germany
2011|Japan
2015|United States
2019|United States
2023|Spain
""", 2):
    b.add("Football - Women's World Cup", 3, f"Which country won the {yr} FIFA Women's World Cup?", win)
for yr, win in table("""
1960|Soviet Union
1964|Spain
1968|Italy
1972|West Germany
1976|Czechoslovakia
1980|West Germany
1984|France
1988|Netherlands
1992|Denmark
1996|Germany
2000|France
2004|Greece
2008|Spain
2012|Spain
2016|Portugal
2020|Italy
2024|Spain
""", 2):
    y = int(yr)
    b.add("Football - European Championship", 2 if y >= 1996 else 3 if y >= 1984 else 4, f"Which country won UEFA Euro {yr}?" if y >= 1996 else f"Which country won the {yr} European Championship in football?", win)
for yr, host in table("""
1984|France
1988|West Germany
1992|Sweden
1996|England
2000|Belgium and the Netherlands
2004|Portugal
2008|Austria and Switzerland
2012|Poland and Ukraine
2016|France
2024|Germany
""", 2):
    b.add("Football - European Championship", 3, f"Which country or countries hosted UEFA Euro {yr}?", host)
for yr, win in table("""
2022|England
2025|England
2017|Netherlands
2013|Germany
2009|Germany
""", 2):
    b.add("Football - European Championship", 3, f"Which country won the UEFA Women's Euro {yr}?", win)

summer = table("""
1896|Athens|Greece
1900|Paris|France
1904|St Louis|United States
1908|London|United Kingdom
1912|Stockholm|Sweden
1920|Antwerp|Belgium
1924|Paris|France
1928|Amsterdam|Netherlands
1932|Los Angeles|United States
1936|Berlin|Germany
1948|London|United Kingdom
1952|Helsinki|Finland
1956|Melbourne|Australia
1960|Rome|Italy
1964|Tokyo|Japan
1968|Mexico City|Mexico
1972|Munich|West Germany
1976|Montreal|Canada
1980|Moscow|Soviet Union
1984|Los Angeles|United States
1988|Seoul|South Korea
1992|Barcelona|Spain
1996|Atlanta|United States
2000|Sydney|Australia
2004|Athens|Greece
2008|Beijing|China
2012|London|United Kingdom
2016|Rio de Janeiro|Brazil
2024|Paris|France
2028|Los Angeles|United States
2032|Brisbane|Australia
""", 3)
for yr, city, country in summer:
    y = int(yr)
    d = 1 if y >= 2000 else 2 if y >= 1960 else 3 if y >= 1920 else 4
    verb = "is hosting" if y > 2026 else "hosted"
    b.add("Olympics", d, f"Which city {verb} the {yr} Summer Olympics?" if y <= 2026 else f"Which city has been chosen to host the {yr} Summer Olympics?", city)
b.add("Olympics", 2, "Which city hosted the Summer Olympics that were postponed from 2020 to 2021?", "Tokyo")
winter = table("""
1924|Chamonix
1928|St. Moritz
1932|Lake Placid
1936|Garmisch-Partenkirchen
1948|St. Moritz
1952|Oslo
1956|Cortina d'Ampezzo
1960|Squaw Valley
1964|Innsbruck
1968|Grenoble
1972|Sapporo
1976|Innsbruck
1980|Lake Placid
1984|Sarajevo
1988|Calgary
1992|Albertville
1994|Lillehammer
1998|Nagano
2002|Salt Lake City
2006|Turin
2010|Vancouver
2014|Sochi
2018|Pyeongchang
2022|Beijing
2026|Milan and Cortina d'Ampezzo
""", 2)
for yr, city in winter:
    y = int(yr)
    b.add("Olympics", 2 if y >= 1994 else 3 if y >= 1964 else 4, f"Which city hosted the {yr} Winter Olympics?" if y < 2026 else "Which Italian cities are co-hosting the 2026 Winter Olympics?", city)

f1 = table("""
1950|Giuseppe Farina
1951|Juan Manuel Fangio
1952|Alberto Ascari
1953|Alberto Ascari
1954|Juan Manuel Fangio
1955|Juan Manuel Fangio
1956|Juan Manuel Fangio
1957|Juan Manuel Fangio
1958|Mike Hawthorn
1959|Jack Brabham
1960|Jack Brabham
1961|Phil Hill
1962|Graham Hill
1963|Jim Clark
1964|John Surtees
1965|Jim Clark
1966|Jack Brabham
1967|Denny Hulme
1968|Graham Hill
1969|Jackie Stewart
1970|Jochen Rindt
1971|Jackie Stewart
1972|Emerson Fittipaldi
1973|Jackie Stewart
1974|Emerson Fittipaldi
1975|Niki Lauda
1976|James Hunt
1977|Niki Lauda
1978|Mario Andretti
1979|Jody Scheckter
1980|Alan Jones
1981|Nelson Piquet
1982|Keke Rosberg
1983|Nelson Piquet
1984|Niki Lauda
1985|Alain Prost
1986|Alain Prost
1987|Nelson Piquet
1988|Ayrton Senna
1989|Alain Prost
1990|Ayrton Senna
1991|Ayrton Senna
1992|Nigel Mansell
1993|Alain Prost
1994|Michael Schumacher
1995|Michael Schumacher
1996|Damon Hill
1997|Jacques Villeneuve
1998|Mika Häkkinen
1999|Mika Häkkinen
2000|Michael Schumacher
2001|Michael Schumacher
2002|Michael Schumacher
2003|Michael Schumacher
2004|Michael Schumacher
2005|Fernando Alonso
2006|Fernando Alonso
2007|Kimi Räikkönen
2008|Lewis Hamilton
2009|Jenson Button
2010|Sebastian Vettel
2011|Sebastian Vettel
2012|Sebastian Vettel
2013|Sebastian Vettel
2014|Lewis Hamilton
2015|Lewis Hamilton
2016|Nico Rosberg
2017|Lewis Hamilton
2018|Lewis Hamilton
2019|Lewis Hamilton
2020|Lewis Hamilton
2021|Max Verstappen
2022|Max Verstappen
2023|Max Verstappen
2024|Max Verstappen
""", 2)
for yr, champ in f1:
    y = int(yr)
    d = 2 if y >= 2005 else 3 if y >= 1976 else 4
    b.add("Formula 1 Champions", d, f"Who won the {yr} Formula One World Drivers' Championship?", champ)

wim_m = table("""
1968|Rod Laver
1969|Rod Laver
1970|John Newcombe
1971|John Newcombe
1972|Stan Smith
1973|Jan Kodeš
1974|Jimmy Connors
1975|Arthur Ashe
1976|Björn Borg
1977|Björn Borg
1978|Björn Borg
1979|Björn Borg
1980|Björn Borg
1981|John McEnroe
1982|Jimmy Connors
1983|John McEnroe
1984|John McEnroe
1985|Boris Becker
1986|Boris Becker
1987|Pat Cash
1988|Stefan Edberg
1989|Boris Becker
1990|Stefan Edberg
1991|Michael Stich
1992|Andre Agassi
1993|Pete Sampras
1994|Pete Sampras
1995|Pete Sampras
1996|Richard Krajicek
1997|Pete Sampras
1998|Pete Sampras
1999|Pete Sampras
2000|Pete Sampras
2001|Goran Ivanišević
2002|Lleyton Hewitt
2003|Roger Federer
2004|Roger Federer
2005|Roger Federer
2006|Roger Federer
2007|Roger Federer
2008|Rafael Nadal
2009|Roger Federer
2010|Rafael Nadal
2011|Novak Djokovic
2012|Roger Federer
2013|Andy Murray
2014|Novak Djokovic
2015|Novak Djokovic
2016|Andy Murray
2017|Roger Federer
2018|Novak Djokovic
2019|Novak Djokovic
2021|Novak Djokovic
2022|Novak Djokovic
2023|Carlos Alcaraz
2024|Carlos Alcaraz
2025|Jannik Sinner
""", 2)
for yr, champ in wim_m:
    y = int(yr)
    b.add("Tennis - Wimbledon", 2 if y >= 2008 else 3 if y >= 1980 else 4, f"Who won the men's singles title at Wimbledon in {yr}?", champ)
wim_w = table("""
1968|Billie Jean King
1969|Ann Jones
1970|Margaret Court
1971|Evonne Goolagong
1972|Billie Jean King
1973|Billie Jean King
1974|Chris Evert
1975|Billie Jean King
1976|Chris Evert
1977|Virginia Wade
1978|Martina Navratilova
1979|Martina Navratilova
1980|Evonne Goolagong Cawley
1981|Chris Evert
1982|Martina Navratilova
1983|Martina Navratilova
1984|Martina Navratilova
1985|Martina Navratilova
1986|Martina Navratilova
1987|Martina Navratilova
1988|Steffi Graf
1989|Steffi Graf
1990|Martina Navratilova
1991|Steffi Graf
1992|Steffi Graf
1993|Steffi Graf
1994|Conchita Martínez
1995|Steffi Graf
1996|Steffi Graf
1997|Martina Hingis
1998|Jana Novotná
1999|Lindsay Davenport
2000|Venus Williams
2001|Venus Williams
2002|Serena Williams
2003|Serena Williams
2004|Maria Sharapova
2005|Venus Williams
2006|Amélie Mauresmo
2007|Venus Williams
2008|Venus Williams
2009|Serena Williams
2010|Serena Williams
2011|Petra Kvitová
2012|Serena Williams
2013|Marion Bartoli
2014|Petra Kvitová
2015|Serena Williams
2016|Serena Williams
2017|Garbiñe Muguruza
2018|Angelique Kerber
2019|Simona Halep
2021|Ashleigh Barty
2022|Elena Rybakina
2023|Markéta Vondroušová
2024|Barbora Krejčíková
2025|Iga Świątek
""", 2)
for yr, champ in wim_w:
    y = int(yr)
    b.add("Tennis - Wimbledon", 2 if y >= 2008 else 3 if y >= 1980 else 4, f"Who won the women's singles title at Wimbledon in {yr}?", champ)

gen = table("""
Football|1|How many players does each team have on the pitch in a football (soccer) match?|11
Football|1|How long is a standard professional football match, excluding stoppage time?|90 minutes
Football|1|What colour card does a referee show to send a player off?|Red
Football|1|What is it called when a player scores three goals in one match?|Hat-trick
Football|2|How far is the penalty spot from the goal line in football?|12 yards (11 metres)
Football|2|What is the maximum number of substitutes a team may use in a Premier League match under the five-substitute rule?|Five
Football|2|How wide is a regulation football goal?|8 yards (7.32 metres)
Football|2|How high is a regulation football goal?|8 feet (2.44 metres)
Football|2|What does VAR stand for in football?|Video Assistant Referee
Football|2|Which country has won the most men's FIFA World Cups?|Brazil
Football|2|Who scored a hat-trick for England in the 1966 World Cup final?|Geoff Hurst
Football|2|Who captained England to victory in the 1966 World Cup?|Bobby Moore
Football|2|Who managed England to victory in the 1966 World Cup?|Alf Ramsey
Football|2|Which Argentine player scored the "Hand of God" goal in 1986?|Diego Maradona
Football|2|Which country did Pelé play for?|Brazil
Football|2|Which French player headbutted Marco Materazzi in the 2006 World Cup final?|Zinedine Zidane
Football|2|What nickname is given to the Brazilian national team's famous yellow shirts?|Canarinho (A Seleção)
Football|2|What is the nickname of the Italian national football team?|Azzurri
Football|2|What is the nickname of the Netherlands national football team, from their orange kit?|Oranje
Football|2|What is the nickname of the Australian men's national football team?|Socceroos
Football|2|What is the nickname of the Australian women's national football team?|Matildas
Football|2|What is the nickname of England's women's national football team?|Lionesses
Football|2|What is the nickname of Argentina's national football team, from its shirts?|La Albiceleste
Football|2|What is the nickname of Belgium's national football team?|Red Devils
Football|2|What is the nickname of Cameroon's national football team?|Indomitable Lions
Football|2|What is the nickname of Nigeria's national football team?|Super Eagles
Football|2|What is the nickname of Ghana's national football team?|Black Stars
Football|2|What is the nickname of Japan's national football team?|Samurai Blue
Football|2|What is the nickname of Spain's national football team?|La Roja
Football|2|What is the nickname of Scotland's national team supporters?|Tartan Army
Football|2|Which English club is nicknamed "the Gunners"?|Arsenal
Football|2|Which English club is nicknamed "the Red Devils"?|Manchester United
Football|2|Which English club is nicknamed "the Citizens"?|Manchester City
Football|2|Which English club is nicknamed "the Blues" and plays at Stamford Bridge?|Chelsea
Football|2|Which English club is nicknamed "the Reds" and plays at Anfield?|Liverpool
Football|2|Which English club is nicknamed "the Toffees"?|Everton
Football|2|Which English club is nicknamed "Spurs"?|Tottenham Hotspur
Football|2|Which English club is nicknamed "the Magpies" and plays at St James' Park?|Newcastle United
Football|2|Which English club is nicknamed "the Hammers"?|West Ham United
Football|2|Which English club is nicknamed "the Villans"?|Aston Villa
Football|2|Which English club is nicknamed "the Foxes"?|Leicester City
Football|2|Which English club is nicknamed "the Saints"?|Southampton
Football|2|Which English club is nicknamed "the Canaries"?|Norwich City
Football|2|Which English club is nicknamed "the Seagulls"?|Brighton & Hove Albion
Football|2|Which English club is nicknamed "the Eagles" and plays at Selhurst Park?|Crystal Palace
Football|2|Which English club is nicknamed "the Cherries"?|AFC Bournemouth
Football|2|Which English club is nicknamed "the Wolves"?|Wolverhampton Wanderers
Football|2|Which English club is nicknamed "the Owls"?|Sheffield Wednesday
Football|2|Which English club is nicknamed "the Blades"?|Sheffield United
Football|2|Which English club is nicknamed "the Baggies"?|West Bromwich Albion
Football|2|Which English club is nicknamed "the Black Cats"?|Sunderland
Football|2|Which English club is nicknamed "the Potters"?|Stoke City
Football|2|Which English club is nicknamed "the Tractor Boys"?|Ipswich Town
Football|3|Which English club is nicknamed "the Cottagers"?|Fulham
Football|3|Which English club is nicknamed "the Bees"?|Brentford
Football|3|Which English club is nicknamed "the Hornets"?|Watford
Football|3|Which English club is nicknamed "the Clarets" and plays at Turf Moor?|Burnley
Football|3|Which English club is nicknamed "the Tigers"?|Hull City
Football|3|Which English club is nicknamed "the Rams"?|Derby County
Football|3|Which English club is nicknamed "the Hatters"?|Luton Town
Football|3|Which English club is nicknamed "Pompey"?|Portsmouth
Football|3|Which English club is nicknamed "the Royals"?|Reading
Football|3|Which English club is nicknamed "the Trotters"?|Bolton Wanderers
Football|3|Which English club is nicknamed "the Lilywhites" and plays at Deepdale?|Preston North End
Football|3|Which English club is nicknamed "the Addicks"?|Charlton Athletic
Football|3|Which English club is nicknamed "the Lions" and plays at The Den?|Millwall
Football|3|Which English club is nicknamed "the Posh"?|Peterborough United
Football|3|Which English club is nicknamed "the Shrimpers"?|Southend United
Football|3|Which English club is nicknamed "the Gills"?|Gillingham
Football|3|Which English club is nicknamed "Boro"?|Middlesbrough
Football|3|Which Scottish club is nicknamed "the Bhoys"?|Celtic
Football|3|Which Scottish club is nicknamed "the Gers"?|Rangers
Football|3|Which Scottish club is nicknamed "the Dons"?|Aberdeen
Football|3|Which Scottish club is nicknamed "the Jambos"?|Heart of Midlothian
Football|3|Which Scottish club is nicknamed "the Hibees"?|Hibernian
Football|3|Which Spanish club is nicknamed "Los Blancos"?|Real Madrid
Football|3|Which Spanish club's fans are called "Culés"?|Barcelona
Football|3|Which Italian club is nicknamed "the Old Lady" (La Vecchia Signora)?|Juventus
Football|3|Which Italian club is nicknamed "the Rossoneri"?|AC Milan
Football|3|Which Italian club is nicknamed "the Nerazzurri"?|Inter Milan
Football|3|Which German club is nicknamed "Die Roten" and plays at the Allianz Arena?|Bayern Munich
Football|3|Which German club plays at the Westfalenstadion (Signal Iduna Park)?|Borussia Dortmund
Football|3|Which French club is based at the Parc des Princes?|Paris Saint-Germain
Football|3|Which Portuguese club is nicknamed "the Eagles" and plays at the Estádio da Luz?|Benfica
Football|3|Which Dutch club plays at the Johan Cruyff Arena?|Ajax
Football|2|At which stadium does Manchester United play?|Old Trafford
Football|2|At which stadium does Arsenal play?|Emirates Stadium
Football|2|At which stadium does Manchester City play?|Etihad Stadium
Football|2|At which stadium does Real Madrid play?|Santiago Bernabéu
Football|2|At which stadium does Barcelona play its home matches traditionally?|Camp Nou
Football|2|At which stadium do AC Milan and Inter Milan both play?|San Siro
Football|2|At which stadium does Celtic play?|Celtic Park
Football|2|At which stadium does Rangers play?|Ibrox
Football|2|Which stadium hosts the FA Cup final?|Wembley Stadium
Football|2|Which stadium was the home of Arsenal before the Emirates?|Highbury
Football|2|Which stadium was the home of Tottenham Hotspur until 2017?|White Hart Lane
Football|2|Which stadium was the home of West Ham United until 2016?|Upton Park (Boleyn Ground)
Football|2|Which stadium was the home of Everton from 1892 until 2025?|Goodison Park
Football|2|What is the oldest football competition in the world, first played in 1871-72?|FA Cup
Football|2|Which club won the first FA Cup final in 1872?|Wanderers
Football|2|In what year was the Premier League founded?|1992
Football|2|Which club won the first Premier League title in 1992-93?|Manchester United
Football|2|Which club won the 2003-04 Premier League without losing a match?|Arsenal
Football|2|What nickname was given to Arsenal's unbeaten 2003-04 team?|The Invincibles
Football|2|Which club won the Premier League in 2015-16 at odds of 5,000-1?|Leicester City
Football|2|Who managed Leicester City to the 2015-16 Premier League title?|Claudio Ranieri
Football|2|Who managed Manchester United from 1986 to 2013?|Alex Ferguson
Football|2|Who managed Arsenal from 1996 to 2018?|Arsène Wenger
Football|2|Which Liverpool manager led them to their first Premier League title in 2019-20?|Jürgen Klopp
Football|2|Which manager led Manchester City to a treble in 2022-23?|Pep Guardiola
Football|2|Which club won the treble of Premier League, FA Cup and Champions League in 1998-99?|Manchester United
Football|2|In which city did Liverpool come back from 3-0 down to win the 2005 Champions League final?|Istanbul
Football|2|Which club won the first European Cup in 1956?|Real Madrid
Football|2|Which was the first British club to win the European Cup, in 1967?|Celtic
Football|2|Which was the first English club to win the European Cup, in 1968?|Manchester United
Football|2|What nickname was given to Celtic's 1967 European Cup-winning team?|The Lisbon Lions
Football|2|Which club has won the most European Cups/Champions League titles?|Real Madrid
Football|3|Which English club won back-to-back European Cups in 1979 and 1980 under Brian Clough?|Nottingham Forest
Football|3|Which club did Brian Clough lead to the league title in 1971-72 before Nottingham Forest?|Derby County
Football|3|Which English club won the European Cup in 1982?|Aston Villa
Football|3|Which English club won the Champions League in 2012 on penalties in Munich?|Chelsea
Football|3|Which player scored the winning penalty for Chelsea in the 2012 Champions League final?|Didier Drogba
Football|3|Who scored the winning goal in the 1999 Champions League final for Manchester United?|Ole Gunnar Solskjær
Football|3|Which English club won the Champions League in 2019 in Madrid?|Liverpool
Football|3|Which English club won its first Champions League in 2023 in Istanbul?|Manchester City
Football|3|Who is England men's all-time top goalscorer?|Harry Kane
Football|3|Which player won the Ballon d'Or a record eight times?|Lionel Messi
Football|3|Which English player won the Ballon d'Or in 1966?|Bobby Charlton
Football|3|Who was the last English player to win the Ballon d'Or, in 2001?|Michael Owen
Football|3|Which Northern Irish player won the Ballon d'Or in 1968?|George Best
Football|3|Who was the first winner of the Ballon d'Or in 1956?|Stanley Matthews
Football|3|Which Liberian player, later his country's president, won the Ballon d'Or in 1995?|George Weah
Football|3|Which Dutch player gave his name to a famous "turn"?|Johan Cruyff
Football|3|What is "Total Football" associated with?|The Netherlands and Ajax in the 1970s
Football|3|Which German player was nicknamed "Der Kaiser"?|Franz Beckenbauer
Football|3|Which German striker was nicknamed "Der Bomber"?|Gerd Müller
Football|3|Which Hungarian player was nicknamed "the Galloping Major"?|Ferenc Puskás
Football|3|Which Portuguese player was nicknamed "the Black Panther"?|Eusébio
Football|3|Which Brazilian player was nicknamed "O Fenômeno"?|Ronaldo (Ronaldo Nazário)
Football|3|Which Italian player was nicknamed "the Divine Ponytail"?|Roberto Baggio
Football|3|Which English player was nicknamed "Gazza"?|Paul Gascoigne
Football|3|Which Welsh player became the world's most expensive footballer when he joined Real Madrid in 2013?|Gareth Bale
Football|3|Who is Wales men's all-time top goalscorer?|Gareth Bale
Football|3|Which player holds the record for most appearances for England men?|Peter Shilton
Football|3|What is awarded to the top goalscorer at the FIFA World Cup?|Golden Boot
Football|3|Who won the Golden Boot at the 1986 World Cup?|Gary Lineker
Football|3|Who won the Golden Boot at the 2018 World Cup?|Harry Kane
Football|3|Who won the Golden Boot at the 2022 World Cup?|Kylian Mbappé
Football|3|Who scored a hat-trick in the 2022 World Cup final?|Kylian Mbappé
Football|3|Which country beat Brazil 7-1 in the 2014 World Cup semi-final?|Germany
Football|3|Which country did England beat in the 1966 World Cup final?|West Germany
Football|3|What was the score in the 1966 World Cup final?|4-2 to England
Football|3|Which nation knocked England out of the 1990 World Cup on penalties in the semi-final?|West Germany
Football|3|Which nation knocked England out of Euro 96 on penalties in the semi-final?|Germany
Football|3|Which nation beat England in the Euro 2020 final on penalties?|Italy
Football|3|Which nation beat England in the Euro 2024 final?|Spain
Football|3|Which mascot represented the 1966 World Cup?|World Cup Willie
Football|3|What was the name of the official mascot of the 2022 World Cup in Qatar?|La'eeb
Football|3|What is the name of the trophy awarded to the men's World Cup winners since 1974?|FIFA World Cup Trophy
Football|3|What was the name of the original men's World Cup trophy, stolen in 1966?|Jules Rimet Trophy
Football|3|What was the name of the dog who found the stolen World Cup trophy in 1966?|Pickles
Football|4|Which Scottish club won the European Cup Winners' Cup in 1983 under Alex Ferguson?|Aberdeen
Football|4|Which club won the first ever Scottish league title, shared in 1890-91?|Dumbarton and Rangers
Football|4|Which non-league club famously beat Newcastle in the 1972 FA Cup with a goal by Ronnie Radford?|Hereford United
Football|4|Which club won the "Crazy Gang" FA Cup final against Liverpool in 1988?|Wimbledon
Football|4|What was the 1923 FA Cup final, the first at Wembley, nicknamed?|The White Horse Final
Football|4|Which goalkeeper played on in the 1956 FA Cup final with a broken neck?|Bert Trautmann
Football|4|Which club did Pelé play for in the United States?|New York Cosmos
Football|4|Which Brazilian club did Pelé play for most of his career?|Santos
Football|4|Which Argentine club did Diego Maradona first play for professionally?|Argentinos Juniors
Football|4|Which Italian club did Diego Maradona lead to two Serie A titles?|Napoli
Football|4|Which club did Lionel Messi join after leaving Barcelona in 2021?|Paris Saint-Germain
Football|4|Which English club did Cristiano Ronaldo first join, in 2003?|Manchester United
Football|4|From which Portuguese club did Manchester United sign Cristiano Ronaldo?|Sporting CP
Rugby|1|How many players are on a rugby union team on the field?|15
Rugby|2|How many players are on a rugby league team on the field?|13
Rugby|2|How many points is a try worth in rugby union?|5
Rugby|2|How many points is a try worth in rugby league?|4
Rugby|2|How many points is a drop goal worth in rugby union?|3
Rugby|2|How many points is a conversion worth in rugby union?|2
Rugby|2|What is the nickname of the New Zealand national rugby union team?|All Blacks
Rugby|2|What is the nickname of the South African national rugby union team?|Springboks
Rugby|2|What is the nickname of the Australian national rugby union team?|Wallabies
Rugby|2|What is the nickname of the Argentine national rugby union team?|Los Pumas
Rugby|2|What is the nickname of the combined British and Irish touring rugby team?|The Lions
Rugby|2|What is the name of the Maori war dance performed by the All Blacks?|Haka
Rugby|2|Which six nations compete in the Six Nations Championship?|England, France, Ireland, Italy, Scotland and Wales
Rugby|2|Which country joined the Five Nations in 2000 to make it the Six Nations?|Italy
Rugby|2|What is it called when a team beats all the other Six Nations teams in one tournament?|Grand Slam
Rugby|2|What trophy is awarded to a Home Nation that beats the other three in the Six Nations?|Triple Crown
Rugby|2|What is the name of the trophy contested between England and Scotland?|Calcutta Cup
Rugby|2|What is awarded to the team that finishes bottom of the Six Nations?|Wooden spoon
Rugby|2|Which country won the 2003 Rugby World Cup?|England
Rugby|2|Who kicked England's winning drop goal in the 2003 Rugby World Cup final?|Jonny Wilkinson
Rugby|2|Which country won the first Rugby World Cup in 1987?|New Zealand
Rugby|2|Which country won the 1995 Rugby World Cup as hosts?|South Africa
Rugby|2|Which country won the 2023 Rugby World Cup?|South Africa
Rugby|2|Which country won the 2019 Rugby World Cup?|South Africa
Rugby|2|Which country won the 2015 Rugby World Cup?|New Zealand
Rugby|2|Which country won the 2011 Rugby World Cup?|New Zealand
Rugby|2|Which country won the 2007 Rugby World Cup?|South Africa
Rugby|2|Which country won the 1999 Rugby World Cup?|Australia
Rugby|2|Which country won the 1991 Rugby World Cup?|Australia
Rugby|2|What is the name of the Rugby World Cup trophy?|Webb Ellis Cup
Rugby|2|Which school gave its name to rugby football?|Rugby School
Rugby|3|What is a "scrum-half" responsible for at a scrum?|Feeding the ball into the scrum
Rugby|3|How many players form a rugby union scrum per side?|Eight
Rugby|3|What is the name of the contest when the ball is thrown in from touch and players are lifted?|Lineout
Rugby|3|What is the name of the trophy contested between Australia and New Zealand?|Bledisloe Cup
Rugby|3|What is the annual Southern Hemisphere international rugby union competition called?|The Rugby Championship
Rugby|3|Which stadium is the home of English rugby union?|Twickenham
Rugby|3|Which stadium is the home of Welsh rugby union?|Principality Stadium (Millennium Stadium)
Rugby|3|Which stadium is the home of Scottish rugby union?|Murrayfield
Rugby|3|Which stadium is the home of Irish rugby union?|Aviva Stadium
Rugby|3|Which rugby league final is played at Wembley each year?|Challenge Cup final
Rugby|3|What is the name of the State of Origin series' competing states?|New South Wales and Queensland
Rugby|3|Which country hosted the 2023 Rugby World Cup?|France
Rugby|3|Which country hosted the 2019 Rugby World Cup?|Japan
Rugby|3|Which All Black winger famously ran over England's defence in the 1995 World Cup semi-final?|Jonah Lomu
Rugby|4|Which Welsh scrum-half scored a famous try for the Barbarians against New Zealand in 1973?|Gareth Edwards
Rugby|4|Which South African captain received the 1995 World Cup from Nelson Mandela?|François Pienaar
Rugby|4|Which England captain lifted the 2003 Rugby World Cup?|Martin Johnson
Rugby|4|Who was England's head coach when they won the 2003 Rugby World Cup?|Clive Woodward
Cricket|1|How many players are on a cricket team?|11
Cricket|2|How many balls are bowled in a standard over in cricket?|Six
Cricket|2|How many runs are scored for hitting the ball over the boundary without bouncing?|Six
Cricket|2|How many runs are scored if the ball reaches the boundary after bouncing?|Four
Cricket|2|What is the term for a batter being dismissed without scoring?|Duck
Cricket|2|What is the term for a batter scoring 100 runs in an innings?|Century
Cricket|2|What does LBW stand for in cricket?|Leg before wicket
Cricket|2|What is the name for the three wooden posts at each end of the pitch?|Stumps
Cricket|2|What is the name for the two small pieces of wood on top of the stumps?|Bails
Cricket|2|What is the length of a cricket pitch between the stumps?|22 yards
Cricket|2|What is the name of the trophy contested in Test cricket between England and Australia?|The Ashes
Cricket|2|Which ground in London is known as the "Home of Cricket"?|Lord's
Cricket|2|Which Australian batsman finished his Test career with an average of 99.94?|Don Bradman
Cricket|2|What is the shortest professional format of cricket, with 20 overs per side?|Twenty20
Cricket|2|What is a "maiden over" in cricket?|An over with no runs conceded
Cricket|2|What is a bowler taking three wickets with consecutive balls called?|Hat-trick
Cricket|2|Which country won the first men's Cricket World Cup in 1975?|West Indies
Cricket|2|Which country won the 2019 men's Cricket World Cup, at Lord's?|England
Cricket|2|Which country won the 1983 men's Cricket World Cup?|India
Cricket|2|Which country won the 1992 men's Cricket World Cup?|Pakistan
Cricket|2|Who captained Pakistan to the 1992 Cricket World Cup and later became Prime Minister?|Imran Khan
Cricket|2|Which country won the 1996 men's Cricket World Cup?|Sri Lanka
Cricket|2|Which country won the 2011 men's Cricket World Cup on home soil?|India
Cricket|2|Which country won the 2023 men's Cricket World Cup?|Australia
Cricket|3|Which Indian batsman was nicknamed "the Little Master" and scored 100 international centuries?|Sachin Tendulkar
Cricket|3|Which West Indian batsman holds the record for the highest Test score of 400 not out?|Brian Lara
Cricket|3|Which Sri Lankan bowler took 800 Test wickets?|Muttiah Muralitharan
Cricket|3|Which Australian leg-spinner bowled the "Ball of the Century" to Mike Gatting in 1993?|Shane Warne
Cricket|3|Which English all-rounder's heroics in 1981 became known as "Botham's Ashes"?|Ian Botham
Cricket|3|Which English all-rounder starred in the 2019 World Cup final and the Headingley Test that year?|Ben Stokes
Cricket|3|Who is England's leading Test wicket-taker?|James Anderson
Cricket|3|Who is England's leading Test run-scorer?|Joe Root
Cricket|3|What is the Ashes urn traditionally said to contain?|The ashes of a burnt bail
Cricket|3|In which year did the Ashes legend begin with a mock obituary for English cricket?|1882
Cricket|3|What is the name for a delivery that bounces twice or rolls along the ground — no, what is a "yorker"?|A ball pitched at the batter's feet
Cricket|3|What is a "googly" in cricket?|A leg-spinner's delivery that turns the opposite way
Cricket|3|What is the name of the annual English cricket almanack, known as "the Bible of Cricket"?|Wisden
Cricket|3|What is the name of the fielding position directly behind the batter's stumps?|Wicketkeeper
Cricket|3|What is the name of the Indian T20 franchise league founded in 2008?|Indian Premier League
Cricket|3|What is the name of England's 100-ball cricket competition launched in 2021?|The Hundred
Cricket|3|Which county has won the most County Championship titles?|Yorkshire
Cricket|4|Which ground hosts the famous Boxing Day Test in Australia?|Melbourne Cricket Ground
Cricket|4|Which English Test ground is in Nottingham?|Trent Bridge
Cricket|4|Which English Test ground is in Birmingham?|Edgbaston
Cricket|4|Which English Test ground is in Leeds?|Headingley
Cricket|4|Which English Test ground is in Manchester?|Old Trafford
Cricket|4|Which London Test ground is not Lord's?|The Oval
Cricket|4|What was the controversial "Bodyline" tactic used against?|Australia (Don Bradman)
Cricket|4|Who was England's captain during the 1932-33 Bodyline series?|Douglas Jardine
Cricket|4|Which bowler's speed was clocked at 161.3 km/h, the fastest recorded delivery?|Shoaib Akhtar
Tennis|1|Which Grand Slam tournament is played on grass?|Wimbledon
Tennis|2|Which Grand Slam tournament is played on clay?|French Open
Tennis|2|Which Grand Slam tournament is held first each year?|Australian Open
Tennis|2|In which city is the US Open played?|New York
Tennis|2|What is the name of the stadium where the French Open is played?|Stade Roland Garros
Tennis|2|What is a score of zero called in tennis?|Love
Tennis|2|What is the term for 40-40 in tennis?|Deuce
Tennis|2|What is a serve that the receiver fails to touch called?|Ace
Tennis|2|What is the term for winning all four Grand Slam titles in one calendar year?|Grand Slam
Tennis|2|Which player has won the most French Open men's singles titles?|Rafael Nadal
Tennis|2|Which player has won the most women's singles titles at Wimbledon?|Martina Navratilova
Tennis|2|Who was the first British man to win Wimbledon singles since Fred Perry?|Andy Murray
Tennis|2|Who was the last British man to win Wimbledon before Andy Murray, in 1936?|Fred Perry
Tennis|2|Which British woman won the 2021 US Open as a qualifier?|Emma Raducanu
Tennis|2|Who was the last British woman to win Wimbledon singles, in 1977?|Virginia Wade
Tennis|3|Which player is the only one to win a Golden Slam, all four majors and Olympic gold in one year?|Steffi Graf
Tennis|3|In which year did Steffi Graf win the Golden Slam?|1988
Tennis|3|Who is the only man to win the calendar Grand Slam twice?|Rod Laver
Tennis|3|What is the name of the men's international team competition in tennis?|Davis Cup
Tennis|3|What is the name of the women's international team competition in tennis, renamed in 2020?|Billie Jean King Cup
Tennis|3|Which famous 1973 match saw Billie Jean King play Bobby Riggs?|Battle of the Sexes
Tennis|3|Which player famously shouted "You cannot be serious!" at Wimbledon?|John McEnroe
Tennis|3|Who won the longest tennis match in history, at Wimbledon in 2010, against Nicolas Mahut?|John Isner
Tennis|3|What colour must players wear at Wimbledon?|White
Tennis|3|What fruit is traditionally eaten with cream at Wimbledon?|Strawberries
Tennis|3|What is the name of the hill at Wimbledon where fans watch on a big screen?|Henman Hill (Murray Mound)
Tennis|3|Which Australian player won the 2002 Wimbledon men's title?|Lleyton Hewitt
Tennis|3|Which player won Wimbledon in 2001 as a wildcard?|Goran Ivanišević
Tennis|3|Who did Andy Murray beat in the 2013 Wimbledon final?|Novak Djokovic
Tennis|3|At which Olympics did Andy Murray win his first singles gold medal?|London 2012
Tennis|4|What is the trophy awarded to the Wimbledon ladies' singles champion?|Venus Rosewater Dish
Tennis|4|What is the Hawk-Eye system used for in tennis?|Line-calling ball tracking
Golf|1|How many holes are played in a standard round of golf?|18
Golf|2|What is the term for one stroke under par on a hole?|Birdie
Golf|2|What is the term for two strokes under par on a hole?|Eagle
Golf|2|What is the term for three strokes under par on a hole?|Albatross (double eagle)
Golf|2|What is the term for one stroke over par on a hole?|Bogey
Golf|2|What is a hole in one also known as?|Ace
Golf|2|Which golf tournament awards a green jacket to the winner?|The Masters
Golf|2|Where is the Masters golf tournament held?|Augusta National Golf Club
Golf|2|What is the oldest golf major, first played in 1860?|The Open Championship
Golf|2|What is the trophy awarded to the winner of The Open?|Claret Jug
Golf|2|What is the biennial golf competition between Europe and the United States?|Ryder Cup
Golf|2|Which Scottish town is known as the "home of golf"?|St Andrews
Golf|2|What word do golfers shout to warn others of a wayward ball?|Fore
Golf|2|Which golfer has won the most men's major championships, with 18?|Jack Nicklaus
Golf|2|Which golfer is nicknamed "the Golden Bear"?|Jack Nicklaus
Golf|2|Which golfer is nicknamed "the Big Easy"?|Ernie Els
Golf|2|Which golfer was nicknamed "the King"?|Arnold Palmer
Golf|2|Which golfer is nicknamed "the Great White Shark"?|Greg Norman
Golf|2|Which golfer is nicknamed "Lefty"?|Phil Mickelson
Golf|3|Which golfer completed the "Tiger Slam", holding all four majors at once in 2000-01?|Tiger Woods
Golf|3|Which Northern Irish golfer won the Masters in 2025 to complete the career Grand Slam?|Rory McIlroy
Golf|3|Which Spanish golfer won the Open three times, including at St Andrews in 1984?|Seve Ballesteros
Golf|3|Which English golfer won the Masters three times (1989, 1990, 1996)?|Nick Faldo
Golf|3|Which Welsh golfer won the 1988 Masters?|Sandy Lyle
Golf|3|Which Welsh golfer won the 1991 Masters?|Ian Woosnam
Golf|3|Which English golfer won the 2013 US Open?|Justin Rose
Golf|3|Which English golfer won the 2016 Olympic gold medal in golf?|Justin Rose
Golf|3|What is the name of the women's equivalent of the Ryder Cup?|Solheim Cup
Golf|3|What is the name of the trophy for the PGA Championship?|Wanamaker Trophy
Golf|3|How many clubs is a golfer allowed to carry in competition?|14
Golf|3|What is the name of the famous bridge over the Swilcan Burn at St Andrews?|Swilcan Bridge
Golf|3|What is the name of the stretch of holes 11-13 at Augusta?|Amen Corner
Golf|4|Who captained Europe to victory in the 2023 Ryder Cup in Rome?|Luke Donald
Golf|4|What is the name of the 17th hole at St Andrews' Old Course?|Road Hole
Golf|4|Which golfer hit a golf shot on the Moon in 1971?|Alan Shepard
Boxing|2|What weight division is the heaviest in professional boxing?|Heavyweight
Boxing|2|Which boxer was nicknamed "The Greatest"?|Muhammad Ali
Boxing|2|What was Muhammad Ali's birth name?|Cassius Clay
Boxing|2|Which boxer was nicknamed "Iron Mike"?|Mike Tyson
Boxing|2|Which boxer was nicknamed "the Brown Bomber"?|Joe Louis
Boxing|2|What does KO stand for in boxing?|Knockout
Boxing|2|How many minutes long is a round in men's professional boxing?|Three minutes
Boxing|3|What was the 1974 Ali v Foreman fight in Zaire called?|The Rumble in the Jungle
Boxing|3|What was the 1975 Ali v Frazier fight in the Philippines called?|The Thrilla in Manila
Boxing|3|Which boxer bit Evander Holyfield's ear in 1997?|Mike Tyson
Boxing|3|Which British boxer became undisputed heavyweight champion in 1999?|Lennox Lewis
Boxing|3|Which British boxer was known as "the Gypsy King"?|Tyson Fury
Boxing|3|Which British boxer won Olympic super-heavyweight gold at London 2012?|Anthony Joshua
Boxing|3|Which British boxer won Olympic gold at London 2012 as the first women's flyweight champion?|Nicola Adams
Boxing|3|Which British boxer famously fought Muhammad Ali twice and floored him in 1963?|Henry Cooper
Boxing|3|What are the Queensberry Rules?|The basic code of rules of modern boxing
Boxing|3|Which undefeated American boxer retired with a 50-0 record in 2017?|Floyd Mayweather Jr.
Boxing|3|Which heavyweight retired undefeated at 49-0 in 1956?|Rocky Marciano
Boxing|4|Which boxer was nicknamed "Sugar" and is often called the greatest pound-for-pound boxer?|Sugar Ray Robinson
Boxing|4|Which Panamanian boxer was nicknamed "Hands of Stone"?|Roberto Durán
Boxing|4|Which Filipino boxer won world titles in eight weight divisions?|Manny Pacquiao
Athletics|1|How long is a marathon in kilometres?|42.195 km
Athletics|2|How many miles is a marathon, approximately?|26.2 miles
Athletics|2|How many events are there in a decathlon?|10
Athletics|2|How many events are there in a heptathlon?|Seven
Athletics|2|How many laps of a standard 400m track make up the 1,500 metres, approximately?|3¾ laps
Athletics|2|Which Jamaican sprinter set the 100m world record of 9.58 seconds in 2009?|Usain Bolt
Athletics|2|Who was the first person to run a mile in under four minutes?|Roger Bannister
Athletics|2|Which British athlete won the 5,000m and 10,000m double at both the 2012 and 2016 Olympics?|Mo Farah
Athletics|2|Which British heptathlete won Olympic gold at London 2012?|Jessica Ennis-Hill
Athletics|2|Which British long jumper won Olympic gold on "Super Saturday" in 2012?|Greg Rutherford
Athletics|2|Which American athlete won four gold medals at the 1936 Berlin Olympics?|Jesse Owens
Athletics|2|Which athletics event involves throwing a heavy ball?|Shot put
Athletics|2|Which athletics event uses a pole to clear a high bar?|Pole vault
Athletics|2|Which athletics event involves a hop, a step and a jump?|Triple jump
Athletics|2|In which event did Dick Fosbury introduce a new technique in 1968?|High jump
Athletics|3|Which British athlete has held the triple jump world record since 1995?|Jonathan Edwards
Athletics|3|Which British athlete won the 400m hurdles at the 1968 Olympics?|David Hemery
Athletics|3|Which British athlete won 800m gold at the 2004 Olympics alongside 1500m?|Kelly Holmes
Athletics|3|Which Kenyan runner became the first to run a marathon distance in under two hours, in 2019?|Eliud Kipchoge
Athletics|3|Which British women's marathon runner held the world record from 2003 to 2019?|Paula Radcliffe
Athletics|3|Which American sprinter won nine Olympic gold medals between 1984 and 1996?|Carl Lewis
Athletics|3|Which Czech runner won the 5,000m, 10,000m and marathon at the 1952 Olympics?|Emil Zátopek
Athletics|3|Which Ethiopian runner won the 1960 Olympic marathon running barefoot?|Abebe Bikila
Athletics|3|Which British middle-distance runners had a famous rivalry in the 1980s along with Steve Cram?|Sebastian Coe and Steve Ovett
Athletics|3|What is the name of the four-person relay in which each runs 100m?|4 x 100m relay
Athletics|4|Which British sprinter won the 100m at the 1992 Olympics?|Linford Christie
Athletics|4|Which Scottish sprinter won the 100m at the 1980 Olympics?|Allan Wells
Athletics|4|Which Scottish runner won 400m gold at the 1924 Olympics, as told in Chariots of Fire?|Eric Liddell
Athletics|4|Which British sprinter won 100m gold at the 1924 Olympics, as told in Chariots of Fire?|Harold Abrahams
Cycling|2|What colour jersey is worn by the leader of the Tour de France?|Yellow
Cycling|2|What colour jersey is worn by the leader of the points classification in the Tour de France?|Green
Cycling|2|What design is the King of the Mountains jersey in the Tour de France?|White with red polka dots
Cycling|2|What colour jersey is worn by the best young rider in the Tour de France?|White
Cycling|2|On which famous avenue does the Tour de France traditionally finish?|Champs-Élysées
Cycling|2|What colour is the leader's jersey in the Giro d'Italia?|Pink
Cycling|2|Who was the first British rider to win the Tour de France, in 2012?|Bradley Wiggins
Cycling|2|Which British rider won the Tour de France four times?|Chris Froome
Cycling|3|Which Welsh rider won the 2018 Tour de France?|Geraint Thomas
Cycling|3|Which British track cyclist has won seven Olympic gold medals?|Jason Kenny
Cycling|3|Which British track cyclist won six Olympic golds and was knighted in 2009?|Chris Hoy
Cycling|3|Which British female track cyclist has won five Olympic gold medals, the most of any British woman?|Laura Kenny
Cycling|3|Which Manx sprinter won a record 35 Tour de France stages?|Mark Cavendish
Cycling|3|Which Belgian rider won the Tour de France five times?|Eddy Merckx
Cycling|3|What is the name of the indoor cycling track?|Velodrome
Cycling|4|Which three Grand Tours are there in men's road cycling?|Tour de France, Giro d'Italia and Vuelta a España
Cycling|4|What is the name of the famous cobbled one-day race known as "the Hell of the North"?|Paris-Roubaix
Motorsport|2|What is the name of the famous 24-hour sports car race held in France?|24 Hours of Le Mans
Motorsport|2|What is the name of the famous American oval race held at Indianapolis?|Indianapolis 500
Motorsport|2|Which Grand Prix is held on the streets of a tiny principality on the French Riviera?|Monaco Grand Prix
Motorsport|2|At which circuit is the British Grand Prix held?|Silverstone
Motorsport|2|What colour flag signals the end of a motor race?|Chequered flag
Motorsport|2|What colour flag tells drivers there is danger and no overtaking?|Yellow
Motorsport|2|Which Italian team is known as the Scuderia?|Ferrari
Motorsport|2|What colour are Ferrari's racing cars traditionally?|Red (rosso corsa)
Motorsport|2|Which British driver equalled Michael Schumacher's record of seven F1 world titles?|Lewis Hamilton
Motorsport|3|At which Italian circuit is the Italian Grand Prix held?|Monza
Motorsport|3|At which Belgian circuit is the Belgian Grand Prix held?|Spa-Francorchamps
Motorsport|3|Which Brazilian driver died at Imola in 1994?|Ayrton Senna
Motorsport|3|Which Austrian driver survived a horrific crash at the Nürburgring in 1976?|Niki Lauda
Motorsport|3|Which British driver won the 1976 title, as dramatised in the film Rush?|James Hunt
Motorsport|3|Who is the only driver to win world championships on two and four wheels?|John Surtees
Motorsport|3|What is the name of the motorcycle race held on the Isle of Man?|TT (Tourist Trophy)
Motorsport|3|Which Italian rider won nine Grand Prix motorcycle world titles and is known as "The Doctor"?|Valentino Rossi
Motorsport|3|Which British motorcycle rider won the World Superbike Championship four times in the 1990s and is called "King Carl"?|Carl Fogarty
Motorsport|3|What is the name of the off-road rally that was famously held from Paris to Dakar?|Dakar Rally
Motorsport|4|What was the name of the first Formula One World Championship Grand Prix, held at Silverstone in 1950?|British Grand Prix
Motorsport|4|What does DRS stand for in Formula One?|Drag Reduction System
Motorsport|4|What does the "Triple Crown of Motorsport" consist of?|Monaco Grand Prix, Indianapolis 500 and 24 Hours of Le Mans
Motorsport|4|Who is the only driver to have won the Triple Crown of Motorsport?|Graham Hill
Horse Racing|2|What is the name of the famous steeplechase run at Aintree?|Grand National
Horse Racing|2|Which horse won the Grand National three times in the 1970s?|Red Rum
Horse Racing|2|What is the name of the famous flat race run at Epsom?|The Derby
Horse Racing|2|What is the name of the famous race meeting attended by royalty in June in Berkshire?|Royal Ascot
Horse Racing|2|What is the name of the famous jump-racing festival held in March in Gloucestershire?|Cheltenham Festival
Horse Racing|2|What is the most prestigious race at the Cheltenham Festival?|Cheltenham Gold Cup
Horse Racing|2|What is the name of the famous race in the US run at Churchill Downs?|Kentucky Derby
Horse Racing|2|What is the name of Australia's famous horse race, "the race that stops a nation"?|Melbourne Cup
Horse Racing|3|Which jockey won the 2021 Grand National, becoming the first woman to do so?|Rachael Blackmore
Horse Racing|3|Which jockey won all seven races at Ascot in one day in 1996?|Frankie Dettori
Horse Racing|3|Which jockey was champion jump jockey 20 consecutive times?|Tony McCoy
Horse Racing|3|Which flat jockey won the Derby a record nine times?|Lester Piggott
Horse Racing|3|What is the American Triple Crown made of?|Kentucky Derby, Preakness Stakes and Belmont Stakes
Horse Racing|3|What are the five British Classic races?|2,000 Guineas, 1,000 Guineas, Derby, Oaks and St Leger
Horse Racing|3|Which Classic is the oldest, first run in 1776 in Doncaster?|St Leger
Horse Racing|3|What was the name of the unbeaten horse who won 14 races including the 2012 Champion Stakes?|Frankel
Horse Racing|4|Which horse won the Cheltenham Gold Cup three times in a row in the 1960s?|Arkle
Horse Racing|4|What was the name of the 1981 Grand National winner ridden by cancer survivor Bob Champion?|Aldaniti
Horse Racing|4|What is the name of the famous fence at Aintree named after a horse?|Becher's Brook
American Sports|2|How many players does each team have on the field in American football?|11
American Sports|2|How many points is a touchdown worth in American football?|Six
American Sports|2|How many points is a field goal worth in American football?|Three
American Sports|2|What is the championship game of the NFL called?|Super Bowl
American Sports|2|How many players does each team have on court in basketball?|Five
American Sports|2|How high is a basketball hoop from the floor?|10 feet
American Sports|2|How many points is a shot from beyond the arc worth in basketball?|Three
American Sports|2|What is the championship series of Major League Baseball called?|World Series
American Sports|2|How many players are on a baseball team's fielding side?|Nine
American Sports|2|How many innings are there in a standard baseball game?|Nine
American Sports|2|How many strikes make an out in baseball?|Three
American Sports|2|What is a home run with the bases loaded called?|Grand slam
American Sports|2|What trophy is awarded to the winner of the NHL play-offs?|Stanley Cup
American Sports|2|How many players does each team have on the ice in ice hockey, including the goaltender?|Six
American Sports|2|What is the name of the disc used in ice hockey?|Puck
American Sports|2|Which basketball player was nicknamed "His Airness"?|Michael Jordan
American Sports|2|Which basketball team did Michael Jordan win six championships with?|Chicago Bulls
American Sports|2|What is the name of the trophy awarded to the Super Bowl winner?|Vince Lombardi Trophy
American Sports|3|Which quarterback has won the most Super Bowls, with seven?|Tom Brady
American Sports|3|Which ice hockey player is nicknamed "The Great One"?|Wayne Gretzky
American Sports|3|Which baseball player was nicknamed "the Babe"?|Babe Ruth
American Sports|3|Which baseball player broke the colour barrier in Major League Baseball in 1947?|Jackie Robinson
American Sports|3|What is the name of the Boston Red Sox's famous left-field wall?|Green Monster
American Sports|3|Which famous basketball exhibition team is known for comedic tricks?|Harlem Globetrotters
American Sports|3|Which NBA player was nicknamed "the Black Mamba"?|Kobe Bryant
American Sports|3|Which NBA player is nicknamed "King James"?|LeBron James
American Sports|3|Which basketball player scored 100 points in a single NBA game in 1962?|Wilt Chamberlain
American Sports|3|Who invented basketball in 1891?|James Naismith
American Sports|3|Which NFL team is based in Green Bay, Wisconsin?|Green Bay Packers
American Sports|4|Which baseball team broke the "Curse of the Bambino" by winning the 2004 World Series?|Boston Red Sox
American Sports|4|Which baseball team broke a 108-year championship drought in 2016?|Chicago Cubs
American Sports|4|Which NFL team completed the only perfect season, in 1972?|Miami Dolphins
Other Sports|1|In which sport would you perform a slam dunk?|Basketball
Other Sports|1|In which sport would you use a shuttlecock?|Badminton
Other Sports|1|In which sport is the term "love" used for a score of zero?|Tennis
Other Sports|2|In which sport would you find a "googly"?|Cricket
Other Sports|2|In which sport would you perform a "triple axel"?|Figure skating
Other Sports|2|In which sport would you compete for the Stanley Cup?|Ice hockey
Other Sports|2|In which sport would you find the positions "goal attack" and "wing defence"?|Netball
Other Sports|2|In which sport would you take a "conversion"?|Rugby
Other Sports|2|In which sport would you find a "scrum"?|Rugby
Other Sports|2|In which sport would you find a "stone", "hack" and "house"?|Curling
Other Sports|2|In which sport would you use the terms "en garde" and "touché"?|Fencing
Other Sports|2|What are the three weapons used in Olympic fencing?|Foil, épée and sabre
Other Sports|2|In which sport would you find a "pommel horse"?|Gymnastics
Other Sports|2|In which sport would you perform a "piaffe"?|Dressage
Other Sports|2|In which sport would you "bowl a strike"?|Ten-pin bowling
Other Sports|2|What is the maximum score in ten-pin bowling?|300
Other Sports|2|What is the maximum break in snooker?|147
Other Sports|2|How many red balls are used at the start of a frame of snooker?|15
Other Sports|2|What is the highest-value coloured ball in snooker?|Black
Other Sports|2|How many points is the pink ball worth in snooker?|Six
Other Sports|2|Where is the World Snooker Championship held?|The Crucible Theatre, Sheffield
Other Sports|2|Which snooker player is nicknamed "the Rocket"?|Ronnie O'Sullivan
Other Sports|2|What is the highest score with three darts?|180
Other Sports|2|What is the name of the area you must stand behind when throwing darts?|Oche
Other Sports|2|What number is at the top of a standard dartboard?|20
Other Sports|2|Which darts player is nicknamed "The Power" and won 16 world titles?|Phil Taylor
Other Sports|2|Where is the PDC World Darts Championship held?|Alexandra Palace
Other Sports|2|In which sport is the Ryder Cup contested?|Golf
Other Sports|2|In which sport is the Davis Cup contested?|Tennis
Other Sports|2|In which sport is the Calcutta Cup contested?|Rugby union
Other Sports|2|In which sport is the America's Cup contested?|Sailing
Other Sports|2|In which sport is the Thomas Cup contested?|Badminton
Other Sports|2|In which sport is the Uber Cup contested?|Badminton
Other Sports|2|In which sport is the Walker Cup contested?|Golf (amateur)
Other Sports|2|In which sport is the Stanley Cup contested?|Ice hockey
Other Sports|2|In which sport is the Wightman Cup historically contested?|Tennis (women's)
Other Sports|2|In which sport is the Admiral's Cup contested?|Sailing
Other Sports|2|In which sport is the Sam Maguire Cup contested?|Gaelic football
Other Sports|2|In which sport is the Liam MacCarthy Cup contested?|Hurling
Other Sports|2|In which sport is the Grey Cup contested?|Canadian football
Other Sports|2|In which sport is the Swaythling Cup contested?|Table tennis
Other Sports|2|In which sport is the Camanachd Cup contested?|Shinty
Other Sports|2|In which sport is the Webb Ellis Cup contested?|Rugby union
Other Sports|2|In which sport is the Solheim Cup contested?|Golf (women's)
Other Sports|2|In which sport is the Sudirman Cup contested?|Badminton
Other Sports|2|In which sport is the Vince Lombardi Trophy contested?|American football
Other Sports|2|In which sport is the Larry O'Brien Trophy contested?|Basketball
Other Sports|2|In which sport is the Lonsdale Belt awarded?|Boxing
Other Sports|2|In which sport is the Claret Jug awarded?|Golf
Other Sports|2|In which sport is the Venus Rosewater Dish awarded?|Tennis
Other Sports|2|In which sport is the Ashes contested?|Cricket
Other Sports|2|In which sport is the Bledisloe Cup contested?|Rugby union
Other Sports|2|In which sport is the Doggett's Coat and Badge contested?|Rowing
Other Sports|2|Which annual rowing race is held on the Thames between two universities?|The Boat Race
Other Sports|2|Which British rower won five consecutive Olympic gold medals?|Steve Redgrave
Other Sports|2|Which American swimmer has won 23 Olympic gold medals?|Michael Phelps
Other Sports|2|How many lengths of a 50m pool is a 1500m swim?|30
Other Sports|2|What are the four competitive swimming strokes?|Freestyle, backstroke, breaststroke and butterfly
Other Sports|2|Which British diver won Olympic gold in synchronised diving at Tokyo 2020?|Tom Daley
Other Sports|2|Which British figure skating pair scored perfect sixes for their Boléro routine in 1984?|Torvill and Dean
Other Sports|2|Which British ski jumper finished last at the 1988 Winter Olympics but became famous?|Eddie "the Eagle" Edwards
Other Sports|2|Which country's bobsleigh team at the 1988 Winter Olympics inspired the film Cool Runnings?|Jamaica
Other Sports|2|Which sport combines cross-country skiing and rifle shooting?|Biathlon
Other Sports|2|What is the name of the sliding sport in which competitors go head-first on a sled?|Skeleton
Other Sports|2|What is the name of the sliding sport in which competitors lie feet-first on their backs?|Luge
Other Sports|2|What is the name of the Japanese form of wrestling?|Sumo
Other Sports|2|What colour belt is the highest grade in judo for most practitioners?|Black
Other Sports|2|Which martial art's name means "the way of the empty hand"?|Karate
Other Sports|2|Which martial art's name means "gentle way"?|Judo
Other Sports|2|Which Korean martial art became an Olympic sport in 2000?|Taekwondo
Other Sports|2|Which Brazilian martial art combines dance, acrobatics and music?|Capoeira
Other Sports|2|Which five events make up the modern pentathlon at the 2024 Olympics?|Fencing, swimming, riding, running and shooting
Other Sports|2|Which three disciplines make up a triathlon?|Swimming, cycling and running
Other Sports|3|Which sport, played on horseback, uses a mallet and is called "the sport of kings"?|Polo
Other Sports|3|How many chukkas are there in a standard high-goal polo match?|Six
Other Sports|3|Which sport's players use a stick called a hurley?|Hurling
Other Sports|3|What is the name of the ball used in hurling?|Sliotar
Other Sports|3|Which sport is played with a crosse, a stick with a net?|Lacrosse
Other Sports|3|What is the name of the Basque sport played with a curved basket called a cesta?|Jai alai (pelota)
Other Sports|3|Which sport takes place on a "piste" and uses a "plastron"?|Fencing
Other Sports|3|What is the name for a 360-degree spin in the air in snowboarding?|360 (three-sixty)
Other Sports|3|Which new sports debuted at the Tokyo 2020 Olympics alongside karate?|Skateboarding, surfing and sport climbing
Other Sports|3|Which sport debuted at the Paris 2024 Olympics, involving dance battles?|Breaking (breakdancing)
Other Sports|3|Which sports were added to the programme for the Los Angeles 2028 Olympics, including a bat-and-ball sport?|Cricket, flag football, lacrosse, squash and baseball/softball
Other Sports|3|What is the name of the Olympic motto?|Faster, Higher, Stronger – Together
Other Sports|3|What do the five Olympic rings represent?|The five inhabited continents
Other Sports|3|Who founded the modern Olympic Games?|Pierre de Coubertin
Other Sports|3|Which country has won the most medals at the Summer Olympics overall?|United States
Other Sports|3|Which athlete lit the Olympic cauldron at the 1996 Atlanta Games?|Muhammad Ali
Other Sports|3|Which British athlete was chairman of the London 2012 organising committee?|Sebastian Coe
Other Sports|3|Which gymnast scored the first perfect 10 at the Olympics, in 1976?|Nadia Comăneci
Other Sports|3|Which American gymnast has won the most World Championship medals?|Simone Biles
Other Sports|3|Which sport uses the terms "birdie" and "eagle" besides golf? — skip|-
Other Sports|4|In which sport would you find a "Brodie" — no: in which sport is a "Fosbury flop" used?|High jump
Other Sports|4|In which sport would you perform a "Yurchenko" vault?|Gymnastics
Other Sports|4|In which sport would you see a "Cyr wheel"? — skip|-
""", 4)
for sub, d, q, a in gen:
    if a == "-" or "skip" in q or "— no" in q:
        continue
    b.add(sub, int(d), q, a)

b.write()
