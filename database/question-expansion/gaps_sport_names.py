"""Gap-fill: sporting nicknames, US franchise names, famous venues."""
from qlib import Bank, table

b = Bank("sport_gaps_nicknames_teams_venues.csv", "Sport")

people = table("""
The Greatest|Muhammad Ali|American boxer|1
Iron Mike|Mike Tyson|American boxer|1
The Hitman|Ricky Hatton|British boxer|2
The Dark Destroyer|Nigel Benn|British boxer|2
The Gypsy King|Tyson Fury|British boxer|1
Money|Floyd Mayweather Jr.|American boxer|2
Smokin' Joe|Joe Frazier|American boxer|2
The Brown Bomber|Joe Louis|American boxer|2
The Manassa Mauler|Jack Dempsey|American boxer|4
Hands of Stone|Roberto Durán|Panamanian boxer|3
Marvelous|Marvin Hagler|American boxer|3
The Real Deal|Evander Holyfield|American boxer|3
The Golden Boy|Oscar De La Hoya|American boxer|3
Pac-Man|Manny Pacquiao|Filipino boxer|2
Canelo|Saúl Álvarez|Mexican boxer|2
The Rocket|Ronnie O'Sullivan|snooker player|1
The Nugget|Steve Davis|snooker player|2
The Hurricane|Alex Higgins|snooker player|2
The Whirlwind|Jimmy White|snooker player|2
The Jester from Leicester|Mark Selby|snooker player|2
The Wizard of Wishaw|John Higgins|snooker player|2
The Thunder from Down Under|Neil Robertson|snooker player|2
The Ace in the Pack|Judd Trump|snooker player|3
The Golden Bear|Jack Nicklaus|golfer|2
The Big Easy|Ernie Els|golfer|2
The Great White Shark|Greg Norman|golfer|2
The King|Arnold Palmer|golfer|3
Lefty|Phil Mickelson|golfer|3
The Black Mamba|Kobe Bryant|basketball player|2
King James|LeBron James|basketball player|1
His Airness|Michael Jordan|basketball player|2
Magic|Earvin Johnson|basketball player|2
The Mailman|Karl Malone|basketball player|3
The Great One|Wayne Gretzky|ice hockey player|2
The Sultan of Swat|Babe Ruth|baseball player|3
The Yankee Clipper|Joe DiMaggio|baseball player|3
Broadway Joe|Joe Namath|American football player|3
The Fridge|William Perry|American football player|3
Sweetness|Walter Payton|American football player|3
Lightning Bolt|Usain Bolt|sprinter|1
Flo-Jo|Florence Griffith Joyner|sprinter|2
O Rei (The King)|Pelé|footballer|2
El Pibe de Oro (The Golden Boy)|Diego Maradona|footballer|2
La Pulga (The Flea)|Lionel Messi|footballer|2
Il Fenomeno (The Phenomenon)|Ronaldo|Brazilian footballer|2
The Divine Ponytail|Roberto Baggio|footballer|2
Der Kaiser|Franz Beckenbauer|footballer|2
Der Bomber|Gerd Müller|footballer|3
Gazza|Paul Gascoigne|footballer|1
Psycho|Stuart Pearce|footballer|2
King Kenny|Kenny Dalglish|footballer|2
Crazy Horse|Emlyn Hughes|footballer|3
Chopper|Ron Harris|footballer|3
The Baby-Faced Assassin|Ole Gunnar Solskjær|footballer|2
The Special One|José Mourinho|football manager|1
Beefy|Ian Botham|cricketer|2
Freddie|Andrew Flintoff|cricketer|2
The Don|Donald Bradman|cricketer|2
The Little Master|Sachin Tendulkar|cricketer|2
The Rawalpindi Express|Shoaib Akhtar|cricketer|3
The Professor|Alain Prost|Formula One driver|2
The Iceman|Kimi Räikkönen|Formula One driver|2
Il Leone (The Lion)|Nigel Mansell|Formula One driver|3
The Cannibal|Eddy Merckx|cyclist|2
The Badger|Bernard Hinault|cyclist|3
The Manx Missile|Mark Cavendish|cyclist|2
The King of Clay|Rafael Nadal|tennis player|1
Superbrat|John McEnroe|tennis player|2
Ice Borg|Björn Borg|tennis player|3
Eddie the Eagle|Michael Edwards|ski jumper|2
""", 4)
for nick, who, desc, d in people:
    art = "an" if desc[0] in "AEIOU" else "a"
    b.add("Nicknames", int(d), f"Which {desc} was nicknamed '{nick}'?", who)
    b.add("Nicknames", int(d) + (1 if int(d) < 4 else 0), f"What was the {desc} {who}'s best-known nickname?" if who not in ("Lionel Messi", "LeBron James", "Tyson Fury", "Ronnie O'Sullivan", "Judd Trump", "Neil Robertson", "Mark Selby", "John Higgins", "José Mourinho", "Saúl Álvarez", "Manny Pacquiao", "Usain Bolt", "Rafael Nadal", "Mark Cavendish", "Phil Mickelson") else f"What is the {desc} {who}'s best-known nickname?", nick)

