from qlib import Bank, table

b = Bank("music_expansion.csv", "Music")

songs = table("""
Bohemian Rhapsody|Queen|1975|1
Hey Jude|The Beatles|1968|1
Like a Rolling Stone|Bob Dylan|1965|2
Imagine|John Lennon|1971|1
Billie Jean|Michael Jackson|1983|1
Smells Like Teen Spirit|Nirvana|1991|1
Hotel California|Eagles|1977|1
Purple Rain|Prince|1984|1
Like a Prayer|Madonna|1989|1
Wonderwall|Oasis|1995|1
Born to Run|Bruce Springsteen|1975|2
Respect|Aretha Franklin|1967|1
Dancing Queen|ABBA|1976|1
Waterloo|ABBA|1974|1
Heroes|David Bowie|1977|2
Space Oddity|David Bowie|1969|1
Life on Mars?|David Bowie|1973|2
Starman|David Bowie|1972|2
(I Can't Get No) Satisfaction|The Rolling Stones|1965|1
Paint It Black|The Rolling Stones|1966|2
Good Vibrations|The Beach Boys|1966|1
Wouldn't It Be Nice|The Beach Boys|1966|2
My Generation|The Who|1965|2
Pinball Wizard|The Who|1969|2
Light My Fire|The Doors|1967|2
Riders on the Storm|The Doors|1971|3
Purple Haze|Jimi Hendrix|1967|2
Whole Lotta Love|Led Zeppelin|1969|2
Paranoid|Black Sabbath|1970|2
Smoke on the Water|Deep Purple|1973|2
Layla|Derek and the Dominos|1970|3
Another Brick in the Wall (Part 2)|Pink Floyd|1979|1
Money|Pink Floyd|1973|3
Born in the U.S.A.|Bruce Springsteen|1984|1
Dancing in the Dark|Bruce Springsteen|1984|2
Sweet Child o' Mine|Guns N' Roses|1988|1
Welcome to the Jungle|Guns N' Roses|1987|2
November Rain|Guns N' Roses|1992|2
Livin' on a Prayer|Bon Jovi|1986|1
It's My Life|Bon Jovi|2000|2
You Give Love a Bad Name|Bon Jovi|1986|2
Back in Black|AC/DC|1980|2
Highway to Hell|AC/DC|1979|2
Thunderstruck|AC/DC|1990|2
Enter Sandman|Metallica|1991|2
Nothing Else Matters|Metallica|1992|2
Jump|Van Halen|1984|2
Don't Stop Believin'|Journey|1981|1
Eye of the Tiger|Survivor|1982|1
Africa|Toto|1982|1
Take On Me|a-ha|1985|1
Don't You (Forget About Me)|Simple Minds|1985|2
Every Breath You Take|The Police|1983|1
Roxanne|The Police|1978|2
Message in a Bottle|The Police|1979|2
With or Without You|U2|1987|1
One|U2|1992|2
Sunday Bloody Sunday|U2|1983|2
Beautiful Day|U2|2000|2
I Still Haven't Found What I'm Looking For|U2|1987|2
Where the Streets Have No Name|U2|1987|2
Under Pressure|Queen and David Bowie|1981|2
We Will Rock You|Queen|1977|1
We Are the Champions|Queen|1977|1
Don't Stop Me Now|Queen|1979|1
Another One Bites the Dust|Queen|1980|1
Radio Ga Ga|Queen|1984|2
Killer Queen|Queen|1974|2
I Want to Break Free|Queen|1984|2
Somebody to Love|Queen|1976|2
Thriller|Michael Jackson|1983|1
Beat It|Michael Jackson|1983|1
Bad|Michael Jackson|1987|1
Smooth Criminal|Michael Jackson|1988|1
Man in the Mirror|Michael Jackson|1988|2
Black or White|Michael Jackson|1991|2
Don't Stop 'Til You Get Enough|Michael Jackson|1979|2
Rock with You|Michael Jackson|1979|2
Material Girl|Madonna|1985|1
Vogue|Madonna|1990|1
Holiday|Madonna|1983|2
Into the Groove|Madonna|1985|2
La Isla Bonita|Madonna|1987|2
Hung Up|Madonna|2005|2
Papa Don't Preach|Madonna|1986|2
When Doves Cry|Prince|1984|2
Kiss|Prince|1986|2
1999|Prince|1982|2
Little Red Corvette|Prince|1983|3
Girls Just Want to Have Fun|Cyndi Lauper|1983|1
Time After Time|Cyndi Lauper|1984|2
What's Love Got to Do with It|Tina Turner|1984|2
The Best|Tina Turner|1989|1
Private Dancer|Tina Turner|1984|3
Total Eclipse of the Heart|Bonnie Tyler|1983|1
I Wanna Dance with Somebody (Who Loves Me)|Whitney Houston|1987|1
Greatest Love of All|Whitney Houston|1986|2
How Will I Know|Whitney Houston|1985|2
Wake Me Up Before You Go-Go|Wham!|1984|1
Last Christmas|Wham!|1984|1
Club Tropicana|Wham!|1983|2
Careless Whisper|George Michael|1984|1
Faith|George Michael|1987|1
Freedom! '90|George Michael|1990|2
Tainted Love|Soft Cell|1981|2
Don't You Want Me|The Human League|1981|2
Relax|Frankie Goes to Hollywood|1983|2
Two Tribes|Frankie Goes to Hollywood|1984|2
Karma Chameleon|Culture Club|1983|1
Do You Really Want to Hurt Me|Culture Club|1982|2
True|Spandau Ballet|1983|2
Gold|Spandau Ballet|1983|2
Rio|Duran Duran|1982|2
Hungry Like the Wolf|Duran Duran|1982|2
Ordinary World|Duran Duran|1992|3
Everybody Wants to Rule the World|Tears for Fears|1985|2
Shout|Tears for Fears|1984|2
Mad World|Tears for Fears|1982|2
Just Can't Get Enough|Depeche Mode|1981|2
Enjoy the Silence|Depeche Mode|1990|2
Personal Jesus|Depeche Mode|1989|2
Blue Monday|New Order|1983|2
Love Will Tear Us Apart|Joy Division|1980|2
This Charming Man|The Smiths|1983|2
Just Like Heaven|The Cure|1987|2
Friday I'm in Love|The Cure|1992|2
Boys Don't Cry|The Cure|1979|2
Come On Eileen|Dexys Midnight Runners|1982|1
Our House|Madness|1982|1
Baggy Trousers|Madness|1980|2
Ghost Town|The Specials|1981|2
Town Called Malice|The Jam|1982|2
Going Underground|The Jam|1980|2
London Calling|The Clash|1979|1
Should I Stay or Should I Go|The Clash|1982|1
Rock the Casbah|The Clash|1982|2
Anarchy in the U.K.|Sex Pistols|1976|2
God Save the Queen|Sex Pistols|1977|2
Blitzkrieg Bop|Ramones|1976|2
Heart of Glass|Blondie|1979|1
Call Me|Blondie|1980|2
Atomic|Blondie|1980|2
Psycho Killer|Talking Heads|1977|2
Once in a Lifetime|Talking Heads|1981|2
Video Killed the Radio Star|The Buggles|1979|1
Wuthering Heights|Kate Bush|1978|1
Running Up That Hill|Kate Bush|1985|1
Babooshka|Kate Bush|1980|2
Sweet Dreams (Are Made of This)|Eurythmics|1983|1
There Must Be an Angel (Playing with My Heart)|Eurythmics|1985|2
Rebel Yell|Billy Idol|1984|2
White Wedding|Billy Idol|1982|2
Uptown Girl|Billy Joel|1983|1
Piano Man|Billy Joel|1973|1
We Didn't Start the Fire|Billy Joel|1989|2
Your Song|Elton John|1970|1
Rocket Man|Elton John|1972|1
Tiny Dancer|Elton John|1972|2
I'm Still Standing|Elton John|1983|1
Crocodile Rock|Elton John|1972|2
Goodbye Yellow Brick Road|Elton John|1973|2
Don't Go Breaking My Heart|Elton John and Kiki Dee|1976|2
Sailing|Rod Stewart|1975|2
Maggie May|Rod Stewart|1971|2
Da Ya Think I'm Sexy?|Rod Stewart|1978|2
Layla (Unplugged)|Eric Clapton|1992|3
Tears in Heaven|Eric Clapton|1992|2
In the Air Tonight|Phil Collins|1981|1
Against All Odds (Take a Look at Me Now)|Phil Collins|1984|2
Another Day in Paradise|Phil Collins|1989|2
Sledgehammer|Peter Gabriel|1986|2
Invisible Touch|Genesis|1986|2
Money for Nothing|Dire Straits|1985|1
Sultans of Swing|Dire Straits|1978|2
Walk of Life|Dire Straits|1985|2
Brothers in Arms|Dire Straits|1985|3
Fast Car|Tracy Chapman|1988|2
Don't Worry, Be Happy|Bobby McFerrin|1988|2
Never Gonna Give You Up|Rick Astley|1987|1
I Should Be So Lucky|Kylie Minogue|1988|2
Can't Get You Out of My Head|Kylie Minogue|2001|1
Spinning Around|Kylie Minogue|2000|2
Especially for You|Kylie Minogue and Jason Donovan|1988|2
Nothing Compares 2 U|Sinéad O'Connor|1990|2
Vision of Love|Mariah Carey|1990|3
Hero|Mariah Carey|1993|2
All I Want for Christmas Is You|Mariah Carey|1994|1
Fantasy|Mariah Carey|1995|3
My Heart Will Go On|Celine Dion|1997|1
I Will Always Love You (1992 version)|Whitney Houston|1992|1
Vogue (Dick Tracy era single)|Madonna|1990|4
Losing My Religion|R.E.M.|1991|1
Everybody Hurts|R.E.M.|1993|2
Man on the Moon|R.E.M.|1992|2
Creep|Radiohead|1992|1
Karma Police|Radiohead|1997|2
Paranoid Android|Radiohead|1997|2
No Surprises|Radiohead|1998|2
Song 2|Blur|1997|1
Parklife|Blur|1994|2
Girls & Boys|Blur|1994|2
Country House|Blur|1995|2
Don't Look Back in Anger|Oasis|1996|1
Live Forever|Oasis|1994|2
Supersonic|Oasis|1994|2
Common People|Pulp|1995|1
Disco 2000|Pulp|1995|2
Bitter Sweet Symphony|The Verve|1997|1
The Drugs Don't Work|The Verve|1997|2
Alright|Supergrass|1995|2
Tubthumping|Chumbawamba|1997|1
Wannabe|Spice Girls|1996|1
Say You'll Be There|Spice Girls|1996|2
2 Become 1|Spice Girls|1996|2
Spice Up Your Life|Spice Girls|1997|2
Viva Forever|Spice Girls|1998|2
...Baby One More Time|Britney Spears|1998|1
Oops!... I Did It Again|Britney Spears|2000|1
Toxic|Britney Spears|2004|1
Womanizer|Britney Spears|2008|2
Genie in a Bottle|Christina Aguilera|1999|2
Beautiful|Christina Aguilera|2002|2
I Want It That Way|Backstreet Boys|1999|1
Everybody (Backstreet's Back)|Backstreet Boys|1997|2
Bye Bye Bye|NSYNC|2000|2
Angels|Robbie Williams|1997|1
Let Me Entertain You|Robbie Williams|1998|2
Rock DJ|Robbie Williams|2000|2
Feel|Robbie Williams|2002|2
Back for Good|Take That|1995|1
Pray|Take That|1993|2
Patience|Take That|2006|2
Shine|Take That|2007|2
Never Forget|Take That|1995|2
Zombie|The Cranberries|1994|1
Linger|The Cranberries|1993|2
Torn|Natalie Imbruglia|1997|1
Ironic|Alanis Morissette|1996|1
You Oughta Know|Alanis Morissette|1995|2
No Scrubs|TLC|1999|2
Waterfalls|TLC|1995|2
Say My Name|Destiny's Child|1999|2
Survivor|Destiny's Child|2001|2
Crazy in Love|Beyoncé|2003|1
Single Ladies (Put a Ring on It)|Beyoncé|2008|1
Halo|Beyoncé|2009|2
Irreplaceable|Beyoncé|2006|2
Umbrella|Rihanna|2007|1
Diamonds|Rihanna|2012|2
We Found Love|Rihanna|2011|2
Only Girl (In the World)|Rihanna|2010|2
Work|Rihanna|2016|2
Hips Don't Lie|Shakira|2006|1
Whenever, Wherever|Shakira|2001|2
Waka Waka (This Time for Africa)|Shakira|2010|2
Lose Yourself|Eminem|2002|1
The Real Slim Shady|Eminem|2000|1
Stan|Eminem|2000|2
Without Me|Eminem|2002|2
In da Club|50 Cent|2003|2
Hey Ya!|Outkast|2003|1
Ms. Jackson|Outkast|2000|2
Gold Digger|Kanye West|2005|2
Stronger|Kanye West|2007|2
Empire State of Mind|Jay-Z and Alicia Keys|2009|1
99 Problems|Jay-Z|2004|2
Fallin'|Alicia Keys|2001|2
No One|Alicia Keys|2007|2
Yeah!|Usher|2004|2
Crazy|Gnarls Barkley|2006|1
Seven Nation Army|The White Stripes|2003|1
Mr. Brightside|The Killers|2004|1
Somebody Told Me|The Killers|2004|2
Human|The Killers|2008|2
Take Me Out|Franz Ferdinand|2004|2
I Bet You Look Good on the Dancefloor|Arctic Monkeys|2005|1
Do I Wanna Know?|Arctic Monkeys|2013|2
Last Nite|The Strokes|2001|2
Use Somebody|Kings of Leon|2008|2
Sex on Fire|Kings of Leon|2008|1
Yellow|Coldplay|2000|1
Clocks|Coldplay|2003|1
Fix You|Coldplay|2005|1
Viva la Vida|Coldplay|2008|1
Paradise|Coldplay|2011|2
The Scientist|Coldplay|2002|2
Chasing Cars|Snow Patrol|2006|1
Run|Snow Patrol|2004|2
Somewhere Only We Know|Keane|2004|2
Everybody's Changing|Keane|2004|3
Boulevard of Broken Dreams|Green Day|2004|1
American Idiot|Green Day|2004|2
Basket Case|Green Day|1994|2
Good Riddance (Time of Your Life)|Green Day|1997|2
In the End|Linkin Park|2001|1
Numb|Linkin Park|2003|2
Californication|Red Hot Chili Peppers|2000|2
Under the Bridge|Red Hot Chili Peppers|1992|1
Scar Tissue|Red Hot Chili Peppers|1999|2
Otherside|Red Hot Chili Peppers|2000|3
Black Hole Sun|Soundgarden|1994|2
Everlong|Foo Fighters|1997|2
Learn to Fly|Foo Fighters|1999|2
The Pretender|Foo Fighters|2007|2
Best of You|Foo Fighters|2005|2
Plug In Baby|Muse|2001|3
Supermassive Black Hole|Muse|2006|2
Uprising|Muse|2009|2
Feel Good Inc.|Gorillaz|2005|1
Clint Eastwood|Gorillaz|2001|2
Rehab|Amy Winehouse|2006|1
Back to Black|Amy Winehouse|2007|1
Valerie|Mark Ronson featuring Amy Winehouse|2007|2
Rolling in the Deep|Adele|2010|1
Someone Like You|Adele|2011|1
Hello|Adele|2015|1
Skyfall|Adele|2012|1
Chasing Pavements|Adele|2008|2
Set Fire to the Rain|Adele|2011|2
Easy on Me|Adele|2021|2
Shake It Off|Taylor Swift|2014|1
Blank Space|Taylor Swift|2014|1
Love Story|Taylor Swift|2008|1
You Belong with Me|Taylor Swift|2009|2
Anti-Hero|Taylor Swift|2022|2
Bad Blood|Taylor Swift|2015|2
We Are Never Ever Getting Back Together|Taylor Swift|2012|2
Cruel Summer|Taylor Swift|2023|2
Bad Romance|Lady Gaga|2009|1
Poker Face|Lady Gaga|2008|1
Just Dance|Lady Gaga|2008|2
Born This Way|Lady Gaga|2011|2
Shallow|Lady Gaga and Bradley Cooper|2018|1
Firework|Katy Perry|2010|1
Roar|Katy Perry|2013|1
I Kissed a Girl|Katy Perry|2008|1
California Gurls|Katy Perry|2010|2
Teenage Dream|Katy Perry|2010|2
Dark Horse|Katy Perry|2013|2
Shape of You|Ed Sheeran|2017|1
Thinking Out Loud|Ed Sheeran|2014|1
Perfect|Ed Sheeran|2017|1
The A Team|Ed Sheeran|2011|2
Castle on the Hill|Ed Sheeran|2017|2
Bad Habits|Ed Sheeran|2021|2
Photograph|Ed Sheeran|2015|2
Sing|Ed Sheeran|2014|2
Uptown Funk|Mark Ronson featuring Bruno Mars|2014|1
Just the Way You Are|Bruno Mars|2010|1
Grenade|Bruno Mars|2010|2
Locked Out of Heaven|Bruno Mars|2012|2
When I Was Your Man|Bruno Mars|2013|2
24K Magic|Bruno Mars|2016|2
Rolling Stone-era Happy|Pharrell Williams|2013|4
Happy|Pharrell Williams|2013|1
Get Lucky|Daft Punk featuring Pharrell Williams|2013|1
One More Time|Daft Punk|2000|2
Around the World|Daft Punk|1997|2
Blurred Lines|Robin Thicke|2013|2
Royals|Lorde|2013|1
Green Light|Lorde|2017|2
Rolling Stone Someone You Loved|Lewis Capaldi|2019|4
Someone You Loved|Lewis Capaldi|2019|1
Before You Go|Lewis Capaldi|2019|2
Blinding Lights|The Weeknd|2019|1
Can't Feel My Face|The Weeknd|2015|2
Starboy|The Weeknd featuring Daft Punk|2016|2
Save Your Tears|The Weeknd|2020|2
Levitating|Dua Lipa|2020|1
New Rules|Dua Lipa|2017|1
Don't Start Now|Dua Lipa|2019|1
Physical|Dua Lipa|2020|2
One Kiss|Calvin Harris and Dua Lipa|2018|2
Bad Guy|Billie Eilish|2019|1
Happier Than Ever|Billie Eilish|2021|2
What Was I Made For?|Billie Eilish|2023|2
Watermelon Sugar|Harry Styles|2019|1
As It Was|Harry Styles|2022|1
Sign of the Times|Harry Styles|2017|2
Adore You|Harry Styles|2019|2
Drivers License|Olivia Rodrigo|2021|1
Good 4 U|Olivia Rodrigo|2021|1
Vampire|Olivia Rodrigo|2023|2
Flowers|Miley Cyrus|2023|1
Wrecking Ball|Miley Cyrus|2013|1
Party in the U.S.A.|Miley Cyrus|2009|2
Old Town Road|Lil Nas X|2019|1
Montero (Call Me by Your Name)|Lil Nas X|2021|2
Despacito|Luis Fonsi featuring Daddy Yankee|2017|1
Gangnam Style|PSY|2012|1
Dynamite|BTS|2020|1
Butter|BTS|2021|2
Rolling Stone Thank U, Next|Ariana Grande|2018|4
Thank U, Next|Ariana Grande|2018|1
7 Rings|Ariana Grande|2019|2
Problem|Ariana Grande|2014|2
No Tears Left to Cry|Ariana Grande|2018|2
Sorry|Justin Bieber|2015|2
Baby|Justin Bieber|2010|1
Love Yourself|Justin Bieber|2015|2
Peaches|Justin Bieber|2021|2
Hotline Bling|Drake|2015|1
God's Plan|Drake|2018|1
One Dance|Drake|2016|1
Humble.|Kendrick Lamar|2017|2
Alright (2015)|Kendrick Lamar|2015|3
Not Like Us|Kendrick Lamar|2024|2
Sicko Mode|Travis Scott|2018|2
Stay|The Kid Laroi and Justin Bieber|2021|2
Levitating (DaBaby remix)|Dua Lipa|2020|4
Heat Waves|Glass Animals|2021|2
Riptide|Vance Joy|2013|2
Pumped Up Kicks|Foster the People|2011|2
Somebody That I Used to Know|Gotye|2012|1
We Are Young|Fun.|2012|2
Radioactive|Imagine Dragons|2013|1
Believer|Imagine Dragons|2017|1
Thunder|Imagine Dragons|2017|2
Demons|Imagine Dragons|2013|2
Counting Stars|OneRepublic|2013|1
Apologize|OneRepublic (with Timbaland)|2007|2
Viva la Vida (single)|Coldplay|2008|4
Hey, Soul Sister|Train|2010|2
Drops of Jupiter|Train|2001|2
Rolling Stone Moves Like Jagger|Maroon 5|2011|4
Moves like Jagger|Maroon 5 featuring Christina Aguilera|2011|1
This Love|Maroon 5|2004|2
She Will Be Loved|Maroon 5|2004|2
Sugar|Maroon 5|2015|2
Rolling Stone Shut Up and Dance|Walk the Moon|2014|4
Shut Up and Dance|Walk the Moon|2014|2
Pompeii|Bastille|2013|1
Rather Be|Clean Bandit featuring Jess Glynne|2014|2
Wake Me Up|Avicii|2013|1
Levels|Avicii|2011|2
Titanium|David Guetta featuring Sia|2011|1
Chandelier|Sia|2014|1
Cheap Thrills|Sia|2016|2
Lean On|Major Lazer and DJ Snake|2015|2
Closer|The Chainsmokers featuring Halsey|2016|1
Summer|Calvin Harris|2014|2
Feel So Close|Calvin Harris|2011|2
This Is What You Came For|Calvin Harris featuring Rihanna|2016|2
Wings|Little Mix|2012|2
Shout Out to My Ex|Little Mix|2016|2
Black Magic|Little Mix|2015|2
What Makes You Beautiful|One Direction|2011|1
Story of My Life|One Direction|2013|2
Drag Me Down|One Direction|2015|2
Rolling Stone Pure Shores|All Saints|2000|4
Pure Shores|All Saints|2000|2
Never Ever|All Saints|1997|2
Rolling Stone Freak Like Me|Sugababes|2002|4
Round Round|Sugababes|2002|2
Push the Button|Sugababes|2005|2
Sound of the Underground|Girls Aloud|2002|2
The Promise|Girls Aloud|2008|2
Rolling Stone Murder on the Dancefloor|Sophie Ellis-Bextor|2001|4
Murder on the Dancefloor|Sophie Ellis-Bextor|2001|1
Rolling Stone Groovejet|Spiller|2000|4
Groovejet (If This Ain't Love)|Spiller featuring Sophie Ellis-Bextor|2000|3
Mr. Blue Sky|Electric Light Orchestra|1978|1
Go Your Own Way|Fleetwood Mac|1977|1
Dreams|Fleetwood Mac|1977|1
Everywhere|Fleetwood Mac|1987|2
Rhiannon|Fleetwood Mac|1976|3
Albatross|Fleetwood Mac|1968|3
More Than a Feeling|Boston|1976|2
I Want to Know What Love Is|Foreigner|1984|2
The Final Countdown|Europe|1986|1
Here I Go Again|Whitesnake|1987|2
Pour Some Sugar on Me|Def Leppard|1988|2
Jump (For My Love)|The Pointer Sisters|1984|3
Rolling Stone Le Freak|Chic|1978|4
Le Freak|Chic|1978|2
Good Times|Chic|1979|3
We Are Family|Sister Sledge|1979|2
I Will Survive|Gloria Gaynor|1978|1
YMCA|Village People|1978|1
Stayin' Alive|Bee Gees|1977|1
Night Fever|Bee Gees|1978|2
How Deep Is Your Love|Bee Gees|1977|2
Tragedy|Bee Gees|1979|2
Massachusetts|Bee Gees|1967|3
I Feel Love|Donna Summer|1977|2
Hot Stuff|Donna Summer|1979|2
Rasputin|Boney M.|1978|2
Rivers of Babylon|Boney M.|1978|2
Daddy Cool|Boney M.|1976|2
Mamma Mia|ABBA|1975|1
Super Trouper|ABBA|1980|2
The Winner Takes It All|ABBA|1980|1
Fernando|ABBA|1976|2
Knowing Me, Knowing You|ABBA|1977|2
Take a Chance on Me|ABBA|1978|2
Gimme! Gimme! Gimme! (A Man After Midnight)|ABBA|1979|2
SOS|ABBA|1975|2
September|Earth, Wind & Fire|1978|1
Boogie Wonderland|Earth, Wind & Fire|1979|2
Superstition|Stevie Wonder|1972|1
Sir Duke|Stevie Wonder|1977|2
I Just Called to Say I Love You|Stevie Wonder|1984|1
Signed, Sealed, Delivered I'm Yours|Stevie Wonder|1970|2
What's Going On|Marvin Gaye|1971|2
Sexual Healing|Marvin Gaye|1982|2
I Heard It Through the Grapevine (1968 hit)|Marvin Gaye|1968|2
Ain't No Mountain High Enough (1967 duet)|Marvin Gaye and Tammi Terrell|1967|2
My Girl|The Temptations|1965|1
Papa Was a Rollin' Stone|The Temptations|1972|2
Stop! In the Name of Love|The Supremes|1965|2
Baby Love|The Supremes|1964|2
You Can't Hurry Love|The Supremes|1966|2
I Want You Back|The Jackson 5|1969|2
ABC|The Jackson 5|1970|2
Ain't No Sunshine|Bill Withers|1971|2
Lean on Me|Bill Withers|1972|2
Lovely Day|Bill Withers|1977|2
Let's Stay Together|Al Green|1971|2
(Sittin' On) The Dock of the Bay|Otis Redding|1968|2
A Change Is Gonna Come|Sam Cooke|1964|3
Wonderful World|Sam Cooke|1960|3
What a Wonderful World|Louis Armstrong|1967|1
Georgia on My Mind (1960)|Ray Charles|1960|2
Hit the Road Jack|Ray Charles|1961|2
I Got You (I Feel Good)|James Brown|1965|1
Papa's Got a Brand New Bag|James Brown|1965|3
Proud Mary (1971)|Ike & Tina Turner|1971|3
Johnny B. Goode|Chuck Berry|1958|1
Roll Over Beethoven|Chuck Berry|1956|3
Tutti Frutti|Little Richard|1955|2
Great Balls of Fire|Jerry Lee Lewis|1957|2
Peggy Sue|Buddy Holly|1957|2
That'll Be the Day|Buddy Holly and the Crickets|1957|2
Rock Around the Clock|Bill Haley & His Comets|1954|1
Heartbreak Hotel|Elvis Presley|1956|1
Jailhouse Rock|Elvis Presley|1957|1
Hound Dog (1956)|Elvis Presley|1956|1
Suspicious Minds|Elvis Presley|1969|2
Can't Help Falling in Love|Elvis Presley|1961|1
Love Me Tender|Elvis Presley|1956|2
Blue Suede Shoes (1956 hit)|Carl Perkins|1956|3
Ring of Fire|Johnny Cash|1963|2
Folsom Prison Blues|Johnny Cash|1955|2
I Walk the Line|Johnny Cash|1956|2
Jolene|Dolly Parton|1973|1
9 to 5|Dolly Parton|1980|1
Stand by Your Man|Tammy Wynette|1968|2
Crazy (1961)|Patsy Cline|1961|3
Take Me Home, Country Roads|John Denver|1971|1
The Gambler|Kenny Rogers|1978|2
Islands in the Stream|Kenny Rogers and Dolly Parton|1983|2
Friends in Low Places|Garth Brooks|1990|2
Man! I Feel Like a Woman!|Shania Twain|1999|1
You're Still the One|Shania Twain|1998|2
That Don't Impress Me Much|Shania Twain|1998|2
Before He Cheats|Carrie Underwood|2006|2
Jolene (cover-free) Coat of Many Colors|Dolly Parton|1971|4
Mrs. Robinson|Simon & Garfunkel|1968|1
The Sound of Silence|Simon & Garfunkel|1965|1
Bridge over Troubled Water|Simon & Garfunkel|1970|1
The Boxer|Simon & Garfunkel|1969|2
Graceland|Paul Simon|1986|2
You Can Call Me Al|Paul Simon|1986|2
Blowin' in the Wind|Bob Dylan|1963|1
The Times They Are a-Changin'|Bob Dylan|1964|2
Mr. Tambourine Man (1965 hit)|The Byrds|1965|3
Turn! Turn! Turn!|The Byrds|1965|3
California Dreamin'|The Mamas & the Papas|1965|2
San Francisco (Be Sure to Wear Flowers in Your Hair)|Scott McKenzie|1967|2
White Rabbit|Jefferson Airplane|1967|2
Fortunate Son|Creedence Clearwater Revival|1969|2
Bad Moon Rising|Creedence Clearwater Revival|1969|2
Proud Mary (1969)|Creedence Clearwater Revival|1969|3
Born to Be Wild|Steppenwolf|1968|2
Brown Eyed Girl|Van Morrison|1967|2
House of the Rising Sun (1964)|The Animals|1964|1
You Really Got Me|The Kinks|1964|2
Waterloo Sunset|The Kinks|1967|2
Lola|The Kinks|1970|2
Sunny Afternoon|The Kinks|1966|2
A Whiter Shade of Pale|Procol Harum|1967|2
Nights in White Satin|The Moody Blues|1967|2
All Right Now|Free|1970|2
Ride a White Swan|T. Rex|1970|3
Get It On|T. Rex|1971|2
20th Century Boy|T. Rex|1973|2
Cum On Feel the Noize|Slade|1973|2
Merry Xmas Everybody|Slade|1973|1
Ballroom Blitz|Sweet|1973|2
Blockbuster!|Sweet|1973|3
Virginia Plain|Roxy Music|1972|3
Love Is the Drug|Roxy Music|1975|3
Bohemian-era You're My Best Friend|Queen|1975|4
Mull of Kintyre|Wings|1977|2
Live and Let Die|Paul McCartney and Wings|1973|2
Band on the Run|Paul McCartney and Wings|1974|2
My Sweet Lord|George Harrison|1970|2
Instant Karma!|John Lennon|1970|3
Happy Xmas (War Is Over)|John Lennon and Yoko Ono|1971|2
Yesterday|The Beatles|1965|1
Let It Be|The Beatles|1970|1
Help!|The Beatles|1965|1
Yellow Submarine|The Beatles|1966|1
Penny Lane|The Beatles|1967|2
Strawberry Fields Forever|The Beatles|1967|2
All You Need Is Love|The Beatles|1967|1
Come Together|The Beatles|1969|2
Eleanor Rigby|The Beatles|1966|2
She Loves You|The Beatles|1963|1
I Want to Hold Your Hand|The Beatles|1963|1
Can't Buy Me Love|The Beatles|1964|2
A Hard Day's Night|The Beatles|1964|1
Ticket to Ride|The Beatles|1965|2
Get Back|The Beatles|1969|2
Something|The Beatles|1969|2
Love Me Do|The Beatles|1962|1
""", 4)
for title, artist, yr, d in songs:
    if title.startswith(("Rolling Stone", "Bohemian-era", "Jolene (cover-free)", "Vogue (Dick", "Viva la Vida (single)", "Levitating (DaBaby", "Layla (Unplugged)")):
        continue
    t = title
    if t.endswith(")") and any(x in t for x in ("(19", "(2015)", "version)", "hit)", "duet)")):
        t = t[:t.rindex("(")].strip()
    b.add("Songs & Artists", int(d), f"Which artist or band had a {yr} hit with '{t}'?", artist)

