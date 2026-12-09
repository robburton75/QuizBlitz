from qlib import Bank, table

b = Bank("food_drink_expansion.csv", "Food & Drink")

# dish | country of origin | difficulty
dishes = table("""
Paella|Spain|1
Gazpacho|Spain|2
Tortilla española|Spain|2
Churros|Spain|2
Patatas bravas|Spain|2
Sushi|Japan|1
Ramen|Japan|1
Tempura|Japan|2
Sashimi|Japan|2
Miso soup|Japan|2
Okonomiyaki|Japan|3
Teriyaki|Japan|2
Kimchi|South Korea|1
Bibimbap|South Korea|2
Bulgogi|South Korea|2
Pad thai|Thailand|1
Tom yum|Thailand|2
Green curry|Thailand|2
Massaman curry|Thailand|3
Pho|Vietnam|1
Banh mi|Vietnam|2
Nasi goreng|Indonesia|2
Rendang|Indonesia|3
Satay|Indonesia|2
Laksa|Malaysia|3
Adobo|Philippines|3
Peking duck|China|1
Dim sum|China|1
Kung Pao chicken|China|2
Mapo tofu|China|3
Chow mein|China|2
Biryani|India|1
Tandoori chicken|India|2
Dosa|India|2
Samosa|India|1
Dal makhani|India|3
Butter chicken|India|2
Momo|Nepal|3
Hummus|Middle East (Levant)|9
Falafel|Egypt (Middle East)|9
Moussaka|Greece|1
Souvlaki|Greece|2
Tzatziki|Greece|2
Spanakopita|Greece|3
Baklava|Turkey|2
Kebab (döner)|Turkey|1
Turkish delight (lokum)|Turkey|1
Couscous|North Africa (Maghreb)|9
Tagine|Morocco|1
Harira|Morocco|3
Jollof rice|West Africa (Nigeria/Ghana/Senegal)|9
Bobotie|South Africa|3
Biltong|South Africa|2
Bunny chow|South Africa|3
Injera|Ethiopia|2
Ceviche|Peru|2
Feijoada|Brazil|2
Pão de queijo|Brazil|3
Empanadas|Argentina (and Spain)|9
Asado|Argentina|2
Tacos|Mexico|1
Guacamole|Mexico|1
Enchiladas|Mexico|1
Mole poblano|Mexico|3
Tamales|Mexico|2
Chiles en nogada|Mexico|4
Jerk chicken|Jamaica|1
Ackee and saltfish|Jamaica|2
Poutine|Canada|1
Butter tarts|Canada|3
Nanaimo bar|Canada|3
Gumbo|United States (Louisiana)|2
Jambalaya|United States (Louisiana)|2
Clam chowder|United States (New England)|2
Pizza margherita|Italy|1
Risotto|Italy|1
Lasagne|Italy|1
Tiramisu|Italy|1
Carbonara|Italy|1
Osso buco|Italy|2
Panna cotta|Italy|2
Arancini|Italy|2
Gnocchi|Italy|2
Pesto|Italy|1
Focaccia|Italy|2
Bouillabaisse|France|2
Coq au vin|France|1
Ratatouille|France|1
Crème brûlée|France|1
Croissant|France|1
Quiche Lorraine|France|1
Cassoulet|France|2
Tarte Tatin|France|2
Boeuf bourguignon|France|1
Soufflé|France|2
Croque monsieur|France|2
Bratwurst|Germany|1
Sauerkraut|Germany|1
Schnitzel (Wiener)|Austria|2
Sachertorte|Austria|2
Apfelstrudel|Austria|2
Black Forest gateau|Germany|1
Pretzel (Brezel)|Germany|1
Goulash|Hungary|1
Pierogi|Poland|2
Borscht|Ukraine|2
Beef Stroganoff|Russia|1
Blini|Russia|2
Smørrebrød|Denmark|3
Gravlax|Scandinavia (Sweden)|9
Swedish meatballs (köttbullar)|Sweden|1
Fondue|Switzerland|1
Rösti|Switzerland|2
Raclette|Switzerland|2
Stamppot|Netherlands|3
Stroopwafel|Netherlands|2
Moules-frites|Belgium|2
Waffles (Liège)|Belgium|2
Pastel de nata|Portugal|2
Bacalhau|Portugal|2
Haggis|Scotland|1
Cullen skink|Scotland|2
Cranachan|Scotland|3
Welsh rarebit|Wales|2
Bara brith|Wales|3
Cawl|Wales|3
Irish stew|Ireland|1
Colcannon|Ireland|2
Soda bread|Ireland|2
Cornish pasty|England|1
Yorkshire pudding|England|1
Lancashire hotpot|England|1
Toad in the hole|England|1
Bakewell tart|England|2
Eccles cake|England|2
Spotted dick|England|2
Eton mess|England|1
Pavlova|New Zealand (or Australia)|9
Lamington|Australia|2
Vegemite on toast|Australia|1
Anzac biscuits|Australia and New Zealand|9
Hāngī|New Zealand|3
Poke|United States (Hawaii)|2
Khachapuri|Georgia (country)|3
Plov|Uzbekistan|3
Shakshuka|Tunisia (North Africa)|9
Kibbeh|Lebanon (Levant)|9
Tabbouleh|Lebanon|2
Fattoush|Lebanon|3
Mansaf|Jordan|3
Kofta|Middle East (and South Asia)|9
""", 3)
for dish, country, d in dishes:
    if d == "9":
        continue
    c = country.replace(" (country)", "")
    dd = dish
    if " (" in dd:
        dd = dd[:dd.index(" (")] if dish.split(" (")[0] not in ("Kebab", "Schnitzel", "Waffles", "Pretzel") else dd
    b.add("World Cuisine", int(d), f"From which country does the dish '{dd}' originate?", c)