clubs = table("""
Manchester United|The Red Devils|1
Arsenal|The Gunners|1
Tottenham Hotspur|Spurs|1
Everton|The Toffees|1
Newcastle United|The Magpies|1
West Ham United|The Hammers (or The Irons)|1
Aston Villa|The Villans|2
Wolverhampton Wanderers|Wolves|1
Southampton|The Saints|1
Leicester City|The Foxes|1
Crystal Palace|The Eagles|2
Brighton & Hove Albion|The Seagulls|2
Sunderland|The Black Cats|2
Sheffield United|The Blades|2
Sheffield Wednesday|The Owls|2
Norwich City|The Canaries|2
Ipswich Town|The Tractor Boys|2
Watford|The Hornets|2
Stoke City|The Potters|2
West Bromwich Albion|The Baggies|2
Nottingham Forest|The Tricky Trees (Forest)|3
Derby County|The Rams|2
Burnley|The Clarets|3
Fulham|The Cottagers|3
Brentford|The Bees|2
AFC Bournemouth|The Cherries|2
Charlton Athletic|The Addicks|3
Millwall|The Lions|2
Queens Park Rangers|The Hoops (Rs)|3
Plymouth Argyle|The Pilgrims|3
Bristol City|The Robins|3
Hull City|The Tigers|2
Coventry City|The Sky Blues|2
Reading|The Royals|3
Swansea City|The Swans (Jacks)|2
Cardiff City|The Bluebirds|2
Celtic|The Bhoys (The Hoops)|2
Rangers|The Gers|2
Heart of Midlothian|The Jambos|3
Hibernian|The Hibees|3
Juventus|The Old Lady (La Vecchia Signora)|2
Real Madrid|Los Blancos|2
Leeds United|The Whites (The Peacocks)|2
""", 3)
for club, nick, d in clubs:
    b.add("Nicknames", int(d), f"Which football club is nicknamed '{nick.split(' (')[0]}'?" if nick.split(" (")[0] not in ("Wolves", "Spurs", "The Lions", "The Eagles", "The Robins", "The Royals", "The Tigers", "The Saints", "The Rams") else f"Which English football club is nicknamed '{nick.split(' (')[0]}'?", club)
    b.add("Nicknames", int(d), f"What is the nickname of {club}?" if club not in ("Wolverhampton Wanderers", "Tottenham Hotspur") else f"By what short nickname is {club} known?", nick)

teams = table("""
New Zealand men's rugby union team|The All Blacks|1
South Africa men's rugby union team|The Springboks|1
Australia men's rugby union team|The Wallabies|1
Argentina men's rugby union team|Los Pumas|2
Japan men's rugby union team|The Brave Blossoms|3
British and Irish touring rugby team|The Lions|1
England men's football team|The Three Lions|1
England women's football team|The Lionesses|1
Australia women's football team|The Matildas|2
Australia men's football team|The Socceroos|2
Netherlands football team|Oranje|2
Italy football team|The Azzurri|2
Brazil football team|A Seleção|2
Nigeria men's football team|The Super Eagles|2
Cameroon men's football team|The Indomitable Lions|3
Ghana men's football team|The Black Stars|3
New Zealand men's cricket team|The Black Caps|2
Scotland football supporters|The Tartan Army|2
""", 3)
for team, nick, d in teams:
    b.add("Nicknames", int(d), f"Which team or group is known as '{nick}'?", team.replace("team", "team").capitalize() if team[0].islower() else team)
    b.add("Nicknames", int(d), f"What is the nickname of the {team}?", nick)