albums = table("""
Thriller|Michael Jackson|1982|1
Back in Black|AC/DC|1980|2
The Dark Side of the Moon|Pink Floyd|1973|1
The Wall|Pink Floyd|1979|2
Rumours|Fleetwood Mac|1977|1
Abbey Road|The Beatles|1969|1
Sgt. Pepper's Lonely Hearts Club Band|The Beatles|1967|1
Revolver|The Beatles|1966|2
Rubber Soul|The Beatles|1965|2
Let It Bleed|The Rolling Stones|1969|3
Exile on Main St.|The Rolling Stones|1972|3
Sticky Fingers|The Rolling Stones|1971|3
Pet Sounds|The Beach Boys|1966|2
Nevermind|Nirvana|1991|1
In Utero|Nirvana|1993|3
OK Computer|Radiohead|1997|2
The Bends|Radiohead|1995|3
Kid A|Radiohead|2000|3
(What's the Story) Morning Glory?|Oasis|1995|1
Definitely Maybe|Oasis|1994|2
Parklife|Blur|1994|2
Different Class|Pulp|1995|3
Urban Hymns|The Verve|1997|3
Born in the U.S.A.|Bruce Springsteen|1984|1
Born to Run|Bruce Springsteen|1975|2
Purple Rain|Prince|1984|1
Like a Virgin|Madonna|1984|1
Ray of Light|Madonna|1998|2
True Blue|Madonna|1986|2
Bad|Michael Jackson|1987|1
Off the Wall|Michael Jackson|1979|2
Dangerous|Michael Jackson|1991|2
Hotel California|Eagles|1976|1
Led Zeppelin IV|Led Zeppelin|1971|2
Appetite for Destruction|Guns N' Roses|1987|2
Slippery When Wet|Bon Jovi|1986|2
The Joshua Tree|U2|1987|1
Achtung Baby|U2|1991|2
Brothers in Arms|Dire Straits|1985|2
A Night at the Opera|Queen|1975|2
News of the World|Queen|1977|2
The Rise and Fall of Ziggy Stardust and the Spiders from Mars|David Bowie|1972|2
Hunky Dory|David Bowie|1971|3
Let's Dance|David Bowie|1983|2
Blackstar|David Bowie|2016|3
Goodbye Yellow Brick Road|Elton John|1973|2
Tapestry|Carole King|1971|2
Blue|Joni Mitchell|1971|3
Highway 61 Revisited|Bob Dylan|1965|3
Blonde on Blonde|Bob Dylan|1966|3
Bridge over Troubled Water|Simon & Garfunkel|1970|2
Graceland|Paul Simon|1986|2
What's Going On|Marvin Gaye|1971|2
Songs in the Key of Life|Stevie Wonder|1976|2
Innervisions|Stevie Wonder|1973|3
Kind of Blue|Miles Davis|1959|3
A Love Supreme|John Coltrane|1965|4
Arrival|ABBA|1976|2
ABBA Gold|ABBA|1992|1
Bat Out of Hell|Meat Loaf|1977|1
The Velvet Underground & Nico|The Velvet Underground|1967|3
London Calling|The Clash|1979|2
Never Mind the Bollocks, Here's the Sex Pistols|Sex Pistols|1977|2
Parallel Lines|Blondie|1978|2
The Queen Is Dead|The Smiths|1986|3
Disintegration|The Cure|1989|3
Violator|Depeche Mode|1990|3
Unknown Pleasures|Joy Division|1979|3
The Stone Roses|The Stone Roses|1989|2
Screamadelica|Primal Scream|1991|3
Jagged Little Pill|Alanis Morissette|1995|1
Spice|Spice Girls|1996|2
...Baby One More Time|Britney Spears|1999|2
Come Away with Me|Norah Jones|2002|2
A Rush of Blood to the Head|Coldplay|2002|2
Parachutes|Coldplay|2000|2
X&Y|Coldplay|2005|2
Whatever People Say I Am, That's What I'm Not|Arctic Monkeys|2006|2
AM|Arctic Monkeys|2013|2
Hot Fuss|The Killers|2004|2
Elephant|The White Stripes|2003|2
Is This It|The Strokes|2001|3
Back to Black|Amy Winehouse|2006|1
Frank|Amy Winehouse|2003|2
19|Adele|2008|1
21|Adele|2011|1
25|Adele|2015|1
30|Adele|2021|1
1989|Taylor Swift|2014|1
Fearless|Taylor Swift|2008|2
Red|Taylor Swift|2012|2
Folklore|Taylor Swift|2020|2
Midnights|Taylor Swift|2022|2
The Tortured Poets Department|Taylor Swift|2024|2
Lemonade|Beyoncé|2016|1
Renaissance|Beyoncé|2022|2
Cowboy Carter|Beyoncé|2024|2
Dangerously in Love|Beyoncé|2003|2
The Fame|Lady Gaga|2008|2
Born This Way|Lady Gaga|2011|2
Teenage Dream|Katy Perry|2010|2
÷ (Divide)|Ed Sheeran|2017|1
× (Multiply)|Ed Sheeran|2014|1
+ (Plus)|Ed Sheeran|2011|2
Future Nostalgia|Dua Lipa|2020|1
When We All Fall Asleep, Where Do We Go?|Billie Eilish|2019|1
Fine Line|Harry Styles|2019|2
Harry's House|Harry Styles|2022|2
Sour|Olivia Rodrigo|2021|1
Guts|Olivia Rodrigo|2023|2
After Hours|The Weeknd|2020|2
Random Access Memories|Daft Punk|2013|2
Discovery|Daft Punk|2001|3
The Marshall Mathers LP|Eminem|2000|2
The Eminem Show|Eminem|2002|2
To Pimp a Butterfly|Kendrick Lamar|2015|3
Damn|Kendrick Lamar|2017|3
My Beautiful Dark Twisted Fantasy|Kanye West|2010|3
The College Dropout|Kanye West|2004|3
Illmatic|Nas|1994|3
Ready to Die|The Notorious B.I.G.|1994|3
The Miseducation of Lauryn Hill|Lauryn Hill|1998|2
Speakerboxxx/The Love Below|Outkast|2003|3
Channel Orange|Frank Ocean|2012|3
Blonde|Frank Ocean|2016|3
Rumours-era Tusk|Fleetwood Mac|1979|4
Tusk|Fleetwood Mac|1979|3
Hounds of Love|Kate Bush|1985|2
The Kick Inside|Kate Bush|1978|3
Tubular Bells|Mike Oldfield|1973|2
Animals|Pink Floyd|1977|3
Physical Graffiti|Led Zeppelin|1975|3
Paranoid|Black Sabbath|1970|2
Master of Puppets|Metallica|1986|2
Metallica (The Black Album)|Metallica|1991|2
Hybrid Theory|Linkin Park|2000|2
American Idiot|Green Day|2004|2
Dookie|Green Day|1994|2
Californication|Red Hot Chili Peppers|1999|2
Blood Sugar Sex Magik|Red Hot Chili Peppers|1991|3
Ten|Pearl Jam|1991|3
Automatic for the People|R.E.M.|1992|2
Out of Time|R.E.M.|1991|3
Songs from the Big Chair|Tears for Fears|1985|3
Rio|Duran Duran|1982|3
Faith|George Michael|1987|2
Listen Without Prejudice Vol. 1|George Michael|1990|3
Make It Big|Wham!|1984|3
Life Thru a Lens|Robbie Williams|1997|3
Sing When You're Winning|Robbie Williams|2000|3
Everything Must Go|Manic Street Preachers|1996|3
This Is My Truth Tell Me Yours|Manic Street Preachers|1998|3
Word Gets Around|Stereophonics|1997|3
Performance and Cocktails|Stereophonics|1999|3
Tragic Kingdom|No Doubt|1995|3
Music Box|Mariah Carey|1993|3
Falling into You|Celine Dion|1996|3
Whitney Houston|Whitney Houston|1985|3
The Bodyguard (soundtrack)|Whitney Houston|1992|2
Thriller-era Dirty Diana Bad|Michael Jackson|1987|4
Grace|Jeff Buckley|1994|3
Rumours (UK chart) Tango in the Night|Fleetwood Mac|1987|4
Tango in the Night|Fleetwood Mac|1987|3
Brothers|The Black Keys|2010|3
El Camino|The Black Keys|2011|3
Funeral|Arcade Fire|2004|3
Plastic Beach|Gorillaz|2010|3
Demon Days|Gorillaz|2005|2
Gorillaz|Gorillaz|2001|2
Origin of Symmetry|Muse|2001|3
Black Holes and Revelations|Muse|2006|3
Showbiz|Muse|1999|4
Echoes, Silence, Patience & Grace|Foo Fighters|2007|3
The Colour and the Shape|Foo Fighters|1997|3
Oxygène|Jean-Michel Jarre|1976|3
Music for the Jilted Generation|The Prodigy|1994|3
The Fat of the Land|The Prodigy|1997|3
Dig Your Own Hole|The Chemical Brothers|1997|3
Play|Moby|1999|2
Moon Safari|Air|1998|3
Mezzanine|Massive Attack|1998|3
Dummy|Portishead|1994|3
Homogenic|Björk|1997|3
Post|Björk|1995|3
Debut|Björk|1993|3
""", 4)
for title, artist, yr, d in albums:
    if "-era" in title or "(UK chart)" in title:
        continue
    b.add("Albums", int(d), f"Which artist or band released the album '{title}' in {yr}?", artist)