cheeses = table("""
Stilton|England|1
Wensleydale|England|2
Red Leicester|England|1
Double Gloucester|England|2
Cheddar|England|1
Lancashire|England|2
Stinking Bishop|England|3
Caerphilly|Wales|2
Parmesan (Parmigiano-Reggiano)|Italy|1
Mozzarella|Italy|1
Gorgonzola|Italy|1
Ricotta|Italy|2
Mascarpone|Italy|2
Pecorino Romano|Italy|2
Taleggio|Italy|3
Brie|France|1
Camembert|France|1
Roquefort|France|1
Comté|France|2
Reblochon|France|3
Munster|France|3
Gruyère|Switzerland|2
Emmental|Switzerland|2
Edam|Netherlands|1
Gouda|Netherlands|1
Feta|Greece|1
Halloumi|Cyprus|1
Manchego|Spain|1
Havarti|Denmark|3
Danish Blue (Danablu)|Denmark|2
Jarlsberg|Norway|2
Paneer|India|2
Queso fresco|Mexico|3
""", 3)
for ch, c, d in cheeses:
    b.add("Cheese", int(d), f"In which country did {ch} cheese originate?", c)

drinks = table("""
Drinks|1|Which spirit is the main ingredient of a mojito?|White rum
Drinks|1|Which spirit is the main ingredient of a margarita?|Tequila
Drinks|1|Which spirit is the main ingredient of a martini?|Gin (or vodka)
Drinks|1|Which spirit is used in a Moscow Mule?|Vodka
Drinks|1|Which spirit is used in a Cosmopolitan?|Vodka (citron)
Drinks|2|Which spirit is used in a Negroni, along with Campari and vermouth?|Gin
Drinks|2|Which spirit is used in a Manhattan?|Whiskey (rye or bourbon)
Drinks|2|Which spirit is used in an Old Fashioned?|Whiskey (bourbon or rye)
Drinks|2|Which spirit is used in a caipirinha?|Cachaça
Drinks|2|Which spirit is used in a pisco sour?|Pisco
Drinks|2|Which spirit is used in a daiquiri?|Rum
Drinks|2|Which spirit is used in a piña colada?|Rum
Drinks|2|Which spirit is used in a Bloody Mary?|Vodka
Drinks|2|Which spirit is used in a Tom Collins?|Gin
Drinks|2|Which spirit is used in a Mai Tai?|Rum
Drinks|2|Which spirit is used in a Dark 'n' Stormy?|Dark rum
Drinks|2|Which spirit is used in a White Russian?|Vodka
Drinks|2|What is added to a Black Russian to make a White Russian?|Cream
Drinks|2|Which Italian aperitif and prosecco make an Aperol Spritz?|Aperol
Drinks|2|Which cocktail is made with champagne and orange juice?|Mimosa (Buck's Fizz)
Drinks|2|Which cocktail is made with prosecco and peach purée?|Bellini
Drinks|2|In which Venice bar was the Bellini invented?|Harry's Bar
Drinks|2|Which cocktail is made with champagne and a sugar cube soaked in bitters?|Champagne cocktail
Drinks|2|Which cocktail combines champagne and crème de cassis?|Kir Royale
Drinks|2|Which cocktail combines gin, lemon juice, sugar and soda?|Tom Collins
Drinks|2|Which spirit is distilled from the blue agave plant?|Tequila
Drinks|2|Which spirit is made from sugar cane or molasses?|Rum
Drinks|2|Which spirit is flavoured with juniper berries?|Gin
Drinks|2|Which spirit is distilled from fermented grain or potatoes and is traditionally colourless?|Vodka
Drinks|2|Which spirit is distilled from wine?|Brandy
Drinks|2|Which French brandy comes from a town in the Charente region?|Cognac
Drinks|2|Which French brandy is made from apples in Normandy?|Calvados
Drinks|2|Which anise-flavoured spirit is nicknamed "the green fairy"?|Absinthe
Drinks|2|Which anise-flavoured spirit is drunk in Greece?|Ouzo
Drinks|2|Which anise-flavoured drink is popular in Turkey?|Rakı
Drinks|2|Which anise-flavoured aperitif is popular in the south of France?|Pastis
Drinks|2|Which Japanese alcoholic drink is made from fermented rice?|Sake
Drinks|2|Which Korean spirit is the world's best-selling liquor by volume?|Soju
Drinks|2|Which Mexican spirit is made from agave and often smoky?|Mezcal
Drinks|2|Which Brazilian spirit is made from fresh sugar cane juice?|Cachaça
Drinks|2|Which Scandinavian spirit is flavoured with caraway or dill?|Aquavit
Drinks|2|Which Italian liqueur is made from lemons?|Limoncello
Drinks|2|Which Italian liqueur tastes of almonds?|Amaretto
Drinks|2|Which Italian liqueur tastes of hazelnuts?|Frangelico
Drinks|2|Which Italian liqueur tastes of aniseed and is served with coffee beans?|Sambuca
Drinks|2|Which Irish liqueur is made with cream and whiskey?|Baileys Irish Cream
Drinks|2|Which Mexican liqueur tastes of coffee?|Kahlúa
Drinks|2|Which French orange liqueur is used in Crêpes Suzette?|Grand Marnier (or Cointreau)
Drinks|2|Which Scotch whisky liqueur is flavoured with honey and herbs?|Drambuie
Drinks|2|Which German herbal liqueur has a stag on its label?|Jägermeister
Drinks|2|Which Dutch liqueur is made with eggs?|Advocaat
Drinks|2|What is a "snowball" cocktail made from?|Advocaat and lemonade
Drinks|2|Which fortified wine comes from Jerez in Spain?|Sherry
Drinks|2|Which fortified wine comes from the Douro Valley in Portugal?|Port
Drinks|2|Which fortified wine comes from a Portuguese Atlantic island?|Madeira
Drinks|2|Which fortified wine comes from Sicily?|Marsala
Drinks|2|Which aromatised fortified wine is used in a martini?|Vermouth
Drinks|2|Which sparkling wine comes from the Champagne region of France?|Champagne
Drinks|2|Which Italian sparkling wine comes from the Veneto?|Prosecco
Drinks|2|Which Spanish sparkling wine is made in Catalonia?|Cava
Drinks|2|Which grape is Champagne mainly made from, alongside Pinot Noir and Pinot Meunier?|Chardonnay
Drinks|2|Which French region produces Chablis?|Burgundy
Drinks|2|Which French region produces Médoc and Saint-Émilion?|Bordeaux
Drinks|2|Which French region produces Sancerre and Vouvray?|Loire Valley
Drinks|2|Which French region produces Châteauneuf-du-Pape?|Rhône Valley
Drinks|2|Which Italian region produces Chianti?|Tuscany
Drinks|2|Which Italian region produces Barolo?|Piedmont
Drinks|2|Which Spanish region is famous for red wine from Tempranillo grapes?|Rioja
Drinks|2|Which Hungarian sweet wine is called the "wine of kings"?|Tokaji
Drinks|2|Which grape variety is Argentina most famous for?|Malbec
Drinks|2|Which grape variety is New Zealand's Marlborough region famous for?|Sauvignon Blanc
Drinks|2|Which grape variety is South Africa's signature red, a cross of Pinot Noir and Cinsault?|Pinotage
Drinks|2|Which grape variety is Australia's most famous red?|Shiraz
Drinks|2|Which German white grape is famous in the Mosel?|Riesling
Drinks|2|What is the term for the year a wine's grapes were harvested?|Vintage
Drinks|2|What is the name for a wine expert who serves in a restaurant?|Sommelier
Drinks|2|What is the study of wine called?|Oenology
Drinks|2|What is the name for a bottle of champagne holding 1.5 litres?|Magnum
Drinks|2|What is the name for a champagne bottle holding 3 litres?|Jeroboam
Drinks|2|What is the name for a champagne bottle holding 15 litres?|Nebuchadnezzar
Drinks|2|What does "Brut" on a champagne label mean?|Dry
Drinks|2|Which beer style is pale, bottom-fermented and named after a Czech city?|Pilsner
Drinks|2|Which dark beer style is associated with Guinness?|Stout
Drinks|2|In which city is Guinness brewed at St James's Gate?|Dublin
Drinks|2|What does IPA stand for?|India Pale Ale
Drinks|2|What is the main grain used in making most beer?|Barley
Drinks|2|Which plant's flowers give beer its bitterness?|Hops
Drinks|2|What is the name for a beer festival held every autumn in Munich?|Oktoberfest
Drinks|2|What is the German beer purity law of 1516 called?|Reinheitsgebot
Drinks|2|Which beers are brewed by Trappist monks?|Trappist beers
Drinks|2|Which country is famous for lambic and Trappist beers?|Belgium
Drinks|2|What is a mixture of beer and lemonade called in the UK?|Shandy
Drinks|2|What is a mixture of lager and cider called?|Snakebite
Drinks|2|What is a mixture of Guinness and champagne called?|Black Velvet
Drinks|2|What alcoholic drink is made from fermented apples?|Cider
Drinks|2|What alcoholic drink is made from fermented pears?|Perry
Drinks|2|What alcoholic drink is made from fermented honey?|Mead
Drinks|2|What is the main ingredient of Scotch whisky?|Malted barley
Drinks|2|What is the minimum age for Scotch whisky?|Three years
Drinks|2|What grain must make up at least 51% of bourbon?|Corn (maize)
Drinks|2|In which US state is most bourbon made?|Kentucky
Drinks|2|How is "whisky" usually spelled in Ireland and the USA?|Whiskey
Drinks|2|Which Scottish island is famous for peaty whiskies like Laphroaig and Lagavulin?|Islay
Drinks|2|Which Scottish region on the River Spey has the most whisky distilleries?|Speyside
Drinks|2|What is the tea made from fermented leaves called in China — black tea?|Hong cha (red tea)
Drinks|2|Which type of tea is made from powdered green tea leaves?|Matcha
Drinks|2|Which black tea is flavoured with bergamot oil?|Earl Grey
Drinks|2|Which Indian region gives its name to a famous tea known as "the champagne of teas"?|Darjeeling
Drinks|2|Which Indian state is the largest tea-growing region in the world?|Assam
Drinks|2|Which island's tea was formerly named after its colonial name?|Ceylon (Sri Lanka)
Drinks|2|Which South African herbal tea is called "red bush"?|Rooibos
Drinks|2|Which Chinese tea is partially oxidised and means "black dragon"?|Oolong
Drinks|2|Which South American drink is sipped from a gourd through a metal straw?|Yerba mate
Drinks|2|Which Indian spiced tea is made with milk?|Masala chai
Drinks|2|Which Taiwanese drink contains tapioca pearls?|Bubble tea
Drinks|2|Which fermented tea drink is made with a SCOBY?|Kombucha
Drinks|2|Which coffee drink is a shot of espresso with a little foamed milk?|Macchiato
Drinks|2|Which coffee drink is espresso with steamed milk and a thick layer of foam?|Cappuccino
Drinks|2|Which coffee drink is espresso with lots of steamed milk?|Latte
Drinks|2|Which coffee drink is espresso diluted with hot water?|Americano
Drinks|2|Which coffee drink is espresso with chocolate and milk?|Mocha
Drinks|2|Which coffee drink is a double shot of espresso with microfoam, from Australia/New Zealand?|Flat white
Drinks|2|Which Italian dessert is a scoop of ice cream "drowned" in espresso?|Affogato
Drinks|2|Which coffee drink contains whiskey, sugar and cream?|Irish coffee
Drinks|2|Which two main species of coffee bean are most widely grown?|Arabica and Robusta
Drinks|2|Which country is the largest producer of coffee?|Brazil
Drinks|2|In which country is the legend of the goatherd Kaldi discovering coffee set?|Ethiopia
Drinks|2|Which Indonesian coffee is made from beans eaten and excreted by civets?|Kopi luwak
Drinks|2|Which soft drink was invented by pharmacist John Pemberton in 1886?|Coca-Cola
Drinks|2|Which soft drink was invented in North Carolina and named after a digestive enzyme?|Pepsi
Drinks|2|Which Scottish soft drink is advertised as "made from girders"?|Irn-Bru
Drinks|2|Which soft drink's name comes from "seven" and its original lithium content?|7 Up
Drinks|2|Which British soft drink was originally called "Glucozade"?|Lucozade
Drinks|2|Which energy drink's name comes from a Thai drink called Krating Daeng?|Red Bull
Drinks|2|What is tonic water flavoured with?|Quinine
Food Facts|2|What is the main ingredient of guacamole?|Avocado
Food Facts|2|What is the main ingredient of hummus?|Chickpeas
Food Facts|2|What is the main ingredient of baba ganoush?|Aubergine (eggplant)
Food Facts|2|What is the main ingredient of falafel?|Chickpeas (or fava beans)
Food Facts|2|What is the main ingredient of tahini?|Sesame seeds
Food Facts|2|What is the main ingredient of pesto alla genovese?|Basil
Food Facts|2|What is the main ingredient of tapenade?|Olives
Food Facts|2|What is the main ingredient of borscht?|Beetroot
Food Facts|2|What is the main ingredient of gazpacho?|Tomatoes
Food Facts|2|What is the main ingredient of dal?|Lentils (or split pulses)
Food Facts|2|What is the main ingredient of tofu?|Soya beans
Food Facts|2|What is the main ingredient of polenta?|Cornmeal (maize)
Food Facts|2|What is the main ingredient of couscous?|Semolina (durum wheat)
Food Facts|2|What is the main ingredient of risotto?|Rice (arborio)
Food Facts|2|What is the main ingredient of a Spanish omelette, besides eggs?|Potatoes
Food Facts|2|What is the main ingredient of marzipan?|Almonds
Food Facts|2|What is the main ingredient of meringue?|Egg whites and sugar
Food Facts|2|What is the main ingredient of a soufflé that makes it rise?|Beaten egg whites
Food Facts|2|What is the main ingredient of mayonnaise, besides oil?|Egg yolk
Food Facts|2|What are the main ingredients of hollandaise sauce?|Egg yolks, butter and lemon juice
Food Facts|2|What are the main ingredients of béchamel sauce?|Butter, flour and milk
Food Facts|2|What is the name for a mixture of flour and fat used to thicken sauces?|Roux
Food Facts|2|What are the five French "mother sauces"?|Béchamel, velouté, espagnole, hollandaise and tomato
Food Facts|2|What is the French term for having all ingredients prepared before cooking?|Mise en place
Food Facts|2|What is the French term for cooking food in a vacuum-sealed bag in a water bath?|Sous vide
Food Facts|2|What is the French term for vegetables cut into thin matchsticks?|Julienne
Food Facts|2|What is the French term for finely diced onion, carrot and celery?|Mirepoix
Food Facts|2|What is the Italian term for the base of onion, carrot and celery?|Soffritto
Food Facts|2|What is the term for "the holy trinity" of Cajun cooking?|Onion, celery and bell pepper
Food Facts|2|What is the term for briefly boiling vegetables then plunging them into ice water?|Blanching
Food Facts|2|What is the term for cooking food in fat at low temperature, such as duck confit?|Confit
Food Facts|2|What is the term for setting alcohol alight in a pan?|Flambé
Food Facts|2|What is the term for slow cooking in a covered pot with liquid?|Braising
Food Facts|2|What is the term for soaking food in a seasoned liquid before cooking?|Marinating
Food Facts|2|What is the term for a small appetiser served before a meal, "mouth amuser"?|Amuse-bouche
Food Facts|2|What is the Spanish term for small snacks served in bars?|Tapas
Food Facts|2|What is the Basque term for small snacks on bread, often skewered?|Pintxos
Food Facts|2|What is the Italian term for a starter, literally "before the meal"?|Antipasto
Food Facts|2|What is the Middle Eastern term for a selection of small dishes?|Meze
Food Facts|2|What is the Swedish term for a coffee and cake break?|Fika
Food Facts|2|Which spice is the most expensive by weight?|Saffron
Food Facts|2|Which flower is saffron obtained from?|Crocus
Food Facts|2|Which spice gives curry its yellow colour?|Turmeric
Food Facts|2|Which spice comes from the inner bark of a tree?|Cinnamon
Food Facts|2|Which spice is the dried flower bud of a tree?|Clove
Food Facts|2|Which two spices come from the same fruit, the seed and its covering?|Nutmeg and mace
Food Facts|2|Which spice is made from dried, ground red peppers and is common in Hungarian food?|Paprika
Food Facts|2|Which spice is known as "Jamaica pepper"?|Allspice
Food Facts|2|Which spice is a star-shaped fruit used in Chinese five-spice?|Star anise
Food Facts|2|Which herb is used in the classic Italian Caprese salad?|Basil
Food Facts|2|Which herb is traditionally served with lamb in mint sauce?|Mint
Food Facts|2|Which herb tastes of aniseed and is common in French cooking?|Tarragon
Food Facts|2|What do Americans call fresh coriander leaves?|Cilantro
Food Facts|2|Which herb is the main ingredient of tabbouleh?|Parsley
Food Facts|2|Which herbs make up a "bouquet garni" traditionally?|Thyme, parsley and bay leaf
Food Facts|2|Which herb mixture comes from Provence?|Herbes de Provence
Food Facts|2|Which Middle Eastern spice blend contains thyme, sumac and sesame?|Za'atar
Food Facts|2|Which North African chilli paste is made with roasted red peppers?|Harissa
Food Facts|2|Which Indian spice blend means "hot spices"?|Garam masala
Food Facts|2|Which Japanese green paste is traditionally served with sushi?|Wasabi
Food Facts|2|Which Japanese pickled ginger is served with sushi?|Gari
Food Facts|2|Which seaweed is used to wrap sushi rolls?|Nori
Food Facts|2|Which Japanese savoury taste is the "fifth taste"?|Umami
Food Facts|2|Which Japanese fish can be deadly if prepared wrongly?|Fugu (pufferfish)
Food Facts|2|Which Japanese beef is famous for its marbling?|Wagyu (Kobe)
Food Facts|2|Which Korean fermented chilli paste is used in bibimbap?|Gochujang
Food Facts|2|Which Thai sauce is made from fermented fish?|Fish sauce (nam pla)
Food Facts|2|Which Chinese sauce is made from fermented soybeans and is sweet and dark, used for duck?|Hoisin sauce
Food Facts|2|Which English sauce contains anchovies and tamarind?|Worcestershire sauce
Food Facts|2|In which English city was Worcestershire sauce first made?|Worcester
Food Facts|2|Which Mexican sauce is made with chocolate and chillies?|Mole
Food Facts|2|Which Argentine sauce is made with parsley, garlic, vinegar and oil?|Chimichurri
Food Facts|2|Which Greek sauce is made with yoghurt, cucumber and garlic?|Tzatziki
Food Facts|2|Which Indian condiment is made from yoghurt and cucumber?|Raita
Food Facts|2|Which Italian dessert's name means "pick me up"?|Tiramisu
Food Facts|2|Which Italian dessert's name means "cooked cream"?|Panna cotta
Food Facts|2|Which Italian ice dessert is made in Sicily from sugar and fruit?|Granita
Food Facts|2|Which Italian ice cream is denser than standard ice cream?|Gelato
Food Facts|2|Which Italian Christmas bread contains candied fruit?|Panettone
Food Facts|2|Which German Christmas bread is dusted with icing sugar?|Stollen
Food Facts|2|Which French Christmas cake looks like a log?|Bûche de Noël
Food Facts|2|Which French pastry is filled with cream and topped with chocolate icing, long shaped?|Éclair
Food Facts|2|Which French pastry is a tower of cream puffs?|Croquembouche
Food Facts|2|Which French biscuit is made from almond flour and filled with ganache?|Macaron
Food Facts|2|Which French small sponge cake is shaped like a shell?|Madeleine
Food Facts|2|Which French author made the madeleine famous in literature?|Marcel Proust
Food Facts|2|Which Austrian cake is named after a hotel in Vienna?|Sachertorte
Food Facts|2|Which British cake is named after a queen and filled with jam and cream?|Victoria sponge
Food Facts|2|Which British cake has a pink-and-yellow chequered pattern?|Battenberg
Food Facts|2|Which British cake is made with dried fruit and a marzipan layer, for Easter?|Simnel cake
Food Facts|2|Which British pudding is made from layers of sponge, custard, fruit and cream?|Trifle
Food Facts|2|Which British dessert is made from bread, butter, dried fruit and custard?|Bread and butter pudding
Food Facts|2|Which British pudding is a steamed suet pudding with currants?|Spotted dick
Food Facts|2|Which British pudding is a rolled suet pudding with jam?|Jam roly-poly
Food Facts|2|Which British dessert is made from sweetened fruit topped with crumbly flour and butter?|Crumble
Food Facts|2|Which British dessert is made from meringue, strawberries and cream, named after a school?|Eton mess
Food Facts|2|Which British dessert has a sticky date sponge with toffee sauce?|Sticky toffee pudding
Food Facts|2|Which British dessert is a pie made with treacle and breadcrumbs?|Treacle tart
Food Facts|2|Which American dessert is a baked custard on a crust, often flavoured with key limes?|Key lime pie
Food Facts|2|Which American pie is traditionally eaten at Thanksgiving?|Pumpkin pie
Food Facts|2|Which American dessert is made with graham crackers, chocolate and marshmallow?|S'mores
Food Facts|2|Which Australian dessert is a meringue topped with cream and fruit?|Pavlova
Food Facts|2|Which ballerina was the pavlova named after?|Anna Pavlova
Food Facts|2|Which peach dessert was named after the opera singer Nellie Melba?|Peach Melba
Food Facts|2|Which flambéed dessert is made from bananas, butter and rum?|Bananas Foster
Food Facts|2|Which Spanish dessert is a fried dough stick dipped in chocolate?|Churros
Food Facts|2|Which Portuguese custard tart originated in Belém?|Pastel de nata
Food Facts|2|Which Middle Eastern pastry is made with filo, nuts and honey?|Baklava
Food Facts|2|Which Indian dessert is made of fried milk balls in syrup?|Gulab jamun
Food Facts|2|Which Indian frozen dessert is denser than ice cream?|Kulfi
Food Facts|2|Which Japanese dessert is a sweet rice cake?|Mochi
Food Facts|2|Which Brazilian sweet is made from condensed milk and cocoa, rolled in sprinkles?|Brigadeiro
Food Facts|2|What is the national dish of Scotland?|Haggis
Food Facts|2|What is the national dish of Spain, often said to be?|Paella
Food Facts|2|What is the national dish of Hungary?|Goulash
Food Facts|2|What is the national dish of Peru?|Ceviche
Food Facts|2|What is the national dish of Brazil?|Feijoada
Food Facts|2|What is the national dish of Jamaica?|Ackee and saltfish
Food Facts|2|What is the national dish of South Korea, a fermented vegetable dish?|Kimchi
Food Facts|2|What is the national dish of Austria?|Wiener schnitzel
Food Facts|2|What is the national dish of Switzerland, often said to be?|Fondue (or rösti)
Food Facts|2|What is the national dish of Canada, often said to be?|Poutine
Food Facts|2|What is the national dish of Vietnam, often said to be?|Pho
Food Facts|2|What is the national dish of Mexico, a sauce?|Mole
Food Facts|2|What is the national dish of Wales?|Cawl
Food Facts|2|What is the national dish of Ireland, often said to be?|Irish stew
Food Facts|2|Which dish did Foreign Secretary Robin Cook call "a true British national dish" in 2001?|Chicken tikka masala
Food Facts|2|Which British dish is made of sausages in Yorkshire pudding batter?|Toad in the hole
Food Facts|2|Which British dish is made of leftover potatoes and cabbage fried together?|Bubble and squeak
Food Facts|2|Which British dish is minced beef topped with mashed potato?|Cottage pie
Food Facts|2|Which British dish is minced lamb topped with mashed potato?|Shepherd's pie
Food Facts|2|Which British dish is a boiled egg wrapped in sausage meat and breadcrumbs?|Scotch egg
Food Facts|2|Which London department store claims to have invented the Scotch egg?|Fortnum & Mason
Food Facts|2|Which British dish is beef cooked in pastry, named after a duke?|Beef Wellington
Food Facts|2|Which British dish is smoked haddock, rice and eggs, from colonial India?|Kedgeree
Food Facts|2|Which Welsh dish is a seaweed purée often eaten with cockles?|Laverbread
Food Facts|2|Which Scottish dish of mashed potato and turnip accompanies haggis?|Neeps and tatties
Food Facts|2|Which Northern Irish fry-up includes soda bread and potato bread?|Ulster fry
Food Facts|2|Which Yorkshire cake is made with oatmeal and black treacle?|Parkin
Food Facts|2|Which British sandwich chain was founded by Julian Metcalfe and Sinclair Beecham?|Pret A Manger
Food Facts|2|Which fruit is a cross between a grapefruit and a tangerine?|Ugli fruit (tangelo)
Food Facts|2|Which fruit is a cross between a raspberry and a blackberry?|Loganberry (or tayberry)
Food Facts|2|Which fruit has varieties called Hass and Fuerte?|Avocado
Food Facts|2|Which fruit has varieties called Cavendish?|Banana
Food Facts|2|Which fruit has varieties called Conference and Comice?|Pear
Food Facts|2|Which fruit has varieties called Bramley and Granny Smith?|Apple
Food Facts|2|Which fruit has varieties called Victoria?|Plum
Food Facts|2|Which fruit has a spiky, strong-smelling husk and is banned on Singapore's public transport?|Durian
Food Facts|2|Which red fruit has a crown of leaves and sweet white flesh dotted with black seeds, "dragon fruit"?|Pitaya
Food Facts|2|Which fruit is dried to make prunes?|Plums
Food Facts|2|Which fruit is dried to make raisins?|Grapes
Food Facts|2|Which fruit is dried to make sultanas?|White (green) grapes
Food Facts|2|Which nut is used to make marzipan?|Almond
Food Facts|2|Which nut grows underground?|Peanut
Food Facts|2|Which nut is a key ingredient of Nutella?|Hazelnut
Food Facts|2|Which nut is native to Australia?|Macadamia
Food Facts|2|Which nut grows on the largest trees in the Amazon rainforest?|Brazil nut
Food Facts|2|Which nut is surrounded by a toxic shell and grows on the end of a fruit called an "apple"?|Cashew
Food Facts|2|Which vegetable is also known as an eggplant?|Aubergine
Food Facts|2|Which vegetable is also known as zucchini?|Courgette
Food Facts|2|Which vegetable is also known as rutabaga, or "neeps" in Scotland?|Swede
Food Facts|2|Which vegetable is also known as a garbanzo bean?|Chickpea
Food Facts|2|Which vegetable is also known as ladies' fingers?|Okra
Food Facts|2|Which vegetable's Jerusalem variety is related to the sunflower?|Artichoke
Food Facts|2|Which vegetable has varieties called King Edward and Maris Piper?|Potato
Food Facts|2|Which potato variety is the UK's most popular chipping potato?|Maris Piper
Food Facts|2|Which vegetable is the main ingredient of sauerkraut?|Cabbage
Food Facts|2|Which vegetable is the main ingredient of vichyssoise, with potatoes?|Leeks
Food Facts|2|Which vegetable was rare in Europe until brought from South America by the Spanish in the 1500s?|Potato
Food Facts|2|In which country did the potato originate?|Peru (Andes)
Food Facts|2|What is the most consumed meat in the world?|Pork
Food Facts|2|Which animal does venison come from?|Deer
Food Facts|2|Which animal does veal come from?|Calf
Food Facts|2|Which animal does mutton come from?|Adult sheep
Food Facts|2|Which animal is used to make foie gras?|Duck or goose
Food Facts|2|What are fish eggs called when salted, especially from sturgeon?|Caviar
Food Facts|2|Which fish is used in traditional Japanese "unagi"?|Eel
Food Facts|2|Which fish is used to make kippers?|Herring
Food Facts|2|Which fish is used in traditional British fish and chips most commonly?|Cod (or haddock)
Food Facts|2|Which fish is smoked to make an Arbroath smokie?|Haddock
Food Facts|2|Which fish is used in a Caesar salad dressing?|Anchovy
Food Facts|2|Which fish is used in a salade niçoise?|Tuna (and anchovies)
Food Facts|2|Which shellfish is used to make moules marinière?|Mussels
Food Facts|2|Which shellfish is used in Thermidor?|Lobster
Food Facts|2|Which shellfish is a Dublin Bay prawn?|Langoustine (scampi)
Food Facts|2|Which Morecambe Bay delicacy is served potted in butter?|Shrimps
Food Facts|2|Which Italian ham is dry-cured and comes from Parma?|Prosciutto di Parma
Food Facts|2|Which Spanish ham comes from black Iberian pigs?|Jamón ibérico
Food Facts|2|Which spicy Spanish sausage is coloured with paprika?|Chorizo
Food Facts|2|Which Italian sausage is a large, fine-textured pork sausage from Bologna?|Mortadella
Food Facts|2|Which spicy Italian-American salami is a popular pizza topping?|Pepperoni
Food Facts|2|Which British sausage is coiled and originally from Cumbria?|Cumberland sausage
Food Facts|2|What is black pudding mainly made from?|Pig's blood (and oatmeal)
Food Facts|2|Which Lancashire town is famous for black pudding?|Bury
Food Facts|2|Which Northern English food is a "Barnsley chop"?|Lamb chop
Food Facts|2|Which shape of pasta means "little tongues"?|Linguine
Food Facts|2|Which shape of pasta means "little worms"?|Vermicelli
Food Facts|2|Which shape of pasta means "butterflies" (bow ties)?|Farfalle
Food Facts|2|Which shape of pasta means "little ears"?|Orecchiette
Food Facts|2|Which shape of pasta means "quills" or "pens"?|Penne
Food Facts|2|Which shape of pasta means "little strings"?|Spaghetti
Food Facts|2|Which shape of pasta means "little ribbons"?|Fettuccine
Food Facts|2|Which shape of pasta is shaped like rice grains?|Orzo
Food Facts|2|Which shape of pasta is tubular with ridges, named after "large tubes"?|Rigatoni
Food Facts|2|Which stuffed pasta is shaped like a navel?|Tortellini
Food Facts|2|Which spiral pasta shape means "little spindles"?|Fusilli
Food Facts|2|Which Italian sauce is made with eggs, cheese, pancetta and pepper?|Carbonara
Food Facts|2|Which Italian sauce is named after "whores" and contains olives, capers and anchovies?|Puttanesca
Food Facts|2|Which Italian sauce from Bologna is meat-based?|Ragù (bolognese)
Food Facts|2|Which spicy Italian tomato sauce means "angry"?|Arrabbiata
Food Facts|2|Which Roman pasta dish contains just cheese and pepper?|Cacio e pepe
Food Facts|2|Which pizza is topped with tomato, mozzarella and basil to represent the Italian flag?|Margherita
Food Facts|2|In which Italian city was pizza margherita created?|Naples
Food Facts|2|Which pizza is folded in half to make a turnover?|Calzone
Food Facts|2|Which "pizza" topping is controversially said to come from Canada (invented by a Greek-Canadian)?|Pineapple (Hawaiian)
Food Facts|2|Which US city is famous for deep-dish pizza?|Chicago
Food Facts|2|Which sandwich is named after an 18th-century English earl?|Sandwich
Food Facts|2|Which sandwich contains bacon, lettuce and tomato?|BLT
Food Facts|2|Which American sandwich contains corned beef, Swiss cheese, sauerkraut and Russian dressing on rye?|Reuben
Food Facts|2|Which New Orleans sandwich is named for poor striking workers?|Po' boy
Food Facts|2|Which Philadelphia sandwich contains sliced steak and melted cheese?|Philly cheesesteak
Food Facts|2|Which French sandwich is ham and cheese with an egg on top?|Croque madame
Food Facts|2|Which Cuban-American sandwich contains roast pork, ham, Swiss cheese, pickles and mustard?|Cubano
Food Facts|2|Which Vietnamese sandwich is served in a baguette?|Bánh mì
Food Facts|2|Which Middle Eastern bread is a hollow flatbread?|Pitta
Food Facts|2|Which Indian bread is cooked in a tandoor oven?|Naan
Food Facts|2|Which Indian unleavened flatbread is cooked on a griddle?|Chapati (roti)
Food Facts|2|Which Indian fried bread puffs up into a ball?|Puri
Food Facts|2|Which Mexican flatbread is made from corn or wheat?|Tortilla
Food Facts|2|Which Italian flat oven-baked bread is topped with olive oil and herbs?|Focaccia
Food Facts|2|Which Italian bread's name means "slipper"?|Ciabatta
Food Facts|2|Which Jewish braided bread is eaten on the Sabbath?|Challah
Food Facts|2|Which Jewish ring-shaped bread is boiled before baking?|Bagel
Food Facts|2|Which French bread's name means "wand" or "stick"?|Baguette
Food Facts|2|Which French enriched bread contains eggs and butter?|Brioche
Food Facts|2|Which rye bread is dark and dense from Germany?|Pumpernickel
Food Facts|2|Which bread is made from a fermented starter culture rather than commercial yeast?|Sourdough
Food Facts|2|What is the name for a Scottish shortbread-like biscuit made from oats?|Oatcake
Food Facts|2|Which British teatime treat is served with clotted cream and jam?|Scone
Food Facts|2|In Devon, which goes on a scone first, jam or cream?|Cream
Food Facts|2|In Cornwall, which goes on a scone first, jam or cream?|Jam
Food Facts|2|Which county is famous for clotted cream, alongside Devon?|Cornwall
Food Facts|2|Which British biscuit is named after an Italian revolutionary?|Garibaldi
Food Facts|2|Which British biscuit's name means "digesting" and was thought to aid digestion?|Digestive
Food Facts|2|Which British biscuit is a sandwich biscuit with a chocolate cream filling, named after a fanciful ornate building?|Bourbon
Food Facts|2|Which British cake bar has a biscuit base, orange jelly and chocolate top?|Jaffa Cake
Food Facts|2|Which chocolate bar's name comes from a planet, made by a company founded by Frank Mars?|Mars bar
Food Facts|2|Which chocolate bar was originally called "Marathon" in the UK?|Snickers
Food Facts|2|Which chocolate bar was originally called "Opal Fruits" — Starburst?|-
Food Facts|2|Which chewy sweets were originally called "Opal Fruits" in the UK?|Starburst
Food Facts|2|Which chocolate bar was originally called "Raider" in parts of Europe?|Twix
Food Facts|2|Which Swiss chocolate is shaped like a triangular prism?|Toblerone
Food Facts|2|Which mountain inspired the shape of Toblerone?|The Matterhorn
Food Facts|2|Which English city is home to Cadbury World?|Birmingham (Bournville)
Food Facts|2|Which English city was home to Rowntree's, makers of KitKat?|York
Food Facts|2|Which Italian company makes Nutella?|Ferrero
Food Facts|2|What type of chocolate contains no cocoa solids?|White chocolate
Food Facts|2|What is the name of the tree whose seeds produce chocolate?|Cacao
Food Facts|2|Which ancient civilisation drank chocolate as a bitter drink?|The Aztecs (and Maya)
Food Facts|2|Which fast-food chain was founded by the McDonald brothers in San Bernardino?|McDonald's
Food Facts|2|Which fast-food chain was founded by Colonel Harland Sanders?|KFC
Food Facts|2|How many herbs and spices are in KFC's original recipe, according to the company?|11
Food Facts|2|What is McDonald's best-known burger with two patties and a special sauce?|Big Mac
Food Facts|2|Which fast-food chain's mascot is a man with a crown?|Burger King
Food Facts|2|Which fast-food chain is famous for the "Whopper"?|Burger King
Food Facts|2|Which American fast-food chain is famous for "Frosty" desserts and square burgers?|Wendy's
Food Facts|2|Which British bakery chain is famous for its sausage rolls?|Greggs
Food Facts|2|In which British city was Greggs founded?|Newcastle upon Tyne
Food Facts|2|Which US company makes Pop-Tarts and Corn Flakes?|Kellogg's
Food Facts|2|Which British breakfast spread is a yeast extract with the slogan "Love it or hate it"?|Marmite
Food Facts|2|Which British condiment is a brown sauce named after the Houses of Parliament?|HP Sauce
Food Facts|2|Which tinned food company is famous for "57 varieties"?|Heinz
Food Facts|2|Which British breakfast cereal is a whole-wheat biscuit?|Weetabix
Food Facts|2|What is the main ingredient of porridge?|Oats
Food Facts|2|What is the main ingredient of a full English's "black pudding"? — dup|-
Food Facts|2|Which British cheese is traditionally rolled down Cooper's Hill in Gloucestershire?|Double Gloucester
Food Facts|2|Which French cheese is made in caves in Roquefort-sur-Soulzon?|Roquefort
Food Facts|2|Which milk is used to make Roquefort?|Sheep's milk
Food Facts|2|Which milk is used to make traditional mozzarella di bufala?|Water buffalo milk
Food Facts|2|Which milk is used to make feta?|Sheep's milk (and goat's)
Food Facts|2|Which blue cheese is called "the king of English cheeses"?|Stilton
Food Facts|2|Which village gave its name to Stilton cheese, though it is not made there?|Stilton (Cambridgeshire)
Food Facts|2|Which cheese is traditionally used in a Swiss fondue, with Emmental?|Gruyère
Food Facts|2|Which cheese is made with holes formed by carbon dioxide bubbles?|Emmental
Food Facts|2|Which Greek cheese can be grilled without melting?|Halloumi
Food Facts|2|Which Indian cheese is used in saag paneer?|Paneer
Food Facts|2|What is the name for the enzyme used to curdle milk in cheesemaking?|Rennet
Food Facts|2|Which vitamin are citrus fruits rich in?|Vitamin C
Food Facts|2|Which disease did sailors avoid by eating limes?|Scurvy
Food Facts|2|Which vegetable was historically fed to pilots in WWII "to improve night vision"?|Carrots
Food Facts|2|What is the Scoville scale used to measure?|Spiciness (heat of chillies)
Food Facts|2|Which chemical makes chilli peppers hot?|Capsaicin
Food Facts|2|What is the main sugar found in milk?|Lactose
Food Facts|2|What is the main sugar found in fruit?|Fructose
Food Facts|2|What is the name for the protein in wheat that gives dough elasticity?|Gluten
Food Facts|2|What is the name for the process by which yeast converts sugar to alcohol?|Fermentation
Food Facts|2|What is the name for the browning reaction that gives roasted food flavour?|Maillard reaction
Food Facts|2|What is the name for heating milk to kill bacteria, named after a French scientist?|Pasteurisation
Food Facts|2|Which celebrity chef opened The Fat Duck in Bray?|Heston Blumenthal
Food Facts|2|Which chef is famous for "Kitchen Nightmares" and Hell's Kitchen?|Gordon Ramsay
Food Facts|2|Which chef campaigned to improve school dinners in the UK in 2005?|Jamie Oliver
Food Facts|2|What was Jamie Oliver's TV nickname in his first series?|The Naked Chef
Food Facts|2|Which TV cook co-presented The Great British Bake Off with Paul Hollywood from 2010 to 2016?|Mary Berry
Food Facts|2|Which American cook co-wrote "Mastering the Art of French Cooking" (1961)?|Julia Child
Food Facts|2|Which guide awards stars to restaurants?|The Michelin Guide
Food Facts|2|What is the maximum number of Michelin stars a restaurant can have?|Three
Food Facts|2|Which Danish restaurant was named world's best restaurant several times?|Noma
Food Facts|2|Which Spanish restaurant by Ferran Adrià pioneered molecular gastronomy?|El Bulli
Food Facts|2|Which French cookery school is famous in Paris?|Le Cordon Bleu
""", 4)
for sub, d, q, a in drinks:
    if a == "-" or "dup" in q or "—" in q:
        continue
    b.add(sub, int(d), q, a)

b.write()