us_nick = table("""
The Purple People Eaters|The Minnesota Vikings' defensive line of the 1960s and 70s|3
The Steel Curtain|The Pittsburgh Steelers' defence of the 1970s|3
The Legion of Boom|The Seattle Seahawks' defensive backfield of the 2010s|3
The Fearsome Foursome|The Los Angeles Rams' defensive line of the 1960s|4
America's Team|The Dallas Cowboys|2
The Bronx Bombers|The New York Yankees|2
Murderers' Row|The New York Yankees' 1927 batting line-up|3
The Big Red Machine|The Cincinnati Reds of the 1970s|3
Showtime|The Los Angeles Lakers of the 1980s|3
The Bad Boys|The Detroit Pistons of the late 1980s|3
The Miracle on Ice|The USA ice hockey team's 1980 Olympic win over the Soviet Union|2
""", 3)
for nick, who, d in us_nick:
    b.add("US Sport", int(d), f"In US sport, who or what was known as '{nick}'?", who)

def league(sub, label, rows):
    places = {}
    for place, name in rows:
        places.setdefault(place, []).append(name)
    for place, name in rows:
        full = f"{place} {name}"
        b.add(sub, 2, f"In which city or state are the {label}'s {name} based?", place)
        if len(places[place]) == 1:
            b.add(sub, 2 if place in ("Miami", "Dallas", "Chicago", "Boston", "New England", "Green Bay", "San Francisco", "Pittsburgh") else 3,
                  f"What is the name of {place}'s {label} team?", full)

nfl = [r.split("|") for r in """Arizona|Cardinals
Atlanta|Falcons
Baltimore|Ravens
Buffalo|Bills
Carolina|Panthers
Chicago|Bears
Cincinnati|Bengals
Cleveland|Browns
Dallas|Cowboys
Denver|Broncos
Detroit|Lions
Green Bay|Packers
Houston|Texans
Indianapolis|Colts
Jacksonville|Jaguars
Kansas City|Chiefs
Las Vegas|Raiders
Los Angeles|Chargers
Los Angeles|Rams
Miami|Dolphins
Minnesota|Vikings
New England|Patriots
New Orleans|Saints
New York|Giants
New York|Jets
Philadelphia|Eagles
Pittsburgh|Steelers
San Francisco|49ers
Seattle|Seahawks
Tampa Bay|Buccaneers
Tennessee|Titans
Washington|Commanders""".splitlines()]
nba = [r.split("|") for r in """Atlanta|Hawks
Boston|Celtics
Brooklyn|Nets
Charlotte|Hornets
Chicago|Bulls
Cleveland|Cavaliers
Dallas|Mavericks
Denver|Nuggets
Detroit|Pistons
Golden State|Warriors
Houston|Rockets
Indiana|Pacers
Los Angeles|Clippers
Los Angeles|Lakers
Memphis|Grizzlies
Miami|Heat
Milwaukee|Bucks
Minnesota|Timberwolves
New Orleans|Pelicans
New York|Knicks
Oklahoma City|Thunder
Orlando|Magic
Philadelphia|76ers
Phoenix|Suns
Portland|Trail Blazers
Sacramento|Kings
San Antonio|Spurs
Toronto|Raptors
Utah|Jazz
Washington|Wizards""".splitlines()]
mlb = [r.split("|") for r in """Arizona|Diamondbacks
Atlanta|Braves
Baltimore|Orioles
Boston|Red Sox
Chicago|Cubs
Chicago|White Sox
Cincinnati|Reds
Cleveland|Guardians
Colorado|Rockies
Detroit|Tigers
Houston|Astros
Kansas City|Royals
Los Angeles|Angels
Los Angeles|Dodgers
Miami|Marlins
Milwaukee|Brewers
Minnesota|Twins
New York|Mets
New York|Yankees
Philadelphia|Phillies
Pittsburgh|Pirates
San Diego|Padres
San Francisco|Giants
Seattle|Mariners
St. Louis|Cardinals
Tampa Bay|Rays
Texas|Rangers
Toronto|Blue Jays
Washington|Nationals""".splitlines()]
nhl = [r.split("|") for r in """Anaheim|Ducks
Boston|Bruins
Buffalo|Sabres
Calgary|Flames
Carolina|Hurricanes
Chicago|Blackhawks
Colorado|Avalanche
Columbus|Blue Jackets
Dallas|Stars
Detroit|Red Wings
Edmonton|Oilers
Florida|Panthers
Los Angeles|Kings
Minnesota|Wild
Montreal|Canadiens
Nashville|Predators
New Jersey|Devils
New York|Islanders
New York|Rangers
Ottawa|Senators
Philadelphia|Flyers
Pittsburgh|Penguins
San Jose|Sharks
Seattle|Kraken
St. Louis|Blues
Tampa Bay|Lightning
Toronto|Maple Leafs
Vancouver|Canucks
Vegas|Golden Knights
Washington|Capitals
Winnipeg|Jets""".splitlines()]
league("NFL Teams", "NFL", nfl)
league("NBA Teams", "NBA", nba)
league("MLB Teams", "MLB", mlb)
league("NHL Teams", "NHL", nhl)