members = table("""
Freddie Mercury|Queen|lead singer|1
Brian May|Queen|guitarist|2
John Deacon|Queen|bassist|3
John Lennon|The Beatles|-|1
Paul McCartney|The Beatles|-|1
George Harrison|The Beatles|-|1
Ringo Starr|The Beatles|drummer|1
Pete Best|The Beatles|original drummer|3
Mick Jagger|The Rolling Stones|lead singer|1
Keith Richards|The Rolling Stones|guitarist|1
Charlie Watts|The Rolling Stones|drummer|2
Brian Jones|The Rolling Stones|founding guitarist|3
Bill Wyman|The Rolling Stones|bassist|3
Robert Plant|Led Zeppelin|lead singer|2
Jimmy Page|Led Zeppelin|guitarist|2
John Bonham|Led Zeppelin|drummer|3
John Paul Jones|Led Zeppelin|bassist and keyboardist|3
Roger Daltrey|The Who|lead singer|2
Pete Townshend|The Who|guitarist|2
Keith Moon|The Who|drummer|2
John Entwistle|The Who|bassist|3
Kurt Cobain|Nirvana|lead singer|1
Dave Grohl|Nirvana|drummer|2
Krist Novoselic|Nirvana|bassist|3
Thom Yorke|Radiohead|lead singer|2
Jonny Greenwood|Radiohead|guitarist|3
Damon Albarn|Blur|lead singer|2
Graham Coxon|Blur|guitarist|3
Liam Gallagher|Oasis|lead singer|1
Noel Gallagher|Oasis|guitarist and songwriter|1
Jarvis Cocker|Pulp|lead singer|2
Richard Ashcroft|The Verve|lead singer|2
Bono|U2|lead singer|1
The Edge|U2|guitarist|1
Larry Mullen Jr.|U2|drummer|3
Adam Clayton|U2|bassist|3
Chris Martin|Coldplay|lead singer|1
Jonny Buckland|Coldplay|guitarist|3
Alex Turner|Arctic Monkeys|lead singer|2
Brandon Flowers|The Killers|lead singer|2
Jack White|The White Stripes|singer and guitarist|2
Meg White|The White Stripes|drummer|3
Julian Casablancas|The Strokes|lead singer|3
Anthony Kiedis|Red Hot Chili Peppers|lead singer|2
Flea|Red Hot Chili Peppers|bassist|2
Billie Joe Armstrong|Green Day|lead singer|2
Chester Bennington|Linkin Park|lead singer|2
Matt Bellamy|Muse|lead singer|2
Axl Rose|Guns N' Roses|lead singer|1
Slash|Guns N' Roses|lead guitarist|1
Jon Bon Jovi|Bon Jovi|lead singer|1
Richie Sambora|Bon Jovi|lead guitarist|3
Angus Young|AC/DC|lead guitarist|2
Bon Scott|AC/DC|original lead singer|3
Brian Johnson|AC/DC|lead singer from 1980|3
James Hetfield|Metallica|lead singer|2
Lars Ulrich|Metallica|drummer|3
Ozzy Osbourne|Black Sabbath|lead singer|1
Tony Iommi|Black Sabbath|guitarist|3
Ian Gillan|Deep Purple|lead singer|3
Ritchie Blackmore|Deep Purple|guitarist|3
Roger Waters|Pink Floyd|bassist and lyricist|2
David Gilmour|Pink Floyd|guitarist|2
Syd Barrett|Pink Floyd|founding member|3
Nick Mason|Pink Floyd|drummer|3
Stevie Nicks|Fleetwood Mac|singer|2
Lindsey Buckingham|Fleetwood Mac|guitarist|3
Christine McVie|Fleetwood Mac|keyboardist and singer|3
Mick Fleetwood|Fleetwood Mac|drummer|2
Peter Green|Fleetwood Mac|founding guitarist|4
Sting|The Police|lead singer and bassist|1
Andy Summers|The Police|guitarist|3
Stewart Copeland|The Police|drummer|3
Morrissey|The Smiths|lead singer|2
Johnny Marr|The Smiths|guitarist|2
Robert Smith|The Cure|lead singer|2
Ian Curtis|Joy Division|lead singer|2
Bernard Sumner|New Order|lead singer|3
Dave Gahan|Depeche Mode|lead singer|3
Simon Le Bon|Duran Duran|lead singer|2
Tony Hadley|Spandau Ballet|lead singer|2
Boy George|Culture Club|lead singer|1
Holly Johnson|Frankie Goes to Hollywood|lead singer|3
Phil Oakey|The Human League|lead singer|3
Suggs|Madness|lead singer|2
Terry Hall|The Specials|lead singer|3
Paul Weller|The Jam|lead singer|2
Joe Strummer|The Clash|lead singer|2
Johnny Rotten|Sex Pistols|lead singer|1
Sid Vicious|Sex Pistols|bassist|2
Debbie Harry|Blondie|lead singer|1
David Byrne|Talking Heads|lead singer|2
Annie Lennox|Eurythmics|singer|1
Dave Stewart|Eurythmics|guitarist|2
Mark Knopfler|Dire Straits|lead singer and guitarist|2
Phil Collins|Genesis|drummer and singer|1
Peter Gabriel|Genesis|original lead singer|2
Michael Stipe|R.E.M.|lead singer|2
Eddie Vedder|Pearl Jam|lead singer|2
Chris Cornell|Soundgarden|lead singer|3
Dolores O'Riordan|The Cranberries|lead singer|2
Gwen Stefani|No Doubt|lead singer|1
Shirley Manson|Garbage|lead singer|3
Gary Barlow|Take That|lead singer and songwriter|1
Robbie Williams|Take That|-|1
Mark Owen|Take That|-|2
Howard Donald|Take That|-|3
Jason Orange|Take That|-|3
Geri Halliwell|Spice Girls|Ginger Spice|1
Victoria Beckham|Spice Girls|Posh Spice|1
Emma Bunton|Spice Girls|Baby Spice|1
Mel B|Spice Girls|Scary Spice|1
Melanie C|Spice Girls|Sporty Spice|1
Harry Styles|One Direction|-|1
Niall Horan|One Direction|-|1
Louis Tomlinson|One Direction|-|1
Liam Payne|One Direction|-|1
Zayn Malik|One Direction|-|1
Cheryl|Girls Aloud|-|1
Nicola Roberts|Girls Aloud|-|2
Kimberley Walsh|Girls Aloud|-|2
Nadine Coyle|Girls Aloud|-|2
Sarah Harding|Girls Aloud|-|2
Jesy Nelson|Little Mix|-|2
Perrie Edwards|Little Mix|-|2
Jade Thirlwall|Little Mix|-|2
Leigh-Anne Pinnock|Little Mix|-|2
Beyoncé|Destiny's Child|lead singer|1
Kelly Rowland|Destiny's Child|-|2
Michelle Williams|Destiny's Child|-|3
Justin Timberlake|NSYNC|lead singer|1
Nick Carter|Backstreet Boys|-|2
Ronan Keating|Boyzone|lead singer|1
Stephen Gately|Boyzone|-|2
Shane Filan|Westlife|lead singer|2
Nicky Byrne|Westlife|-|3
Brian McFadden|Westlife|-|3
Agnetha Fältskog|ABBA|singer|2
Anni-Frid Lyngstad|ABBA|singer|2
Björn Ulvaeus|ABBA|guitarist and songwriter|2
Benny Andersson|ABBA|keyboardist and songwriter|2
Barry Gibb|Bee Gees|-|1
Robin Gibb|Bee Gees|-|1
Maurice Gibb|Bee Gees|-|2
Diana Ross|The Supremes|lead singer|1
Michael Jackson|The Jackson 5|-|1
Jim Morrison|The Doors|lead singer|1
Ray Manzarek|The Doors|keyboardist|3
Brian Wilson|The Beach Boys|songwriter and producer|2
Don Henley|Eagles|drummer and singer|2
Glenn Frey|Eagles|guitarist and singer|3
Steven Tyler|Aerosmith|lead singer|2
Joe Perry|Aerosmith|lead guitarist|3
Joe Elliott|Def Leppard|lead singer|3
Bruce Dickinson|Iron Maiden|lead singer|2
Steve Harris|Iron Maiden|bassist and founder|3
Gene Simmons|Kiss|bassist|2
Paul Stanley|Kiss|singer and guitarist|3
Eddie Van Halen|Van Halen|guitarist|2
David Lee Roth|Van Halen|lead singer|2
Bruce Springsteen|E Street Band|leader|2
Shaun Ryder|Happy Mondays|lead singer|3
Ian Brown|The Stone Roses|lead singer|2
John Squire|The Stone Roses|guitarist|3
Bobby Gillespie|Primal Scream|lead singer|3
Kelly Jones|Stereophonics|lead singer|2
James Dean Bradfield|Manic Street Preachers|lead singer|3
Tom Chaplin|Keane|lead singer|3
Gary Lightbody|Snow Patrol|lead singer|3
Dan Reynolds|Imagine Dragons|lead singer|3
Adam Levine|Maroon 5|lead singer|2
Ryan Tedder|OneRepublic|lead singer|3
Caleb Followill|Kings of Leon|lead singer|3
Alex Kapranos|Franz Ferdinand|lead singer|3
Dan Smith|Bastille|lead singer|3
Hayley Williams|Paramore|lead singer|2
Florence Welch|Florence and the Machine|lead singer|1
Jim Kerr|Simple Minds|lead singer|3
Bryan Ferry|Roxy Music|lead singer|2
Marc Bolan|T. Rex|lead singer|2
Noddy Holder|Slade|lead singer|2
Jeff Lynne|Electric Light Orchestra|leader|2
Ian Anderson|Jethro Tull|flautist and singer|3
Rick Astley|-|-|0
""", 4)
for person, band, role, d in members:
    if band == "-" or d == "0":
        continue
    if person == "Bruce Springsteen":
        q = "What is the name of Bruce Springsteen's backing band?"
    elif band == "Spice Girls":
        b.add("Bands & Members", int(d), f"What was {person}'s nickname in the Spice Girls?", role)
        q = f"Which girl group was {person} a member of?"
    elif role != "-":
        q = f"Which band was {person} the {role} of?"
    else:
        q = f"Which band was {person} a member of?"
    b.add("Bands & Members", int(d), q, band)

