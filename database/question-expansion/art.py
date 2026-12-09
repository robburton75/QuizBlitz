from qlib import Bank, table

b = Bank("art_expansion.csv", "Art")

works = table("""
Mona Lisa|Leonardo da Vinci|1
The Last Supper|Leonardo da Vinci|1
Vitruvian Man|Leonardo da Vinci|2
Lady with an Ermine|Leonardo da Vinci|3
The Starry Night|Vincent van Gogh|1
Sunflowers|Vincent van Gogh|1
The Potato Eaters|Vincent van Gogh|2
Café Terrace at Night|Vincent van Gogh|2
Bedroom in Arles|Vincent van Gogh|2
The Scream|Edvard Munch|1
The Persistence of Memory|Salvador Dalí|1
Guernica|Pablo Picasso|1
Les Demoiselles d'Avignon|Pablo Picasso|2
The Old Guitarist|Pablo Picasso|3
The Weeping Woman|Pablo Picasso|2
Girl with a Pearl Earring|Johannes Vermeer|1
The Milkmaid|Johannes Vermeer|2
View of Delft|Johannes Vermeer|3
The Night Watch|Rembrandt|1
The Anatomy Lesson of Dr. Nicolaes Tulp|Rembrandt|3
The Birth of Venus|Sandro Botticelli|1
Primavera|Sandro Botticelli|2
The Creation of Adam|Michelangelo|1
David (marble statue, 1504)|Michelangelo|1
Pietà (St Peter's Basilica)|Michelangelo|2
The School of Athens|Raphael|2
The Sistine Madonna|Raphael|3
The Kiss (painting, 1908)|Gustav Klimt|1
Portrait of Adele Bloch-Bauer I|Gustav Klimt|2
The Thinker|Auguste Rodin|1
The Kiss (marble sculpture)|Auguste Rodin|2
The Gates of Hell|Auguste Rodin|3
Water Lilies|Claude Monet|1
Impression, Sunrise|Claude Monet|2
Rouen Cathedral series|Claude Monet|3
Bal du moulin de la Galette|Pierre-Auguste Renoir|2
Luncheon of the Boating Party|Pierre-Auguste Renoir|2
Le Déjeuner sur l'herbe|Édouard Manet|2
Olympia|Édouard Manet|2
A Bar at the Folies-Bergère|Édouard Manet|3
The Card Players|Paul Cézanne|2
Mont Sainte-Victoire series|Paul Cézanne|3
A Sunday Afternoon on the Island of La Grande Jatte|Georges Seurat|2
Bathers at Asnières|Georges Seurat|3
The Dance Class|Edgar Degas|2
Little Dancer Aged Fourteen|Edgar Degas|2
Where Do We Come From? What Are We? Where Are We Going?|Paul Gauguin|3
At the Moulin Rouge|Henri de Toulouse-Lautrec|2
The Dance (La Danse)|Henri Matisse|2
The Snail|Henri Matisse|3
The Son of Man|René Magritte|1
The Treachery of Images ("This is not a pipe")|René Magritte|2
Composition with Red, Blue and Yellow|Piet Mondrian|2
Broadway Boogie Woogie|Piet Mondrian|3
The Elephants|Salvador Dalí|3
Swans Reflecting Elephants|Salvador Dalí|3
Lobster Telephone|Salvador Dalí|2
Fountain (urinal, 1917)|Marcel Duchamp|2
Nude Descending a Staircase, No. 2|Marcel Duchamp|3
Composition VIII|Wassily Kandinsky|3
Black Square|Kazimir Malevich|3
The Great Wave off Kanagawa|Katsushika Hokusai|1
American Gothic|Grant Wood|1
Nighthawks|Edward Hopper|1
Christina's World|Andrew Wyeth|2
Whistler's Mother (Arrangement in Grey and Black No. 1)|James McNeill Whistler|2
Campbell's Soup Cans|Andy Warhol|1
Marilyn Diptych|Andy Warhol|2
Whaam!|Roy Lichtenstein|2
Drowning Girl|Roy Lichtenstein|3
No. 5, 1948|Jackson Pollock|3
Blue Poles|Jackson Pollock|3
Balloon Dog|Jeff Koons|2
The Physical Impossibility of Death in the Mind of Someone Living (shark in formaldehyde)|Damien Hirst|2
For the Love of God (diamond skull)|Damien Hirst|2
My Bed|Tracey Emin|2
Angel of the North|Antony Gormley|1
Another Place (iron men on Crosby Beach)|Antony Gormley|2
Girl with Balloon|Banksy|1
Love is in the Bin|Banksy|2
Cloud Gate ("The Bean")|Anish Kapoor|2
ArcelorMittal Orbit|Anish Kapoor|3
Maman (giant spider)|Louise Bourgeois|2
A Bigger Splash|David Hockney|2
Portrait of an Artist (Pool with Two Figures)|David Hockney|3
Mr and Mrs Clark and Percy|David Hockney|3
The Hay Wain|John Constable|1
Salisbury Cathedral from the Bishop's Grounds|John Constable|3
The Fighting Temeraire|J. M. W. Turner|1
Rain, Steam and Speed|J. M. W. Turner|2
The Slave Ship|J. M. W. Turner|3
Mr and Mrs Andrews|Thomas Gainsborough|2
The Blue Boy|Thomas Gainsborough|2
Whistlejacket|George Stubbs|2
The Rake's Progress|William Hogarth|2
Gin Lane|William Hogarth|2
Ophelia|John Everett Millais|2
Bubbles|John Everett Millais|3
The Lady of Shalott|John William Waterhouse|2
The Light of the World|William Holman Hunt|3
Proserpine|Dante Gabriel Rossetti|3
The Arnolfini Portrait|Jan van Eyck|2
Ghent Altarpiece|Jan and Hubert van Eyck|3
The Garden of Earthly Delights|Hieronymus Bosch|2
The Hunters in the Snow|Pieter Bruegel the Elder|2
The Tower of Babel|Pieter Bruegel the Elder|3
The Ambassadors|Hans Holbein the Younger|2
Las Meninas|Diego Velázquez|2
The Rokeby Venus|Diego Velázquez|3
The Third of May 1808|Francisco Goya|2
Saturn Devouring His Son|Francisco Goya|3
The Laughing Cavalier|Frans Hals|2
The Raft of the Medusa|Théodore Géricault|2
Liberty Leading the People|Eugène Delacroix|1
The Death of Marat|Jacques-Louis David|2
Napoleon Crossing the Alps|Jacques-Louis David|2
The Swing|Jean-Honoré Fragonard|2
Wanderer above the Sea of Fog|Caspar David Friedrich|2
The Calling of Saint Matthew|Caravaggio|3
Judith Beheading Holofernes|Artemisia Gentileschi|3
The Tempest|Giorgione|4
Venus of Urbino|Titian|3
The Last Judgment (Sistine Chapel)|Michelangelo|2
The Flagellation of Christ|Piero della Francesca|4
Self-Portrait with Thorn Necklace and Hummingbird|Frida Kahlo|2
The Two Fridas|Frida Kahlo|2
Man at the Crossroads (Rockefeller Center mural)|Diego Rivera|3
The Lovers (1928)|René Magritte|3
The Weeping Woman — dup|-|9
Untitled (Skull), 1981|Jean-Michel Basquiat|3
Number 1A, 1948|Jackson Pollock|4
Flag (1954–55)|Jasper Johns|3
Rabbit (stainless steel)|Jeff Koons|3
Puppy (Guggenheim Bilbao)|Jeff Koons|3
Spiral Jetty|Robert Smithson|3
The Weather Project|Olafur Eliasson|3
Shibboleth (crack in Tate floor)|Doris Salcedo|4
Fallen Fruit — skip|-|9
Bird in Space|Constantin Brâncuși|3
Unique Forms of Continuity in Space|Umberto Boccioni|4
The Burghers of Calais|Auguste Rodin|3
Perseus with the Head of Medusa|Benvenuto Cellini|4
Ecstasy of Saint Teresa|Gian Lorenzo Bernini|3
Apollo and Daphne (sculpture)|Gian Lorenzo Bernini|3
The Three Graces (1814–17)|Antonio Canova|3
King and Queen (sculpture at Shawhead)|Henry Moore|3
Reclining Figure series|Henry Moore|2
Single Form|Barbara Hepworth|3
Nude, Green Leaves and Bust|Pablo Picasso|4
Massacre in Korea|Pablo Picasso|4
""", 3)
for w, artist, d in works:
    if artist == "-" or d == "9":
        continue
    t = w
    sculpt = any(k in w for k in ("statue", "sculpture", "Thinker", "Angel of the North", "Balloon Dog", "Maman", "Cloud Gate", "Little Dancer", "Bird in Space", "Unique Forms", "Burghers", "Perseus", "Ecstasy", "Three Graces", "Reclining Figure", "Single Form", "Rabbit", "Puppy", "Gates of Hell", "Orbit", "Another Place", "Lobster Telephone", "Fountain", "shark", "skull", "Spiral Jetty", "Weather Project", "Shibboleth", "My Bed"))
    if "(" in t and not t.startswith(("Whistler", "The Treachery", "Cloud Gate", "Maman", "Another Place", "The Physical", "For the Love")):
        t = t[:t.index("(")].strip()
    elif t.startswith(("The Physical", "For the Love")):
        t = t[:t.index(" (")]
    kind = "artwork" if sculpt else "painting"
    kind = {"Vitruvian Man": "drawing", "The Great Wave off Kanagawa": "woodblock print", "Campbell's Soup Cans": "artwork", "Marilyn Diptych": "artwork", "The Rake's Progress": "series of paintings", "Gin Lane": "print"}.get(t, kind)
    if "series" in w:
        q = f"Which artist created the '{t}'?"
    else:
        q = f"Which artist created the {kind} '{t}'?"
    b.add("Famous Works", int(d), q, artist)