venues = table("""
Old Trafford|Manchester United|Manchester|football club|2
Anfield|Liverpool|Liverpool|football club|1
Emirates Stadium|Arsenal|London|football club|1
Stamford Bridge|Chelsea|London|football club|1
St James' Park|Newcastle United|Newcastle upon Tyne|football club|1
Villa Park|Aston Villa|Birmingham|football club|1
Etihad Stadium|Manchester City|Manchester|football club|1
Molineux|Wolverhampton Wanderers|Wolverhampton|football club|2
Elland Road|Leeds United|Leeds|football club|2
Hillsborough|Sheffield Wednesday|Sheffield|football club|2
Bramall Lane|Sheffield United|Sheffield|football club|2
City Ground|Nottingham Forest|Nottingham|football club|2
Carrow Road|Norwich City|Norwich|football club|2
Portman Road|Ipswich Town|Ipswich|football club|2
Selhurst Park|Crystal Palace|London|football club|2
Craven Cottage|Fulham|London|football club|2
Turf Moor|Burnley|Burnley|football club|3
Ewood Park|Blackburn Rovers|Blackburn|football club|3
The Hawthorns|West Bromwich Albion|West Bromwich|football club|3
Vicarage Road|Watford|Watford|football club|3
Stadium of Light|Sunderland|Sunderland|football club|2
Riverside Stadium|Middlesbrough|Middlesbrough|football club|3
Celtic Park|Celtic|Glasgow|football club|2
Ibrox Stadium|Rangers|Glasgow|football club|2
Camp Nou|Barcelona|Barcelona|football club|1
Santiago Bernabéu|Real Madrid|Madrid|football club|1
Allianz Arena|Bayern Munich|Munich|football club|2
Signal Iduna Park (Westfalenstadion)|Borussia Dortmund|Dortmund|football club|2
Parc des Princes|Paris Saint-Germain|Paris|football club|2
Lambeau Field|Green Bay Packers|Green Bay|NFL team|3
Fenway Park|Boston Red Sox|Boston|baseball team|2
Wrigley Field|Chicago Cubs|Chicago|baseball team|2
Yankee Stadium|New York Yankees|New York City|baseball team|1
""", 5)
for v, team, city, kind, d in venues:
    vn = v.split(" (")[0]
    b.add("Venues", int(d), f"Which {kind} plays its home games at {vn}?", team)
    b.add("Venues", int(d), f"What is the name of {team}'s home ground?" if kind == "football club" else f"What is the name of the {team}' home stadium?" if team.endswith("s") else f"What is the name of {team}'s home stadium?", v)