classical = table("""
The Four Seasons|Antonio Vivaldi|1
The Magic Flute|Wolfgang Amadeus Mozart|2
The Marriage of Figaro|Wolfgang Amadeus Mozart|2
Don Giovanni|Wolfgang Amadeus Mozart|2
Eine kleine Nachtmusik|Wolfgang Amadeus Mozart|2
Requiem in D minor (left unfinished at his death in 1791)|Wolfgang Amadeus Mozart|3
Moonlight Sonata|Ludwig van Beethoven|1
Für Elise|Ludwig van Beethoven|1
Symphony No. 9 "Choral" with the Ode to Joy|Ludwig van Beethoven|2
Fidelio|Ludwig van Beethoven|3
Eroica Symphony|Ludwig van Beethoven|3
Pastoral Symphony (No. 6)|Ludwig van Beethoven|3
The Nutcracker|Pyotr Ilyich Tchaikovsky|1
Swan Lake|Pyotr Ilyich Tchaikovsky|1
The Sleeping Beauty ballet|Pyotr Ilyich Tchaikovsky|2
1812 Overture|Pyotr Ilyich Tchaikovsky|2
The Messiah|George Frideric Handel|2
Water Music|George Frideric Handel|2
Music for the Royal Fireworks|George Frideric Handel|3
Zadok the Priest|George Frideric Handel|3
The Brandenburg Concertos|Johann Sebastian Bach|2
The Goldberg Variations|Johann Sebastian Bach|3
St Matthew Passion|Johann Sebastian Bach|3
Toccata and Fugue in D minor|Johann Sebastian Bach|2
The Well-Tempered Clavier|Johann Sebastian Bach|3
The Blue Danube waltz|Johann Strauss II|2
Also sprach Zarathustra|Richard Strauss|3
Ride of the Valkyries|Richard Wagner|2
The Ring Cycle|Richard Wagner|2
Tristan und Isolde|Richard Wagner|3
Carmen|Georges Bizet|2
The Pearl Fishers|Georges Bizet|3
La Traviata|Giuseppe Verdi|2
Aida|Giuseppe Verdi|2
Rigoletto|Giuseppe Verdi|2
Nabucco|Giuseppe Verdi|3
Madama Butterfly|Giacomo Puccini|2
La Bohème|Giacomo Puccini|2
Tosca|Giacomo Puccini|2
Turandot (featuring "Nessun dorma")|Giacomo Puccini|2
The Barber of Seville|Gioachino Rossini|2
William Tell Overture|Gioachino Rossini|2
The Planets|Gustav Holst|2
Enigma Variations|Edward Elgar|2
Pomp and Circumstance Marches|Edward Elgar|2
Cello Concerto in E minor (1919)|Edward Elgar|4
The Lark Ascending|Ralph Vaughan Williams|2
Fantasia on a Theme by Thomas Tallis|Ralph Vaughan Williams|3
Rhapsody in Blue|George Gershwin|2
Porgy and Bess|George Gershwin|2
An American in Paris|George Gershwin|3
West Side Story score|Leonard Bernstein|2
Boléro|Maurice Ravel|2
Clair de lune|Claude Debussy|2
La Mer|Claude Debussy|3
Prelude to the Afternoon of a Faun|Claude Debussy|4
The Rite of Spring|Igor Stravinsky|2
The Firebird|Igor Stravinsky|3
Peter and the Wolf|Sergei Prokofiev|2
Romeo and Juliet ballet (with the "Dance of the Knights")|Sergei Prokofiev|3
Piano Concerto No. 2 in C minor (1901)|Sergei Rachmaninoff|3
Rhapsody on a Theme of Paganini|Sergei Rachmaninoff|3
Flight of the Bumblebee|Nikolai Rimsky-Korsakov|2
Scheherazade|Nikolai Rimsky-Korsakov|3
Pictures at an Exhibition|Modest Mussorgsky|3
Night on Bald Mountain|Modest Mussorgsky|3
In the Hall of the Mountain King|Edvard Grieg|2
Peer Gynt suites|Edvard Grieg|2
Finlandia|Jean Sibelius|3
The Moldau (Vltava)|Bedřich Smetana|3
New World Symphony (Symphony No. 9)|Antonín Dvořák|2
Hungarian Dances|Johannes Brahms|3
Brahms' Lullaby (Wiegenlied)|Johannes Brahms|2
A German Requiem|Johannes Brahms|3
The Trout Quintet|Franz Schubert|3
Unfinished Symphony (No. 8)|Franz Schubert|3
Ave Maria (Ellens dritter Gesang)|Franz Schubert|3
A Midsummer Night's Dream incidental music (with the Wedding March)|Felix Mendelssohn|2
Fingal's Cave (The Hebrides overture)|Felix Mendelssohn|3
Carnival of the Animals|Camille Saint-Saëns|2
Danse macabre|Camille Saint-Saëns|3
Gymnopédies|Erik Satie|3
Canon in D|Johann Pachelbel|2
The Creation oratorio|Joseph Haydn|3
Surprise Symphony (No. 94)|Joseph Haydn|3
Orpheus in the Underworld (with the Can-Can)|Jacques Offenbach|2
The Mikado|Gilbert and Sullivan|2
The Pirates of Penzance|Gilbert and Sullivan|2
H.M.S. Pinafore|Gilbert and Sullivan|2
Carmina Burana (with "O Fortuna")|Carl Orff|2
Adagio for Strings|Samuel Barber|3
Gloria in D major (RV 589)|Antonio Vivaldi|4
Spartacus ballet (Adagio used in The Onedin Line)|Aram Khachaturian|4
Sabre Dance|Aram Khachaturian|3
The Lark (Hungarian Rhapsody No. 2 composer)|Franz Liszt|4
Hungarian Rhapsody No. 2|Franz Liszt|3
Liebestraum No. 3|Franz Liszt|3
Minute Waltz|Frédéric Chopin|2
Raindrop Prelude|Frédéric Chopin|3
Funeral March (Piano Sonata No. 2)|Frédéric Chopin|3
Symphonie fantastique|Hector Berlioz|3
The Dream of Gerontius|Edward Elgar|4
Messiah-style oratorio Elijah|Felix Mendelssohn|4
Peter Grimes|Benjamin Britten|3
The Young Person's Guide to the Orchestra|Benjamin Britten|3
War Requiem|Benjamin Britten|3
Spem in alium|Thomas Tallis|4
Dido and Aeneas|Henry Purcell|3
Jerusalem (hymn setting)|Hubert Parry|3
I Vow to Thee, My Country (tune "Thaxted" from The Planets)|Gustav Holst|3
Symphony No. 5 "Resurrection" - no: Symphony No. 2 "Resurrection"|Gustav Mahler|4
Das Lied von der Erde|Gustav Mahler|4
Lohengrin (with the Bridal Chorus)|Richard Wagner|3
The Merry Widow|Franz Lehár|3
Tales of Hoffmann (with the Barcarolle)|Jacques Offenbach|3
The Gadfly (Romance)|Dmitri Shostakovich|4
Leningrad Symphony (No. 7)|Dmitri Shostakovich|4
Einstein on the Beach|Philip Glass|4
Tubular Bells|Mike Oldfield|2
The Armed Man: A Mass for Peace|Karl Jenkins|3
""", 3)
for work, comp, d in classical:
    if " - no:" in work or "composer)" in work or "Messiah-style" in work:
        continue
    b.add("Classical Music", int(d), f"Who composed {work}?" if not work.startswith(("The ", "A ")) else f"Who composed {work[0].lower() + work[1:]}?", comp)