artists = table("""
Artists|1|Which Dutch post-impressionist cut off part of his own ear?|Vincent van Gogh
Artists|1|Which Spanish artist co-founded Cubism with Georges Braque?|Pablo Picasso
Artists|1|Which Surrealist artist was famous for his upturned moustache?|Salvador Dalí
Artists|1|Which Mexican artist is famous for self-portraits and a monobrow?|Frida Kahlo
Artists|1|Which American pop artist painted soup cans and Marilyn Monroe?|Andy Warhol
Artists|1|Which anonymous street artist comes from Bristol?|Banksy
Artists|1|Which artist painted the ceiling of the Sistine Chapel?|Michelangelo
Artists|2|Which French impressionist painted many pictures of his garden at Giverny?|Claude Monet
Artists|2|Which Impressionist painter is best known for ballet dancers?|Edgar Degas
Artists|2|Which Post-Impressionist painted in Tahiti?|Paul Gauguin
Artists|2|Which artist painted the posters for the Moulin Rouge?|Henri de Toulouse-Lautrec
Artists|2|Which Fauvist painter made late works from cut-out paper shapes?|Henri Matisse
Artists|2|Which Belgian Surrealist painted men in bowler hats?|René Magritte
Artists|2|Which Dutch painter is known for grids of primary colours and black lines?|Piet Mondrian
Artists|2|Which American Abstract Expressionist was nicknamed "Jack the Dripper"?|Jackson Pollock
Artists|2|Which British artist is famous for paintings of swimming pools in California?|David Hockney
Artists|2|Which British artist made a shark preserved in formaldehyde?|Damien Hirst
Artists|2|Which Salford artist painted "matchstick men"?|L. S. Lowry
Artists|2|Which English landscape painter is closely associated with Dedham Vale and Flatford Mill?|John Constable
Artists|2|Which English Romantic painter was known as "the painter of light"?|J. M. W. Turner
Artists|2|Which Russian-born artist is considered a pioneer of abstract art and wrote "Concerning the Spiritual in Art"?|Wassily Kandinsky
Artists|2|Which Austrian Symbolist painter often used gold leaf?|Gustav Klimt
Artists|2|Which Norwegian painter's works deal with anxiety and death?|Edvard Munch
Artists|2|Which Italian Renaissance artist wrote his notes in mirror writing?|Leonardo da Vinci
Artists|2|Which Italian Baroque painter was known for dramatic chiaroscuro and a violent life?|Caravaggio
Artists|2|Which Dutch Golden Age painter made around 40 self-portraits?|Rembrandt
Artists|2|Which Flemish Baroque painter is known for voluptuous nudes?|Peter Paul Rubens
Artists|2|Which Spanish court painter painted Las Meninas?|Diego Velázquez
Artists|2|Which Spanish artist painted the "Black Paintings" on his house walls?|Francisco Goya
Artists|2|Which Dutch artist is known for impossible staircases and tessellations?|M. C. Escher
Artists|2|Which American artist made comic-strip style paintings with Ben-Day dots?|Roy Lichtenstein
Artists|2|Which artist made a "readymade" sculpture from a urinal?|Marcel Duchamp
Artists|2|Which Bulgarian-born artist wrapped the Reichstag with his wife Jeanne-Claude?|Christo
Artists|2|Which Japanese artist is famous for polka dots and "Infinity Mirror Rooms"?|Yayoi Kusama
Artists|2|Which American graffiti-influenced artist co-founded Neo-Expressionism and died in 1988?|Jean-Michel Basquiat
Artists|2|Which American artist painted desert flowers and bones in New Mexico?|Georgia O'Keeffe
Artists|2|Which English artist created the Angel of the North?|Antony Gormley
Artists|2|Which British sculptor is known for large reclining figures?|Henry Moore
Artists|2|Which British sculptor, based in St Ives, was a pioneer of abstract sculpture?|Barbara Hepworth
Artists|2|Which British artist won the Turner Prize in 2003 and works in pottery, appearing as "Claire"?|Grayson Perry
Artists|2|Which British artist made "My Bed" for the 1999 Turner Prize show?|Tracey Emin
Artists|2|Which Irish-born painter is known for screaming popes?|Francis Bacon
Artists|2|Which German-born British painter is known for fleshy nudes and was grandson of Sigmund Freud?|Lucian Freud
Artists|2|Which American photographer is known for black-and-white images of Yosemite?|Ansel Adams
Artists|2|Which British artist created the sculpture "Another Place" on Crosby Beach?|Antony Gormley
Artists|2|Which French sculptor created The Thinker?|Auguste Rodin
Artists|2|Which Italian Baroque sculptor designed the colonnade of St Peter's Square?|Gian Lorenzo Bernini
Artists|2|Which Dutch painter of the 17th century painted interiors with soft window light in Delft?|Johannes Vermeer
Artists|2|Which German Renaissance artist is famous for his engraving of a rhinoceros?|Albrecht Dürer
Artists|2|Which German Renaissance artist painted "The Ambassadors" with a hidden skull?|Hans Holbein the Younger
Artists|2|Which Victorian designer founded the Arts and Crafts movement and designed wallpapers?|William Morris
Artists|2|Which Scottish architect and designer created the Glasgow School of Art building?|Charles Rennie Mackintosh
Artists|2|Which Czech artist created Art Nouveau posters of Sarah Bernhardt?|Alphonse Mucha
Artists|2|Which Catalan architect designed the Sagrada Família?|Antoni Gaudí
Artists|2|Which Swiss-French architect designed the Villa Savoye?|Le Corbusier
Artists|2|Which American architect designed Fallingwater?|Frank Lloyd Wright
Artists|2|Which Canadian-American architect designed the Guggenheim Museum Bilbao?|Frank Gehry
Artists|2|Which Iraqi-British architect designed the London Aquatics Centre?|Zaha Hadid
Artists|2|Which British architect designed St Paul's Cathedral?|Christopher Wren
Artists|2|Which Chinese-American architect designed the glass pyramid at the Louvre?|I. M. Pei
Artists|2|Which Danish architect designed the Sydney Opera House?|Jørn Utzon
Artists|2|Which British architect designed the Gherkin (30 St Mary Axe)?|Norman Foster
Artists|2|Which Italian architect designed the Shard in London?|Renzo Piano
Artists|2|Which Italian architect designed the dome of Florence Cathedral?|Filippo Brunelleschi
Artists|2|Which British architect designed the Houses of Parliament with Augustus Pugin?|Charles Barry
Artists|2|Which British landscape designer was nicknamed "Capability"?|Lancelot Brown
Artists|2|Which British illustrator created the drawings for the original Winnie-the-Pooh?|E. H. Shepard
Artists|2|Which illustrator created the drawings for Roald Dahl's books?|Quentin Blake
Artists|2|Which illustrator drew the original Alice's Adventures in Wonderland pictures?|John Tenniel
Artists|2|Which Japanese ukiyo-e artist made "Thirty-six Views of Mount Fuji"?|Katsushika Hokusai
Artists|2|Which Japanese ukiyo-e artist made "The Fifty-three Stations of the Tōkaidō"?|Utagawa Hiroshige
Artists|2|Which Mexican muralist was married to Frida Kahlo?|Diego Rivera
Artists|2|Which Russian-French painter painted dreamlike village scenes with flying lovers?|Marc Chagall
Artists|2|Which Italian artist painted elongated portraits and was friends with Picasso in Paris?|Amedeo Modigliani
Artists|2|Which Swiss sculptor is known for thin, elongated bronze figures?|Alberto Giacometti
Artists|2|Which American artist is famous for mobile sculptures?|Alexander Calder
Artists|2|Which American artist painted "Nighthawks" and lonely urban scenes?|Edward Hopper
Artists|2|Which American illustrator painted many Saturday Evening Post covers?|Norman Rockwell
Artists|2|Which American painter is known for colour-field paintings of floating rectangles?|Mark Rothko
Artists|2|Which British artist is known for "spot paintings" and medicine-cabinet works?|Damien Hirst
Artists|2|Which British-Indian sculptor made Cloud Gate in Chicago?|Anish Kapoor
Artists|2|Which Chinese artist and activist made "Sunflower Seeds" for Tate Modern?|Ai Weiwei
Artists|2|Which American artist made giant balloon-dog sculptures?|Jeff Koons
Artists|2|Which French Rococo painter painted "The Swing"?|Jean-Honoré Fragonard
Artists|2|Which French Neoclassical painter painted "The Death of Marat"?|Jacques-Louis David
Artists|2|Which English poet and artist illustrated his own "Songs of Innocence and of Experience"?|William Blake
Artists|2|Which Pre-Raphaelite painter painted "Ophelia" floating in a stream?|John Everett Millais
Artists|2|Which three painters founded the Pre-Raphaelite Brotherhood?|Rossetti, Millais and Holman Hunt
Artists|2|Which English painter is famous for horse paintings like "Whistlejacket"?|George Stubbs
Artists|2|Which English painter satirised society in "A Rake's Progress"?|William Hogarth
Artists|2|Which Venetian painter painted the Grand Canal for British tourists?|Canaletto
Artists|2|Which Italian painter of the Renaissance painted "The Birth of Venus"?|Sandro Botticelli
Artists|2|Which Italian Renaissance painter died aged 37 and painted "The School of Athens"?|Raphael
Artists|2|Which Venetian Renaissance painter's name became a shade of red?|Titian
Artists|2|Which Early Netherlandish painter painted bizarre hellscapes?|Hieronymus Bosch
Artists|2|Which Flemish painter is known for peasant scenes like "The Peasant Wedding"?|Pieter Bruegel the Elder
Artists|2|Which Dutch Golden Age painter painted "The Laughing Cavalier"?|Frans Hals
Artists|2|Which Spanish painter founded Surrealism's "paranoiac-critical method"?|Salvador Dalí
Artists|2|Which French writer founded the Surrealist movement with a 1924 manifesto?|André Breton
Movements|1|Which art movement is associated with Monet, Renoir and Pissarro?|Impressionism
Movements|2|Which art movement takes its name from Monet's "Impression, Sunrise"?|Impressionism
Movements|2|Which art movement is associated with Picasso and Braque breaking objects into geometric shapes?|Cubism
Movements|2|Which art movement featured Dalí and Magritte's dreamlike imagery?|Surrealism
Movements|2|Which art movement featured Warhol and Lichtenstein using mass culture imagery?|Pop Art
Movements|2|Which art movement featured Pollock and Rothko in post-war New York?|Abstract Expressionism
Movements|2|Which anti-art movement began in Zurich during World War I?|Dada
Movements|2|Which art movement, meaning "wild beasts", was led by Matisse?|Fauvism
Movements|2|Which Italian art movement celebrated speed and machines?|Futurism
Movements|2|Which art movement used tiny dots of colour, pioneered by Seurat?|Pointillism
Movements|2|Which decorative style of the 1890s featured flowing, organic lines?|Art Nouveau
Movements|2|Which decorative style of the 1920s and 1930s featured bold geometric forms?|Art Deco
Movements|2|Which German art school was founded by Walter Gropius in 1919?|Bauhaus
Movements|2|Which Dutch movement, also called Neoplasticism, included Mondrian?|De Stijl
Movements|2|Which Russian movement founded by Malevich focused on basic geometric forms?|Suprematism
Movements|2|Which English 19th-century group of artists rejected the influence of Raphael?|Pre-Raphaelite Brotherhood
Movements|2|Which art movement of the late 18th century looked back to classical Greece and Rome?|Neoclassicism
Movements|2|Which ornate 17th-century style is associated with Bernini and Caravaggio?|Baroque
Movements|2|Which light, playful 18th-century style followed the Baroque?|Rococo
Movements|2|Which German movement of the early 1900s included Die Brücke and Der Blaue Reiter?|Expressionism
Movements|2|Which movement is associated with Van Gogh, Gauguin and Cézanne after Impressionism?|Post-Impressionism
Movements|2|Which minimal art movement of the 1960s used simple geometric forms?|Minimalism
Movements|2|Which art movement uses optical illusions, as in Bridget Riley's work?|Op Art
Movements|2|Which group of young British artists of the 1990s included Hirst and Emin?|Young British Artists (YBAs)
Movements|2|Which 1980s movement returned to expressive figurative painting?|Neo-Expressionism
Movements|2|Which Renaissance style made figures look elongated and artificial, as in El Greco?|Mannerism
Movements|2|Which Paris-based school of painters in the 1830s–1870s painted outdoors in a French forest village?|Barbizon School
Movements|2|Which Scandinavian region of Denmark gave its name to a group of painters in the 1870s–1890s?|Skagen Painters
Movements|2|Which British group of artists painted in Cornwall in the early 20th century?|Newlyn School (and St Ives School)
Movements|2|Which group of Canadian landscape painters formed in the 1920s?|Group of Seven
Movements|2|Which American school of landscape painters of the 1800s painted the Hudson Valley?|Hudson River School
Techniques|2|What is the Italian term for painting on wet plaster?|Fresco
Techniques|2|What is the Italian term for the strong contrast of light and dark in painting?|Chiaroscuro
Techniques|2|What is the technique of applying paint very thickly called?|Impasto
Techniques|2|What is the technique of creating a picture from small pieces of glass or stone called?|Mosaic
Techniques|2|What is the art of beautiful handwriting called?|Calligraphy
Techniques|2|What is the technique of gluing paper and objects onto a surface called?|Collage
Techniques|2|What is the art of making designs on skin with permanent ink called?|Tattooing
Techniques|2|What is the Japanese art of paper folding called?|Origami
Techniques|2|What is the Japanese art of flower arranging called?|Ikebana
Techniques|2|What is the Japanese art of growing miniature trees called?|Bonsai
Techniques|2|What is the Japanese technique of repairing pottery with gold called?|Kintsugi
Techniques|2|What is the egg-based paint used in medieval panel painting called?|Tempera
Techniques|2|What is the art of painting a scene to trick the eye into seeing 3D called?|Trompe-l'œil
Techniques|2|What is the term for a painting showing inanimate objects like fruit?|Still life
Techniques|2|What is the term for a three-panel painting?|Triptych
Techniques|2|What is the term for a two-panel painting?|Diptych
Techniques|2|What is the term for a painting of a person by themselves?|Self-portrait
Techniques|2|What is the term for a large painting on a wall?|Mural
Techniques|2|What is the term for a preliminary sketch for a painting?|Study
Techniques|2|What is the term for the point where parallel lines meet in perspective?|Vanishing point
Techniques|2|Which three colours are the traditional primary colours in painting?|Red, yellow and blue
Techniques|2|What are the secondary colours in traditional painting?|Orange, green and purple
Techniques|2|What colour do you get by mixing blue and yellow paint?|Green
Techniques|2|What colour do you get by mixing red and blue paint?|Purple
Techniques|2|What colour do you get by mixing red and yellow paint?|Orange
Techniques|2|What is the term for colours opposite each other on the colour wheel?|Complementary colours
Techniques|2|What is the complementary colour of red?|Green
Techniques|2|What is the complementary colour of blue?|Orange
Techniques|2|What is the complementary colour of yellow?|Purple
Techniques|2|What is the printing technique using a carved wooden block called?|Woodcut
Techniques|2|What is the printing technique using acid to bite into a metal plate called?|Etching
Techniques|2|What is the printing technique using a stencil and mesh screen called?|Screen printing
Techniques|2|What is the printing technique based on the repulsion of oil and water called?|Lithography
Techniques|2|What is the technique of carving designs into linoleum called?|Linocut
Techniques|2|What is the process of casting bronze using a wax model called?|Lost-wax casting
Techniques|2|What is the art of decorating eggs in Ukraine called?|Pysanka
Techniques|2|What is the term for an artist's support for a canvas while painting?|Easel
Techniques|2|What is the flat board used for mixing paint called?|Palette
Techniques|2|What is the thin knife used to mix or apply paint called?|Palette knife
Techniques|2|What is the term for a work of art in which the artist creates an immersive space?|Installation
Techniques|2|What does "plein air" painting mean?|Painting outdoors
Techniques|2|What is the white chalky substance used to prime canvases?|Gesso
Techniques|2|What is the term for a painting's thin, transparent layer of colour?|Glaze
Techniques|2|What is the soft drawing material made from burnt wood?|Charcoal
Techniques|2|What is the coloured drawing stick made from pigment and binder?|Pastel
Techniques|2|What is the Indian art of drawing patterns on the floor with coloured powder?|Rangoli
Techniques|2|What is the art of painting with henna on skin called?|Mehndi
Techniques|2|What is the art of decorative cutting of paper in China called?|Jianzhi (paper cutting)
Museums|1|In which museum is the Mona Lisa displayed?|The Louvre
Museums|2|In which city is the Prado Museum?|Madrid
Museums|2|In which city is the Uffizi Gallery?|Florence
Museums|2|In which city is the Rijksmuseum?|Amsterdam
Museums|2|In which city is the Van Gogh Museum?|Amsterdam
Museums|2|In which city is the Hermitage Museum?|St Petersburg
Museums|2|In which city is the Museum of Modern Art (MoMA)?|New York City
Museums|2|In which city is the Metropolitan Museum of Art?|New York City
Museums|2|In which city is the Art Institute of Chicago?|Chicago
Museums|2|In which city is the Musée d'Orsay?|Paris
Museums|2|In which city is the Centre Pompidou?|Paris
Museums|2|In which city is the Guggenheim with a titanium building by Gehry?|Bilbao
Museums|2|In which city is the Mauritshuis, home of Girl with a Pearl Earring?|The Hague
Museums|2|In which city is the Kunsthistorisches Museum?|Vienna
Museums|2|In which city is the Belvedere, home of Klimt's The Kiss?|Vienna
Museums|2|In which city is the Munch Museum (MUNCH)?|Oslo
Museums|2|In which city is the Tate Modern?|London
Museums|2|Which former power station now houses Tate Modern?|Bankside Power Station
Museums|2|In which Cornish town is there a branch of the Tate?|St Ives
Museums|2|In which city is the Tate Liverpool?|Liverpool
Museums|2|In which city is the Kelvingrove Art Gallery and Museum?|Glasgow
Museums|2|In which city is the Burrell Collection?|Glasgow
Museums|2|In which city is the Ashmolean Museum?|Oxford
Museums|2|In which city is the Fitzwilliam Museum?|Cambridge
Museums|2|In which city is the Lowry arts centre?|Salford
Museums|2|In which city is the Getty Center?|Los Angeles
Museums|2|In which city is the Dalí Theatre-Museum?|Figueres
Museums|2|In which city is the Picasso Museum founded in 1963?|Barcelona
Museums|2|In which city is the Frida Kahlo Museum (the Blue House)?|Mexico City
Museums|2|In which city is the Vatican Museums' Sistine Chapel?|Vatican City
Museums|2|In which Italian city is Leonardo's The Last Supper?|Milan
Museums|2|In which Italian city is Michelangelo's David displayed?|Florence
Museums|2|In which gallery in Florence is Michelangelo's David displayed?|Galleria dell'Accademia
Museums|2|In which London gallery is Constable's The Hay Wain?|The National Gallery
Museums|2|In which London gallery is Van Gogh's Sunflowers (1888)?|The National Gallery
Museums|2|In which city is The Starry Night displayed?|New York City (MoMA)
Museums|2|In which city is Picasso's Guernica displayed?|Madrid (Museo Reina Sofía)
Museums|2|In which city is The Night Watch displayed?|Amsterdam (Rijksmuseum)
Museums|2|In which city is Botticelli's The Birth of Venus displayed?|Florence (Uffizi)
Museums|2|In which city is Munch's The Scream (painted 1893) displayed?|Oslo
Museums|2|In which city is Grant Wood's American Gothic displayed?|Chicago
Museums|2|In which city is Seurat's La Grande Jatte displayed?|Chicago
Museums|2|In which city is Dalí's The Persistence of Memory displayed?|New York City (MoMA)
Museums|2|In which city is the Bayeux Tapestry displayed?|Bayeux
Museums|2|What does the Bayeux Tapestry depict?|The Norman Conquest of England (1066)
Museums|2|Which British prize for contemporary art is named after a Romantic painter?|The Turner Prize
Museums|2|Which London square has a "Fourth Plinth" for contemporary sculpture?|Trafalgar Square
Museums|2|Which London exhibition has been held every year since 1769 by the Royal Academy?|The Summer Exhibition
Museums|2|Which major contemporary art exhibition is held in Venice every two years?|The Venice Biennale
Museums|2|In which year was the Mona Lisa stolen from the Louvre?|1911
Museums|2|Who stole the Mona Lisa in 1911?|Vincenzo Peruggia
Museums|2|Which painting is also known as "La Gioconda"?|Mona Lisa
Museums|2|Which Boston museum suffered the largest art theft in history in 1990?|Isabella Stewart Gardner Museum
""", 4)
for sub, d, q, a in artists:
    b.add(sub, int(d), q, a)

b.write()