events = table("""
Twickenham Stadium|England's national rugby union team|London|2
Murrayfield|Scotland's national rugby union team|Edinburgh|2
Principality Stadium (Millennium Stadium)|Wales's national rugby union team|Cardiff|2
Aviva Stadium (Lansdowne Road)|Ireland's national rugby and football teams|Dublin|2
Croke Park|Gaelic games (GAA) finals|Dublin|2
Hampden Park|Scotland's national football team|Glasgow|2
Lord's|"The Home of Cricket" and the MCC|London|1
The Oval|Surrey County Cricket Club|London|2
Headingley|Yorkshire County Cricket Club|Leeds|2
Edgbaston|Warwickshire County Cricket Club|Birmingham|2
Trent Bridge|Nottinghamshire County Cricket Club|Nottingham|2
Melbourne Cricket Ground (MCG)|Australia's largest stadium and the Boxing Day Test|Melbourne|2
Eden Gardens|India's largest cricket ground for many decades|Kolkata|3
Roland Garros|The French Open tennis championships|Paris|2
Flushing Meadows (USTA Billie Jean King National Tennis Center)|The US Open tennis championships|New York City|2
Melbourne Park|The Australian Open tennis championships|Melbourne|2
The All England Club|The Wimbledon Championships|London|1
Augusta National Golf Club|The Masters golf tournament|Augusta, Georgia|1
St Andrews (Old Course)|"The Home of Golf"|St Andrews, Fife|2
Silverstone|The British Grand Prix|Northamptonshire|1
Monza|The Italian Grand Prix|Monza, near Milan|2
Spa-Francorchamps|The Belgian Grand Prix|Stavelot, Belgium|3
Circuit de Monaco|The Monaco Grand Prix|Monte Carlo|1
Indianapolis Motor Speedway|The Indianapolis 500|Indianapolis|2
Circuit de la Sarthe|The 24 Hours of Le Mans|Le Mans|2
Aintree|The Grand National|Liverpool|1
Epsom Downs|The Derby|Epsom, Surrey|2
Cheltenham Racecourse|The Cheltenham Gold Cup|Cheltenham|1
Ascot Racecourse|Royal Ascot|Ascot, Berkshire|1
Crucible Theatre|The World Snooker Championship|Sheffield|1
Alexandra Palace|The PDC World Darts Championship|London|1
Lakeside Country Club|The BDO (later WDF) World Darts Championship|Frimley Green, Surrey|3
Madison Square Garden|The New York Knicks and Rangers, and famous boxing nights|New York City|2
Rose Bowl|The annual Rose Bowl college football game|Pasadena, California|3
Henley-on-Thames|Henley Royal Regatta|Henley-on-Thames, Oxfordshire|2
Maracanã|Brazil's most famous football stadium, host of two World Cup finals|Rio de Janeiro|2
Estadio Azteca|Two World Cup finals (1970 and 1986)|Mexico City|2
Wembley Stadium|England's national football team and the FA Cup final|London|1
""", 4)
for v, what, city, d in events:
    vn = v.split(" (")[0]
    special = {"Maracanã": "Which Rio de Janeiro stadium hosted the 1950 and 2014 World Cup finals?",
               "Estadio Azteca": "Which stadium hosted the 1970 and 1986 World Cup finals?",
               "Melbourne Cricket Ground (MCG)": "Which cricket ground traditionally hosts Australia's Boxing Day Test?",
               "Eden Gardens": "What is the name of the famous cricket ground in Kolkata?",
               "Madison Square Garden": "Which New York arena is home to the Knicks and the Rangers?",
               "Lord's": "Which London cricket ground is known as \"the Home of Cricket\"?",
               "St Andrews (Old Course)": "Which Scottish course is known as \"the Home of Golf\"?"}
    if vn in special or v in special:
        q = special.get(v, special.get(vn))
    elif what.startswith("The "):
        q = f"At which venue is {what[0].lower() + what[1:]} held?"
    else:
        q = f"Which venue is home to {what}?"
    b.add("Venues", int(d), q, v)
    the = "the " if vn in ("Rose Bowl", "Indianapolis Motor Speedway", "Melbourne Cricket Ground", "Crucible Theatre", "Circuit de la Sarthe", "Circuit de Monaco", "Estadio Azteca", "All England Club", "Maracanã") else ""
    vn = vn.replace("The All England Club", "the All England Club")
    b.add("Venues", int(d), f"In which city or area is {the}{vn}?", city)
b.write()