theory = table("""
Music Theory|1|How many lines are there in a musical stave (staff)?|Five
Music Theory|1|How many keys are there on a standard modern piano?|88
Music Theory|1|How many strings does a standard guitar have?|Six
Music Theory|1|How many strings does a standard violin have?|Four
Music Theory|1|How many strings does a standard bass guitar have?|Four
Music Theory|1|What is the Italian musical term for "loud"?|Forte
Music Theory|1|What is the Italian musical term for "soft" or "quiet"?|Piano
Music Theory|2|What does "crescendo" mean in music?|Gradually getting louder
Music Theory|2|What does "diminuendo" mean in music?|Gradually getting quieter
Music Theory|2|What does "allegro" mean in music?|Fast and lively
Music Theory|2|What does "adagio" mean in music?|Slowly
Music Theory|2|What does "andante" mean in music?|At a walking pace
Music Theory|2|What does "largo" mean in music?|Very slow and broad
Music Theory|2|What does "presto" mean in music?|Very fast
Music Theory|2|What does "a cappella" mean?|Singing without instrumental accompaniment
Music Theory|2|What does "staccato" mean in music?|Short and detached notes
Music Theory|2|What does "legato" mean in music?|Smooth and connected notes
Music Theory|2|What does "fortissimo" mean?|Very loud
Music Theory|2|What does "pianissimo" mean?|Very soft
Music Theory|2|What does "rallentando" mean in music?|Gradually slowing down
Music Theory|2|What does "accelerando" mean in music?|Gradually speeding up
Music Theory|2|What does "pizzicato" mean for a string player?|Plucking the strings
Music Theory|2|What does "da capo" (D.C.) instruct a musician to do?|Go back to the beginning
Music Theory|2|What is the name for a symbol that raises a note by a semitone?|Sharp
Music Theory|2|What is the name for a symbol that lowers a note by a semitone?|Flat
Music Theory|2|What is the name for a symbol that cancels a sharp or flat?|Natural
Music Theory|2|How many beats does a semibreve (whole note) last in 4/4 time?|Four
Music Theory|2|How many beats does a minim (half note) last in 4/4 time?|Two
Music Theory|2|How many beats does a crotchet (quarter note) last in 4/4 time?|One
Music Theory|2|What is the American name for a quaver?|Eighth note
Music Theory|2|What is the American name for a semiquaver?|Sixteenth note
Music Theory|2|How many semitones are there in an octave?|12
Music Theory|2|How many notes are in a standard major scale (excluding the repeated octave)?|Seven
Music Theory|2|How many notes are in a pentatonic scale?|Five
Music Theory|2|What is the name for three or more notes played together?|Chord
Music Theory|2|Which clef is also called the G clef?|Treble clef
Music Theory|2|Which clef is also called the F clef?|Bass clef
Music Theory|2|What is the interval of eight notes called?|Octave
Music Theory|2|What time signature is commonly used for a waltz?|3/4
Music Theory|2|What is another name for 4/4 time?|Common time
Music Theory|2|Which key signature has no sharps or flats in a major key?|C major
Music Theory|2|Which minor key has no sharps or flats?|A minor
Music Theory|3|How many sharps are in the key signature of G major?|One
Music Theory|3|How many sharps are in the key signature of D major?|Two
Music Theory|3|How many flats are in the key signature of F major?|One
Music Theory|3|How many flats are in the key signature of B-flat major?|Two
Music Theory|3|What is the relative minor of C major?|A minor
Music Theory|3|What is the relative minor of G major?|E minor
Music Theory|3|What is the relative minor of F major?|D minor
Music Theory|3|What is the name for the first note of a scale?|Tonic
Music Theory|3|What is the name for the fifth note of a scale?|Dominant
Music Theory|3|What is the name for the fourth note of a scale?|Subdominant
Music Theory|3|What is the name for the seventh note of a major scale, which leads back to the tonic?|Leading note
Music Theory|3|What is the name of the circle used to show relationships between keys?|Circle of fifths
Music Theory|3|What is a dot after a note used to indicate?|It lengthens the note by half its value
Music Theory|3|What is the name for a curved line joining two notes of the same pitch?|Tie
Music Theory|3|What is the name for a sign that tells a musician to hold a note longer than written?|Fermata (pause)
Music Theory|3|What is the term for playing a piece in a different key?|Transposition
Music Theory|3|What is the term for an off-beat rhythmic emphasis?|Syncopation
Music Theory|3|What is the name for a piece written for a solo instrument and orchestra?|Concerto
Music Theory|3|What is the name for a large-scale orchestral work, usually in four movements?|Symphony
Music Theory|3|What is the name for a composition for solo piano or a solo instrument with piano, usually in several movements?|Sonata
Music Theory|3|What is the name for a short instrumental piece played before an opera?|Overture
Music Theory|3|What is the name for a solo song in an opera?|Aria
Music Theory|3|What is the name for the text of an opera?|Libretto
Music Theory|3|What is the name for the speech-like singing in opera that moves the plot along?|Recitative
Music Theory|3|What is the name for a piece of music where a melody is imitated by successive voices?|Canon (round)
Music Theory|3|What is the name for a contrapuntal composition in which a theme is introduced and then imitated by each voice?|Fugue
Music Theory|3|What is the highest female singing voice?|Soprano
Music Theory|3|What is the lowest female singing voice?|Contralto (alto)
Music Theory|3|What is the highest standard male singing voice?|Tenor
Music Theory|3|What is the lowest male singing voice?|Bass
Music Theory|3|What is the male voice between tenor and bass?|Baritone
Music Theory|3|What is the female voice between soprano and alto?|Mezzo-soprano
Music Theory|3|What is the name for a male singer who sings in the female alto range?|Countertenor
Music Theory|3|What is the name for a device that keeps a steady beat for musicians?|Metronome
Music Theory|3|What is the name for a device clamped onto a guitar's neck to raise the pitch?|Capo
Music Theory|3|What is the musical term for a gradual slide from one pitch to another?|Glissando (portamento)
Music Theory|3|What is the musical term for a rapid alternation between two adjacent notes?|Trill
Music Theory|3|What is the name of the note that orchestras tune to, usually played by the oboe?|A
Music Theory|3|What is the standard tuning frequency of the A above middle C?|440 Hz
Music Theory|4|What is the interval of three whole tones, once called "the devil's interval"?|Tritone
Music Theory|4|How many sharps are in the key signature of E major?|Four
Music Theory|4|How many flats are in the key signature of E-flat major?|Three
Music Theory|4|What is the name for a chord made of the root, third and fifth?|Triad
Music Theory|4|What is the name for a cadence from chord V to chord I?|Perfect cadence
Music Theory|4|What is the name for the cadence from IV to I, often used for "Amen"?|Plagal cadence
Music Theory|4|What is the name for a cadence ending on chord V?|Imperfect cadence
Music Theory|4|What is the name for a cadence from V to VI?|Interrupted cadence
Music Theory|4|What is the term for music without a key centre, associated with Schoenberg?|Atonality
Music Theory|4|What compositional technique did Arnold Schoenberg develop using all 12 chromatic notes?|Twelve-tone technique (serialism)
Musical Instruments|1|Which instrument has 88 keys?|Piano
Musical Instruments|1|Which instrument did Jimi Hendrix famously play?|Electric guitar
Musical Instruments|2|To which family of instruments does the oboe belong?|Woodwind
Musical Instruments|2|To which family of instruments does the trumpet belong?|Brass
Musical Instruments|2|To which family of instruments does the cello belong?|Strings
Musical Instruments|2|To which family of instruments does the timpani belong?|Percussion
Musical Instruments|2|To which family of instruments does the saxophone belong, despite being made of brass?|Woodwind
Musical Instruments|2|To which family of instruments does the flute belong, despite usually being made of metal?|Woodwind
Musical Instruments|2|What is the largest instrument in the string family of the orchestra?|Double bass
Musical Instruments|2|What is the highest-pitched woodwind instrument in the orchestra?|Piccolo
Musical Instruments|2|What is the lowest-pitched brass instrument in the orchestra?|Tuba
Musical Instruments|2|Which brass instrument uses a slide to change pitch?|Trombone
Musical Instruments|2|Which instrument is a set of tuned bars struck with mallets, with wooden bars?|Xylophone
Musical Instruments|2|Which instrument is associated with Scotland and has a bag and drones?|Bagpipes
Musical Instruments|2|Which Australian Aboriginal wind instrument is made from a hollowed eucalyptus branch?|Didgeridoo
Musical Instruments|2|Which Indian stringed instrument was popularised in the West by Ravi Shankar?|Sitar
Musical Instruments|2|Which small four-stringed instrument is associated with Hawaii?|Ukulele
Musical Instruments|2|Which instrument is played by Lisa Simpson?|Saxophone
Musical Instruments|2|What is the name for a pair of Latin American drums played with the hands?|Bongos
Musical Instruments|2|Which musical instrument is also known as a "mouth organ"?|Harmonica
Musical Instruments|2|Which instrument does a "luthier" make?|Stringed instruments
Musical Instruments|2|What is the name for the small piece of plastic used to strum a guitar?|Plectrum (pick)
Musical Instruments|2|How many pedals does a standard grand piano have?|Three
Musical Instruments|3|Which double-reed woodwind instrument usually plays the bass line in an orchestra?|Bassoon
Musical Instruments|3|Which woodwind instrument is also called the English horn?|Cor anglais
Musical Instruments|3|Which instrument did Adolphe Sax invent?|Saxophone
Musical Instruments|3|What was the forerunner of the piano, whose strings are plucked?|Harpsichord
Musical Instruments|3|What does the Italian word "pianoforte" mean?|Soft-loud
Musical Instruments|3|Which famous Italian violin maker lived in Cremona?|Antonio Stradivari
Musical Instruments|3|What are kettle drums also known as?|Timpani
Musical Instruments|3|Which instrument has 47 strings and seven pedals in its concert form?|Harp
Musical Instruments|3|Which instrument, a "squeezebox", has bellows and buttons or keys?|Accordion
Musical Instruments|3|What is the name of the Trinidadian percussion instrument made from oil drums?|Steelpan (steel drum)
Musical Instruments|3|Which Japanese instrument is a long zither with 13 strings?|Koto
Musical Instruments|3|Which Russian triangular stringed instrument has three strings?|Balalaika
Musical Instruments|3|Which Greek instrument with a long neck is associated with Zorba the Greek?|Bouzouki
Musical Instruments|3|Which Irish frame drum is played with a stick called a tipper?|Bodhrán
Musical Instruments|3|What is the name of the electronic instrument played without physical contact, using hand movements near two antennas?|Theremin
Musical Instruments|3|Which instrument in a string quartet plays the second-lowest part?|Viola
Musical Instruments|3|What instruments make up a standard string quartet?|Two violins, a viola and a cello
Musical Instruments|3|Which percussion instrument consists of a metal frame with jingles?|Tambourine
Musical Instruments|3|Which percussion instrument is a set of tuned tubular bells?|Tubular bells (chimes)
Musical Instruments|3|What is the name of the Caribbean percussion instrument made from a dried gourd with seeds?|Maracas
Musical Instruments|3|What is the term for the person who leads the orchestra's first violins?|Leader (concertmaster)
Musical Instruments|3|What does a conductor hold to direct an orchestra?|Baton
Musical Instruments|4|Which keyboard instrument produces sound by pumping air through pipes and is found in churches?|Pipe organ
Musical Instruments|4|Which electronic instrument company produced the Minimoog synthesiser?|Moog
Musical Instruments|4|Which drum machine model, made by Roland, became central to hip hop and electronic music?|TR-808
Musical Instruments|4|Which electric organ model, made by Hammond, is famous in jazz and rock?|B-3
Musical Instruments|4|Which guitar maker produces the Stratocaster and Telecaster?|Fender
Musical Instruments|4|Which guitar maker produces the Les Paul?|Gibson
Musical Instruments|4|What is the name of B.B. King's famous guitars?|Lucille
Musical Instruments|4|What is the name of the African thumb piano with metal tines?|Mbira (kalimba)
Musical Instruments|4|What is the name of the Indian pair of hand drums?|Tabla
Musical Instruments|4|What is the name of the Andean panpipes?|Siku (zampoña)
Musical Instruments|4|Which instrument is played by a "timpanist"?|Timpani
Music Facts|2|Which singer was known as "the King of Rock and Roll"?|Elvis Presley
Music Facts|2|Which singer was known as "the King of Pop"?|Michael Jackson
Music Facts|2|Which singer was known as "the Queen of Soul"?|Aretha Franklin
Music Facts|2|Which singer was known as "the Godfather of Soul"?|James Brown
Music Facts|2|Which singer is known as "the Boss"?|Bruce Springsteen
Music Facts|2|Which singer was known as "Ol' Blue Eyes"?|Frank Sinatra
Music Facts|2|Which singer is known as "the Queen of Pop"?|Madonna
Music Facts|2|Which singer was known as "the Man in Black"?|Johnny Cash
Music Facts|2|Which singer is known as "the Material Girl"?|Madonna
Music Facts|2|Which musician was known as "Satchmo"?|Louis Armstrong
Music Facts|2|Which singer was known as "Lady Day"?|Billie Holiday
Music Facts|2|Which singer was known as "the First Lady of Song"?|Ella Fitzgerald
Music Facts|3|Which singer was known as "the Thin White Duke" in one of his personas?|David Bowie
Music Facts|3|Which singer is known as "the Godmother of Punk"?|Patti Smith
Music Facts|3|Which singer is known as "the Queen of Hip-Hop Soul"?|Mary J. Blige
Music Facts|3|Which singer was known as "the Big O"?|Roy Orbison
Music Facts|3|Which singer is known as "the Killer"?|Jerry Lee Lewis
Music Facts|3|Which singer was known as "the Voice"?|Frank Sinatra
Music Facts|3|Which singer is known by the nickname "Slowhand"?|Eric Clapton
Music Facts|3|What is Elton John's real name?|Reginald Dwight
Music Facts|3|What is Freddie Mercury's birth name?|Farrokh Bulsara
Music Facts|3|What is David Bowie's real name?|David Jones
Music Facts|3|What is Sting's real name?|Gordon Sumner
Music Facts|3|What is Bono's real name?|Paul Hewson
Music Facts|3|What is Lady Gaga's real name?|Stefani Germanotta
Music Facts|3|What is Bruno Mars's real name?|Peter Hernandez
Music Facts|3|What is Katy Perry's real name?|Katheryn Hudson
Music Facts|3|What is Ringo Starr's real name?|Richard Starkey
Music Facts|3|What is Cliff Richard's real name?|Harry Webb
Music Facts|3|What is Eminem's real name?|Marshall Mathers
Music Facts|3|What is Jay-Z's real name?|Shawn Carter
Music Facts|3|What is Snoop Dogg's real name?|Calvin Broadus
Music Facts|3|What is Rihanna's full name?|Robyn Rihanna Fenty
Music Facts|3|What is Dr. Dre's real name?|Andre Young
Music Facts|3|What is Boy George's real name?|George O'Dowd
Music Facts|3|What is Meat Loaf's birth name?|Marvin Lee Aday
Music Facts|3|What is Prince's full birth name?|Prince Rogers Nelson
Music Facts|3|What is Iggy Pop's real name?|James Osterberg
Music Facts|3|What is Alice Cooper's real name?|Vincent Furnier
Music Facts|3|What is Bob Dylan's birth name?|Robert Zimmerman
Music Facts|3|What is Elvis Costello's real name?|Declan MacManus
Music Facts|3|What is Adam Ant's real name?|Stuart Goddard
Music Facts|3|What is Tina Turner's birth name?|Anna Mae Bullock
Music Facts|3|What is Shaggy's real name?|Orville Burrell
Music Facts|3|What is Seal's full name?|Henry Olusegun Adeola Samuel
Music Facts|3|What was the name of Elvis Presley's Memphis mansion?|Graceland
Music Facts|3|In which Liverpool club did the Beatles play nearly 300 times?|The Cavern Club
Music Facts|3|In which German city did the Beatles play residencies before fame?|Hamburg
Music Facts|3|Which London zebra crossing appears on a Beatles album cover?|Abbey Road
Music Facts|3|What was the name of the Beatles' manager?|Brian Epstein
Music Facts|3|Who was known as "the fifth Beatle" for producing their records?|George Martin
Music Facts|3|At which 1969 festival did Jimi Hendrix play "The Star-Spangled Banner"?|Woodstock
Music Facts|3|In which year was the Live Aid concert held?|1985
Music Facts|3|Which two venues hosted Live Aid?|Wembley Stadium and JFK Stadium (Philadelphia)
Music Facts|3|Who organised Band Aid and Live Aid with Midge Ure?|Bob Geldof
Music Facts|3|What was the name of Band Aid's 1984 charity single?|Do They Know It's Christmas?
Music Facts|3|Which festival takes place at Worthy Farm in Somerset?|Glastonbury Festival
Music Facts|3|Who founded the Glastonbury Festival?|Michael Eavis
Music Facts|3|Which Californian desert festival is held at Indio?|Coachella
Music Facts|3|What age did Jimi Hendrix, Janis Joplin, Jim Morrison, Kurt Cobain and Amy Winehouse all die at?|27
Music Facts|3|Which country won the first Eurovision Song Contest in 1956?|Switzerland
Music Facts|3|Which Irish singer won Eurovision for Ireland twice, in 1980 and 1987?|Johnny Logan
Music Facts|3|Which British act won Eurovision in 1997 with "Love Shine a Light"?|Katrina and the Waves
Music Facts|3|Which British group won Eurovision in 1981 with "Making Your Mind Up"?|Bucks Fizz
Music Facts|3|Which British singer won Eurovision in 1967 with "Puppet on a String"?|Sandie Shaw
Music Facts|3|Which Finnish monster-masked band won Eurovision in 2006?|Lordi
Music Facts|3|Which Swedish group won Eurovision in 1974 with "Waterloo"?|ABBA
Music Facts|3|Which Canadian singer won Eurovision for Switzerland in 1988?|Celine Dion
Music Facts|3|Which Italian rock band won Eurovision 2021?|Måneskin
Music Facts|3|Which Austrian drag performer won Eurovision 2014?|Conchita Wurst
Music Facts|3|Which UK city hosted Eurovision 2023 on behalf of Ukraine?|Liverpool
Music Facts|3|What is the name of the record label founded by Berry Gordy in Detroit?|Motown
Music Facts|3|What does "Motown" stand for?|Motor Town (Detroit)
Music Facts|3|Which Memphis record label first recorded Elvis Presley?|Sun Records
Music Facts|3|Which Manchester record label was founded by Tony Wilson?|Factory Records
Music Facts|3|Which record label released Oasis's early albums?|Creation Records
Music Facts|3|Which Manchester nightclub was owned by Factory Records and New Order?|The Haçienda
Music Facts|3|What musical genre originated in Jamaica in the late 1960s and was popularised by Bob Marley?|Reggae
Music Facts|3|What was the name of Bob Marley's band?|The Wailers
Music Facts|3|Which city is considered the birthplace of jazz?|New Orleans
Music Facts|3|Which city is called the home of country music?|Nashville
Music Facts|3|What is the name of the famous country music stage show broadcast from Nashville?|Grand Ole Opry
Music Facts|3|Which genre of music originated in the Bronx in the 1970s?|Hip hop
Music Facts|3|Which genre of music originated in Chicago in the 1980s?|House music
Music Facts|3|Which genre of music originated in Detroit in the 1980s, pioneered by Juan Atkins?|Techno
Music Facts|3|Which genre of Portuguese music is known for its mournful songs?|Fado
Music Facts|3|Which Argentine dance and music style originated in Buenos Aires?|Tango
Music Facts|3|Which genre of Spanish music and dance comes from Andalusia?|Flamenco
Music Facts|3|Which Brazilian music genre's name means "new trend"?|Bossa nova
Music Facts|3|Which Brazilian song is said to be one of the most recorded songs ever, written by Antônio Carlos Jobim?|The Girl from Ipanema
Music Facts|3|Which British musical movement of the 1990s included Oasis, Blur and Pulp?|Britpop
Music Facts|3|Which Seattle-based rock genre of the early 1990s included Nirvana and Pearl Jam?|Grunge
Music Facts|3|What was the 1960s British invasion of the US charts led by?|The Beatles
Music Facts|3|Which instrument did Ringo Starr play in the Beatles?|Drums
Music Facts|3|Which Beatle was the youngest?|George Harrison
Music Facts|3|Which Beatles song was the first to be broadcast live worldwide by satellite in 1967?|All You Need Is Love
Music Facts|3|Which band's logo is a red tongue and lips?|The Rolling Stones
Music Facts|3|Which band's album cover features a prism splitting light into a rainbow?|Pink Floyd (The Dark Side of the Moon)
Music Facts|3|Which Nirvana album cover shows a baby swimming towards a dollar bill?|Nevermind
Music Facts|3|Which Velvet Underground album cover features a banana designed by Andy Warhol?|The Velvet Underground & Nico
Music Facts|3|Who painted the cover of the Beatles' "Revolver"?|Klaus Voormann
Music Facts|3|Which British TV music chart show ran from 1964 to 2006?|Top of the Pops
Music Facts|3|Which British music programme is presented by Jools Holland?|Later... with Jools Holland
Music Facts|3|Which British award ceremony for pop music is held annually, with a statuette designed by artists?|The Brit Awards
Music Facts|3|Which annual prize is awarded for the best UK or Irish album of the year?|Mercury Prize
Music Facts|3|What is the American music award named after the gramophone?|Grammy Award
Music Facts|3|What is the name of the annual series of classical concerts held at the Royal Albert Hall each summer?|The Proms
Music Facts|3|What is the final night of the Proms called?|Last Night of the Proms
Music Facts|4|Which singer set the record for most Grammy wins in 2023, overtaking conductor Georg Solti?|Beyoncé
Music Facts|4|Which composer wrote the music for Cats, The Phantom of the Opera and Evita?|Andrew Lloyd Webber
Music Facts|4|Who wrote the lyrics for Jesus Christ Superstar and Evita?|Tim Rice
Music Facts|4|Who composed the music for Les Misérables?|Claude-Michel Schönberg
Music Facts|4|Who wrote the musical Hamilton?|Lin-Manuel Miranda
Music Facts|4|Who wrote the music and lyrics for Sweeney Todd and Into the Woods?|Stephen Sondheim
Music Facts|4|Who wrote the lyrics for West Side Story?|Stephen Sondheim
Music Facts|4|Which musical duo wrote Oklahoma!, Carousel and The Sound of Music?|Rodgers and Hammerstein
Music Facts|4|Which musical duo wrote My Fair Lady?|Lerner and Loewe
Music Facts|4|Who composed the score for Star Wars and Jaws?|John Williams
Music Facts|4|Who composed the score for Gladiator and The Lion King film?|Hans Zimmer
Music Facts|4|Who composed the score for The Lord of the Rings films?|Howard Shore
Music Facts|4|Who composed the scores for The Good, the Bad and the Ugly and Cinema Paradiso?|Ennio Morricone
Music Facts|4|Who composed the James Bond theme?|Monty Norman
Music Facts|4|Who composed the Harry Potter theme "Hedwig's Theme"?|John Williams
Music Facts|4|Who composed the music for the film Chariots of Fire?|Vangelis
Music Facts|4|Who composed the score for Titanic (1997)?|James Horner
Music Facts|4|Who composed the score for Psycho and Vertigo?|Bernard Herrmann
Music Facts|4|Who composed the score for Edward Scissorhands and Batman (1989)?|Danny Elfman
Music Facts|4|Who composed the music for the Pink Panther theme?|Henry Mancini
Music Facts|4|Who composed "Moon River"?|Henry Mancini
""", 4)
for sub, d, q, a in theory:
    b.add(sub, int(d), q, a)

b.write()
