from qlib import Bank, table

b = Bank("literature_expansion.csv", "Literature")

books = table("""
Pride and Prejudice|Jane Austen|1
Emma|Jane Austen|2
Sense and Sensibility|Jane Austen|2
Persuasion|Jane Austen|3
Northanger Abbey|Jane Austen|3
Mansfield Park|Jane Austen|3
Jane Eyre|Charlotte Brontë|1
Villette|Charlotte Brontë|3
Wuthering Heights|Emily Brontë|1
The Tenant of Wildfell Hall|Anne Brontë|3
Agnes Grey|Anne Brontë|3
Oliver Twist|Charles Dickens|1
Great Expectations|Charles Dickens|1
A Christmas Carol|Charles Dickens|1
David Copperfield|Charles Dickens|1
A Tale of Two Cities|Charles Dickens|1
Bleak House|Charles Dickens|2
Hard Times|Charles Dickens|2
Little Dorrit|Charles Dickens|2
Nicholas Nickleby|Charles Dickens|2
The Pickwick Papers|Charles Dickens|2
Our Mutual Friend|Charles Dickens|3
The Old Curiosity Shop|Charles Dickens|2
Dombey and Son|Charles Dickens|3
Martin Chuzzlewit|Charles Dickens|3
Barnaby Rudge|Charles Dickens|3
The Mystery of Edwin Drood|Charles Dickens|3
Middlemarch|George Eliot|2
Silas Marner|George Eliot|2
The Mill on the Floss|George Eliot|2
Tess of the d'Urbervilles|Thomas Hardy|2
Far from the Madding Crowd|Thomas Hardy|2
Jude the Obscure|Thomas Hardy|3
The Mayor of Casterbridge|Thomas Hardy|3
The Return of the Native|Thomas Hardy|3
Vanity Fair|William Makepeace Thackeray|3
Frankenstein|Mary Shelley|1
Dracula|Bram Stoker|1
The Strange Case of Dr Jekyll and Mr Hyde|Robert Louis Stevenson|1
Treasure Island|Robert Louis Stevenson|1
Kidnapped|Robert Louis Stevenson|2
The Picture of Dorian Gray|Oscar Wilde|1
The Importance of Being Earnest|Oscar Wilde|2
Alice's Adventures in Wonderland|Lewis Carroll|1
Through the Looking-Glass|Lewis Carroll|2
The Jungle Book|Rudyard Kipling|1
Kim|Rudyard Kipling|3
Just So Stories|Rudyard Kipling|2
The Time Machine|H. G. Wells|1
The War of the Worlds|H. G. Wells|1
The Invisible Man|H. G. Wells|2
The Island of Doctor Moreau|H. G. Wells|3
Heart of Darkness|Joseph Conrad|2
Lord Jim|Joseph Conrad|3
The Hound of the Baskervilles|Arthur Conan Doyle|1
A Study in Scarlet|Arthur Conan Doyle|2
The Lost World|Arthur Conan Doyle|3
Peter Pan|J. M. Barrie|1
The Wind in the Willows|Kenneth Grahame|1
Black Beauty|Anna Sewell|1
The Secret Garden|Frances Hodgson Burnett|1
A Little Princess|Frances Hodgson Burnett|2
Little Lord Fauntleroy|Frances Hodgson Burnett|3
Little Women|Louisa May Alcott|1
Anne of Green Gables|L. M. Montgomery|1
Heidi|Johanna Spyri|1
Pollyanna|Eleanor H. Porter|2
The Railway Children|E. Nesbit|1
Five Children and It|E. Nesbit|2
The Wonderful Wizard of Oz|L. Frank Baum|1
Moby-Dick|Herman Melville|1
The Scarlet Letter|Nathaniel Hawthorne|2
The Adventures of Tom Sawyer|Mark Twain|1
Adventures of Huckleberry Finn|Mark Twain|1
The Prince and the Pauper|Mark Twain|2
The Call of the Wild|Jack London|1
White Fang|Jack London|2
The Last of the Mohicans|James Fenimore Cooper|2
Uncle Tom's Cabin|Harriet Beecher Stowe|2
The Great Gatsby|F. Scott Fitzgerald|1
Tender Is the Night|F. Scott Fitzgerald|3
The Sun Also Rises|Ernest Hemingway|2
A Farewell to Arms|Ernest Hemingway|2
For Whom the Bell Tolls|Ernest Hemingway|2
The Old Man and the Sea|Ernest Hemingway|1
The Grapes of Wrath|John Steinbeck|1
Of Mice and Men|John Steinbeck|1
East of Eden|John Steinbeck|2
Cannery Row|John Steinbeck|3
The Sound and the Fury|William Faulkner|3
As I Lay Dying|William Faulkner|3
To Kill a Mockingbird|Harper Lee|1
Go Set a Watchman|Harper Lee|3
The Catcher in the Rye|J. D. Salinger|1
On the Road|Jack Kerouac|2
Catch-22|Joseph Heller|1
Slaughterhouse-Five|Kurt Vonnegut|2
One Flew Over the Cuckoo's Nest|Ken Kesey|2
Fahrenheit 451|Ray Bradbury|1
The Martian Chronicles|Ray Bradbury|3
In Cold Blood|Truman Capote|2
Breakfast at Tiffany's|Truman Capote|2
Lolita|Vladimir Nabokov|2
Invisible Man|Ralph Ellison|3
Beloved|Toni Morrison|2
The Bluest Eye|Toni Morrison|3
The Color Purple|Alice Walker|2
I Know Why the Caged Bird Sings|Maya Angelou|2
The Bell Jar|Sylvia Plath|2
Gone with the Wind|Margaret Mitchell|1
The Age of Innocence|Edith Wharton|3
The House of Mirth|Edith Wharton|3
Little House on the Prairie|Laura Ingalls Wilder|2
Charlotte's Web|E. B. White|1
Stuart Little|E. B. White|2
The Cat in the Hat|Dr. Seuss|1
Green Eggs and Ham|Dr. Seuss|1
How the Grinch Stole Christmas!|Dr. Seuss|1
Where the Wild Things Are|Maurice Sendak|1
The Very Hungry Caterpillar|Eric Carle|1
Goodnight Moon|Margaret Wise Brown|3
The Outsiders|S. E. Hinton|2
Holes|Louis Sachar|2
Wonder|R. J. Palacio|2
The Hunger Games|Suzanne Collins|1
Twilight|Stephenie Meyer|1
Divergent|Veronica Roth|2
The Fault in Our Stars|John Green|1
Looking for Alaska|John Green|2
Percy Jackson and the Lightning Thief|Rick Riordan|1
Diary of a Wimpy Kid|Jeff Kinney|1
The Giver|Lois Lowry|2
Number the Stars|Lois Lowry|3
A Wrinkle in Time|Madeleine L'Engle|2
Bridge to Terabithia|Katherine Paterson|2
The Lion, the Witch and the Wardrobe|C. S. Lewis|1
The Screwtape Letters|C. S. Lewis|3
The Hobbit|J. R. R. Tolkien|1
The Lord of the Rings|J. R. R. Tolkien|1
The Silmarillion|J. R. R. Tolkien|2
Harry Potter and the Philosopher's Stone|J. K. Rowling|1
The Casual Vacancy|J. K. Rowling|3
Charlie and the Chocolate Factory|Roald Dahl|1
Matilda|Roald Dahl|1
The BFG|Roald Dahl|1
James and the Giant Peach|Roald Dahl|1
The Witches|Roald Dahl|1
Fantastic Mr Fox|Roald Dahl|1
The Twits|Roald Dahl|1
George's Marvellous Medicine|Roald Dahl|1
Danny, the Champion of the World|Roald Dahl|2
Esio Trot|Roald Dahl|2
Boy|Roald Dahl|2
Tales of the Unexpected|Roald Dahl|3
Winnie-the-Pooh|A. A. Milne|1
The Tale of Peter Rabbit|Beatrix Potter|1
The Borrowers|Mary Norton|2
Mary Poppins|P. L. Travers|1
Paddington (A Bear Called Paddington)|Michael Bond|1
The Gruffalo|Julia Donaldson|1
Room on the Broom|Julia Donaldson|1
The Tiger Who Came to Tea|Judith Kerr|1
When Hitler Stole Pink Rabbit|Judith Kerr|3
We're Going on a Bear Hunt|Michael Rosen|2
Each Peach Pear Plum|Janet and Allan Ahlberg|3
The Snowman|Raymond Briggs|1
Fungus the Bogeyman|Raymond Briggs|3
Watership Down|Richard Adams|1
Tarka the Otter|Henry Williamson|3
The Famous Five|Enid Blyton|1
The Secret Seven|Enid Blyton|2
Malory Towers|Enid Blyton|2
The Magic Faraway Tree|Enid Blyton|2
Swallows and Amazons|Arthur Ransome|2
Goodnight Mister Tom|Michelle Magorian|2
Carrie's War|Nina Bawden|3
Tom's Midnight Garden|Philippa Pearce|3
The Owl Service|Alan Garner|3
The Weirdstone of Brisingamen|Alan Garner|3
Northern Lights|Philip Pullman|1
The Subtle Knife|Philip Pullman|2
The Amber Spyglass|Philip Pullman|2
The Boy in the Striped Pyjamas|John Boyne|1
War Horse|Michael Morpurgo|1
Private Peaceful|Michael Morpurgo|2
Kensuke's Kingdom|Michael Morpurgo|2
Artemis Fowl|Eoin Colfer|2
Alex Rider: Stormbreaker|Anthony Horowitz|2
Noughts & Crosses|Malorie Blackman|2
Tracy Beaker (The Story of Tracy Beaker)|Jacqueline Wilson|1
Horrid Henry|Francesca Simon|1
Gangsta Granny|David Walliams|1
The Curious Incident of the Dog in the Night-Time|Mark Haddon|1
Skellig|David Almond|2
Coraline|Neil Gaiman|2
American Gods|Neil Gaiman|2
Good Omens|Terry Pratchett and Neil Gaiman|2
The Colour of Magic|Terry Pratchett|2
Mort|Terry Pratchett|3
The Hitchhiker's Guide to the Galaxy|Douglas Adams|1
Dirk Gently's Holistic Detective Agency|Douglas Adams|3
Nineteen Eighty-Four|George Orwell|1
Animal Farm|George Orwell|1
Down and Out in Paris and London|George Orwell|3
Brave New World|Aldous Huxley|1
Lord of the Flies|William Golding|1
A Clockwork Orange|Anthony Burgess|1
The Day of the Triffids|John Wyndham|1
The Midwich Cuckoos|John Wyndham|2
The Chrysalids|John Wyndham|3
2001: A Space Odyssey (novel)|Arthur C. Clarke|2
Childhood's End|Arthur C. Clarke|3
I, Robot|Isaac Asimov|2
Foundation|Isaac Asimov|2
Dune|Frank Herbert|1
Do Androids Dream of Electric Sheep?|Philip K. Dick|2
The Man in the High Castle|Philip K. Dick|3
Neuromancer|William Gibson|3
Ender's Game|Orson Scott Card|2
The Left Hand of Darkness|Ursula K. Le Guin|3
A Wizard of Earthsea|Ursula K. Le Guin|3
The Handmaid's Tale|Margaret Atwood|1
Alias Grace|Margaret Atwood|3
The Blind Assassin|Margaret Atwood|3
The Road|Cormac McCarthy|2
No Country for Old Men (novel)|Cormac McCarthy|2
Blood Meridian|Cormac McCarthy|3
The Shining (novel)|Stephen King|1
Carrie (novel)|Stephen King|1
It (novel)|Stephen King|1
Misery (novel)|Stephen King|2
The Stand|Stephen King|2
Pet Sematary|Stephen King|2
Jurassic Park (novel)|Michael Crichton|2
The Da Vinci Code|Dan Brown|1
Angels & Demons|Dan Brown|2
The Silence of the Lambs (novel)|Thomas Harris|2
The Godfather (novel)|Mario Puzo|2
Jaws (novel)|Peter Benchley|2
The Firm|John Grisham|2
A Time to Kill|John Grisham|3
Gone Girl (novel)|Gillian Flynn|2
The Girl on the Train|Paula Hawkins|2
The Girl with the Dragon Tattoo|Stieg Larsson|1
Big Little Lies|Liane Moriarty|2
Where the Crawdads Sing|Delia Owens|2
The Kite Runner|Khaled Hosseini|1
A Thousand Splendid Suns|Khaled Hosseini|2
Life of Pi|Yann Martel|1
The Book Thief|Markus Zusak|1
The Lovely Bones|Alice Sebold|2
The Time Traveler's Wife|Audrey Niffenegger|2
The Help|Kathryn Stockett|2
Memoirs of a Geisha|Arthur Golden|2
The Alchemist|Paulo Coelho|1
One Hundred Years of Solitude|Gabriel García Márquez|2
Love in the Time of Cholera|Gabriel García Márquez|2
The House of the Spirits|Isabel Allende|3
The Shadow of the Wind|Carlos Ruiz Zafón|3
Don Quixote|Miguel de Cervantes|1
War and Peace|Leo Tolstoy|1
Anna Karenina|Leo Tolstoy|1
Crime and Punishment|Fyodor Dostoevsky|1
The Brothers Karamazov|Fyodor Dostoevsky|2
The Idiot|Fyodor Dostoevsky|3
Doctor Zhivago|Boris Pasternak|2
The Master and Margarita|Mikhail Bulgakov|3
One Day in the Life of Ivan Denisovich|Aleksandr Solzhenitsyn|3
Fathers and Sons|Ivan Turgenev|3
Dead Souls|Nikolai Gogol|3
Eugene Onegin|Alexander Pushkin|3
Les Misérables|Victor Hugo|1
The Hunchback of Notre-Dame|Victor Hugo|1
The Count of Monte Cristo|Alexandre Dumas|1
The Three Musketeers|Alexandre Dumas|1
Madame Bovary|Gustave Flaubert|2
Twenty Thousand Leagues Under the Seas|Jules Verne|1
Around the World in Eighty Days|Jules Verne|1
Journey to the Centre of the Earth|Jules Verne|1
The Little Prince|Antoine de Saint-Exupéry|1
The Stranger (L'Étranger)|Albert Camus|2
The Plague (La Peste)|Albert Camus|3
Candide|Voltaire|2
The Phantom of the Opera|Gaston Leroux|2
Germinal|Émile Zola|3
In Search of Lost Time|Marcel Proust|3
Bonjour Tristesse|Françoise Sagan|3
The Metamorphosis|Franz Kafka|1
The Trial|Franz Kafka|2
The Tin Drum|Günter Grass|3
All Quiet on the Western Front|Erich Maria Remarque|1
Steppenwolf|Hermann Hesse|3
Siddhartha|Hermann Hesse|2
The Name of the Rose|Umberto Eco|2
The Leopard|Giuseppe Tomasi di Lampedusa|3
Pinocchio (The Adventures of Pinocchio)|Carlo Collodi|1
The Divine Comedy|Dante Alighieri|1
The Decameron|Giovanni Boccaccio|3
Pippi Longstocking|Astrid Lindgren|1
The Snow Queen|Hans Christian Andersen|2
The Ugly Duckling|Hans Christian Andersen|1
The Little Mermaid (fairy tale)|Hans Christian Andersen|1
The Moomins (Finn Family Moomintroll)|Tove Jansson|2
Things Fall Apart|Chinua Achebe|2
Half of a Yellow Sun|Chimamanda Ngozi Adichie|2
Midnight's Children|Salman Rushdie|2
The Satanic Verses|Salman Rushdie|2
The God of Small Things|Arundhati Roy|2
A Suitable Boy|Vikram Seth|3
The White Tiger|Aravind Adiga|3
Norwegian Wood|Haruki Murakami|2
Kafka on the Shore|Haruki Murakami|3
The Remains of the Day|Kazuo Ishiguro|2
Never Let Me Go|Kazuo Ishiguro|2
Klara and the Sun|Kazuo Ishiguro|3
Wolf Hall|Hilary Mantel|2
Bring Up the Bodies|Hilary Mantel|3
Atonement (novel)|Ian McEwan|2
Enduring Love|Ian McEwan|3
White Teeth|Zadie Smith|2
Brideshead Revisited|Evelyn Waugh|2
Decline and Fall|Evelyn Waugh|3
A Room with a View|E. M. Forster|2
A Passage to India|E. M. Forster|2
Howards End|E. M. Forster|2
Mrs Dalloway|Virginia Woolf|2
To the Lighthouse|Virginia Woolf|2
Orlando|Virginia Woolf|3
Ulysses|James Joyce|1
Dubliners|James Joyce|2
A Portrait of the Artist as a Young Man|James Joyce|2
Lady Chatterley's Lover|D. H. Lawrence|2
Sons and Lovers|D. H. Lawrence|2
Women in Love|D. H. Lawrence|3
Gulliver's Travels|Jonathan Swift|1
Robinson Crusoe|Daniel Defoe|1
Moll Flanders|Daniel Defoe|2
Tom Jones|Henry Fielding|2
Tristram Shandy|Laurence Sterne|3
The Moonstone|Wilkie Collins|2
The Woman in White|Wilkie Collins|2
Ivanhoe|Walter Scott|2
Rob Roy|Walter Scott|3
Waverley|Walter Scott|3
North and South|Elizabeth Gaskell|2
Cranford|Elizabeth Gaskell|3
Rebecca|Daphne du Maurier|1
Jamaica Inn|Daphne du Maurier|2
Frenchman's Creek|Daphne du Maurier|3
Murder on the Orient Express|Agatha Christie|1
Death on the Nile|Agatha Christie|1
And Then There Were None|Agatha Christie|1
The Murder of Roger Ackroyd|Agatha Christie|2
The ABC Murders|Agatha Christie|2
The Thirty-Nine Steps|John Buchan|2
Casino Royale (novel)|Ian Fleming|2
Tinker Tailor Soldier Spy|John le Carré|2
The Spy Who Came in from the Cold|John le Carré|2
The Day of the Jackal|Frederick Forsyth|2
The Eagle Has Landed|Jack Higgins|3
Brighton Rock|Graham Greene|2
The Third Man (novella)|Graham Greene|3
The Power and the Glory|Graham Greene|3
The Quiet American|Graham Greene|3
Cold Comfort Farm|Stella Gibbons|3
I Capture the Castle|Dodie Smith|3
The Hundred and One Dalmatians|Dodie Smith|2
The Lord of the Rings (trilogy) - skip|-|9
Captain Corelli's Mandolin|Louis de Bernières|2
Birdsong|Sebastian Faulks|2
Chocolat|Joanne Harris|2
Bridget Jones's Diary (novel)|Helen Fielding|1
High Fidelity|Nick Hornby|2
Fever Pitch|Nick Hornby|2
About a Boy|Nick Hornby|2
Trainspotting (novel)|Irvine Welsh|2
Small Island|Andrea Levy|3
Behind the Scenes at the Museum|Kate Atkinson|3
Life After Life|Kate Atkinson|3
Possession|A. S. Byatt|3
The Line of Beauty|Alan Hollinghurst|3
The English Patient (novel)|Michael Ondaatje|3
Schindler's Ark|Thomas Keneally|2
The Thorn Birds|Colleen McCullough|2
Picnic at Hanging Rock (novel)|Joan Lindsay|3
Shantaram|Gregory David Roberts|3
The Secret History|Donna Tartt|2
The Goldfinch|Donna Tartt|2
A Little Life|Hanya Yanagihara|3
Normal People|Sally Rooney|1
Conversations with Friends|Sally Rooney|2
Shuggie Bain|Douglas Stuart|3
Hamnet (novel)|Maggie O'Farrell|2
The Seven Husbands of Evelyn Hugo|Taylor Jenkins Reid|2
Daisy Jones & The Six|Taylor Jenkins Reid|2
The Thursday Murder Club|Richard Osman|1
Lessons in Chemistry|Bonnie Garmus|2
Fourth Wing|Rebecca Yarros|2
A Court of Thorns and Roses|Sarah J. Maas|2
It Ends with Us|Colleen Hoover|2
The Midnight Library|Matt Haig|2
Reasons to Stay Alive|Matt Haig|3
The Silent Patient|Alex Michaelides|2
Eleanor Oliphant Is Completely Fine|Gail Honeyman|2
The Hunger Games: Catching Fire - skip|-|9
A Game of Thrones|George R. R. Martin|1
The Name of the Wind|Patrick Rothfuss|3
The Wheel of Time (The Eye of the World)|Robert Jordan|3
The Color of Magic - skip|-|9
Gormenghast (Titus Groan)|Mervyn Peake|3
""", 3)
for title, author, d in books:
    if author == "-" or d == "9":
        continue
    t = title
    for suf in (" (novel)", " (novella)", " (fairy tale)"):
        t = t.replace(suf, "")
    b.add("Books & Authors", int(d), f"Who wrote '{t}'?", author)

chars = table("""
Elizabeth Bennet|Pride and Prejudice|1
Mr Darcy|Pride and Prejudice|1
Emma Woodhouse|Emma|2
Anne Elliot|Persuasion|3
Catherine Morland|Northanger Abbey|3
Fanny Price|Mansfield Park|3
Elinor and Marianne Dashwood|Sense and Sensibility|2
Mr Rochester|Jane Eyre|1
Heathcliff|Wuthering Heights|1
Catherine Earnshaw|Wuthering Heights|2
Pip|Great Expectations|1
Miss Havisham|Great Expectations|1
Abel Magwitch|Great Expectations|2
Ebenezer Scrooge|A Christmas Carol|1
Tiny Tim|A Christmas Carol|1
Jacob Marley|A Christmas Carol|2
The Artful Dodger|Oliver Twist|1
Fagin|Oliver Twist|1
Bill Sikes|Oliver Twist|2
Nancy|Oliver Twist|2
Mr Bumble|Oliver Twist|2
Uriah Heep|David Copperfield|2
Mr Micawber|David Copperfield|2
Sydney Carton|A Tale of Two Cities|2
Madame Defarge|A Tale of Two Cities|3
Wackford Squeers|Nicholas Nickleby|3
Little Nell|The Old Curiosity Shop|3
Esther Summerson|Bleak House|3
Mr Gradgrind|Hard Times|3
Samuel Pickwick|The Pickwick Papers|2
Dorothea Brooke|Middlemarch|3
Bathsheba Everdene|Far from the Madding Crowd|2
Michael Henchard|The Mayor of Casterbridge|3
Becky Sharp|Vanity Fair|2
Victor Frankenstein|Frankenstein|1
Jonathan Harker|Dracula|2
Abraham Van Helsing|Dracula|2
Long John Silver|Treasure Island|1
Jim Hawkins|Treasure Island|1
Ben Gunn|Treasure Island|3
David Balfour|Kidnapped|3
Dorian Gray|The Picture of Dorian Gray|1
Lady Bracknell|The Importance of Being Earnest|2
The Cheshire Cat|Alice's Adventures in Wonderland|1
The Mad Hatter|Alice's Adventures in Wonderland|1
The White Rabbit|Alice's Adventures in Wonderland|1
Tweedledum and Tweedledee|Through the Looking-Glass|2
Humpty Dumpty (as a character who discusses words)|Through the Looking-Glass|3
Mowgli|The Jungle Book|1
Baloo|The Jungle Book|1
Mr Toad|The Wind in the Willows|1
Ratty|The Wind in the Willows|1
Mole|The Wind in the Willows|2
Badger|The Wind in the Willows|2
Mary Lennox|The Secret Garden|2
Jo March|Little Women|1
Anne Shirley|Anne of Green Gables|1
Dorothy Gale|The Wonderful Wizard of Oz|1
Captain Ahab|Moby-Dick|1
Ishmael|Moby-Dick|2
Hester Prynne|The Scarlet Letter|2
Tom Sawyer|The Adventures of Tom Sawyer|1
Jay Gatsby|The Great Gatsby|1
Nick Carraway|The Great Gatsby|2
Daisy Buchanan|The Great Gatsby|2
Santiago|The Old Man and the Sea|2
Tom Joad|The Grapes of Wrath|2
George Milton and Lennie Small|Of Mice and Men|1
Atticus Finch|To Kill a Mockingbird|1
Scout Finch|To Kill a Mockingbird|1
Boo Radley|To Kill a Mockingbird|2
Holden Caulfield|The Catcher in the Rye|1
Yossarian|Catch-22|2
Randle McMurphy|One Flew Over the Cuckoo's Nest|2
Guy Montag|Fahrenheit 451|2
Scarlett O'Hara|Gone with the Wind|1
Charlotte the spider|Charlotte's Web|1
Wilbur the pig|Charlotte's Web|1
Ponyboy Curtis|The Outsiders|3
Katniss Everdeen|The Hunger Games|1
Bella Swan|Twilight|1
Hazel Grace Lancaster|The Fault in Our Stars|2
Greg Heffley|Diary of a Wimpy Kid|1
Aslan|The Chronicles of Narnia|1
The White Witch|The Lion, the Witch and the Wardrobe|1
Mr Tumnus|The Lion, the Witch and the Wardrobe|2
Bilbo Baggins|The Hobbit|1
Smaug|The Hobbit|1
Frodo Baggins|The Lord of the Rings|1
Charlie Bucket|Charlie and the Chocolate Factory|1
Augustus Gloop|Charlie and the Chocolate Factory|1
Veruca Salt|Charlie and the Chocolate Factory|1
Violet Beauregarde|Charlie and the Chocolate Factory|2
Mike Teavee|Charlie and the Chocolate Factory|2
Miss Trunchbull|Matilda|1
Miss Honey|Matilda|1
Sophie|The BFG|2
The Grand High Witch|The Witches|2
Mr and Mrs Twit|The Twits|1
Eeyore|Winnie-the-Pooh|1
Tigger|Winnie-the-Pooh|1
Piglet|Winnie-the-Pooh|1
Christopher Robin|Winnie-the-Pooh|1
Mr McGregor|The Tale of Peter Rabbit|2
Jemima Puddle-Duck|The Tales of Beatrix Potter|2
Pod, Homily and Arrietty|The Borrowers|2
Hazel and Fiver|Watership Down|2
General Woundwort|Watership Down|3
Julian, Dick, Anne, George and Timmy|The Famous Five|1
Lyra Belacqua|Northern Lights (His Dark Materials)|2
Bruno|The Boy in the Striped Pyjamas|2
Joey|War Horse|1
Christopher Boone|The Curious Incident of the Dog in the Night-Time|2
Arthur Dent|The Hitchhiker's Guide to the Galaxy|1
Ford Prefect|The Hitchhiker's Guide to the Galaxy|2
Marvin the Paranoid Android|The Hitchhiker's Guide to the Galaxy|2
Zaphod Beeblebrox|The Hitchhiker's Guide to the Galaxy|2
Winston Smith|Nineteen Eighty-Four|1
Big Brother|Nineteen Eighty-Four|1
Napoleon the pig|Animal Farm|1
Boxer the horse|Animal Farm|2
Snowball the pig|Animal Farm|2
Bernard Marx|Brave New World|3
Ralph and Piggy|Lord of the Flies|1
Jack Merridew|Lord of the Flies|2
Alex|A Clockwork Orange|2
Paul Atreides|Dune|1
Offred|The Handmaid's Tale|1
Jack Torrance|The Shining|1
Pennywise|It|1
Annie Wilkes|Misery|2
Robert Langdon|The Da Vinci Code|1
Clarice Starling|The Silence of the Lambs|2
Vito Corleone|The Godfather|1
Lisbeth Salander|The Girl with the Dragon Tattoo|1
Amir and Hassan|The Kite Runner|2
Pi Patel|Life of Pi|1
Richard Parker (a tiger)|Life of Pi|1
Liesel Meminger|The Book Thief|2
Santiago the shepherd boy|The Alchemist|2
Aureliano Buendía|One Hundred Years of Solitude|3
Sancho Panza|Don Quixote|1
Dulcinea|Don Quixote|2
Natasha Rostova|War and Peace|2
Pierre Bezukhov|War and Peace|3
Count Vronsky|Anna Karenina|2
Raskolnikov|Crime and Punishment|1
Jean Valjean|Les Misérables|1
Javert|Les Misérables|1
Cosette|Les Misérables|2
Quasimodo|The Hunchback of Notre-Dame|1
Esmeralda|The Hunchback of Notre-Dame|1
Edmond Dantès|The Count of Monte Cristo|1
D'Artagnan|The Three Musketeers|1
Emma Bovary|Madame Bovary|2
Captain Nemo|Twenty Thousand Leagues Under the Seas|1
Phileas Fogg|Around the World in Eighty Days|1
Passepartout|Around the World in Eighty Days|2
Meursault|The Stranger|3
Gregor Samsa|The Metamorphosis|1
Josef K.|The Trial|2
Paul Bäumer|All Quiet on the Western Front|3
William of Baskerville|The Name of the Rose|3
Beatrice|The Divine Comedy|3
Virgil (as guide)|The Divine Comedy|3
Pippi Longstocking|Pippi Longstocking|1
Okonkwo|Things Fall Apart|2
Saleem Sinai|Midnight's Children|3
Stevens the butler|The Remains of the Day|2
Kathy H.|Never Let Me Go|3
Briony Tallis|Atonement|2
Sebastian Flyte|Brideshead Revisited|2
Lucy Honeychurch|A Room with a View|3
Clarissa Dalloway|Mrs Dalloway|2
Leopold Bloom|Ulysses|2
Stephen Dedalus|A Portrait of the Artist as a Young Man|2
Paul Morel|Sons and Lovers|3
Lemuel Gulliver|Gulliver's Travels|1
Man Friday|Robinson Crusoe|1
Mrs Danvers|Rebecca|2
Maxim de Winter|Rebecca|2
Richard Hannay|The Thirty-Nine Steps|2
George Smiley|Tinker Tailor Soldier Spy|2
Pinkie Brown|Brighton Rock|2
Flora Poste|Cold Comfort Farm|3
Cassandra Mortmain|I Capture the Castle|3
Captain Antonio Corelli|Captain Corelli's Mandolin|2
Stephen Wraysford|Birdsong|3
Mark Renton|Trainspotting|2
Rob Fleming|High Fidelity|3
Marcus and Will|About a Boy|2
Connell and Marianne|Normal People|1
Elizabeth Zott|Lessons in Chemistry|2
Nora Seed|The Midnight Library|2
Eleanor Oliphant|Eleanor Oliphant Is Completely Fine|1
Theo Decker|The Goldfinch|3
Ignatius J. Reilly|A Confederacy of Dunces|3
Bigwig|Watership Down|3
Hiawatha|The Song of Hiawatha|3
Rip Van Winkle|Rip Van Winkle|2
Ichabod Crane|The Legend of Sleepy Hollow|2
Mr Hyde|The Strange Case of Dr Jekyll and Mr Hyde|1
Sherlock Holmes's landlady Mrs Hudson|The Sherlock Holmes stories|2
Professor Moriarty|The Sherlock Holmes stories|1
Irene Adler|A Scandal in Bohemia|3
Sir Henry Baskerville|The Hound of the Baskervilles|3
Professor Challenger|The Lost World|3
Tinker Bell|Peter Pan|1
Captain Hook|Peter Pan|1
Wendy Darling|Peter Pan|1
Heidi's grandfather, the Alm-Uncle|Heidi|3
Black Beauty's friend Ginger|Black Beauty|2
Bertie Wooster and Jeeves|The Jeeves stories (P. G. Wodehouse)|2
Adrian Mole|The Secret Diary of Adrian Mole, Aged 13¾|1
Tracy Beaker|The Story of Tracy Beaker|1
Horrid Henry's brother Perfect Peter|Horrid Henry|1
Paddington's Aunt Lucy|Paddington|2
""", 3)
for ch, book, d in chars:
    c = ch
    if "(" in c:
        c = c[:c.index("(")].strip()
    plural = " and " in c or c.endswith(("Five",)) or "," in c
    q = f"In which book {'do' if plural else 'does'} the character{'s' if plural else ''} {c} appear?" if book not in ("The Sherlock Holmes stories", "The Jeeves stories (P. G. Wodehouse)", "The Chronicles of Narnia", "The Tales of Beatrix Potter") else f"In which series of stories {'do' if plural else 'does'} {c} appear?"
    b.add("Characters", int(d), q, book)

poems = table("""
The Raven|Edgar Allan Poe|1
Daffodils (I Wandered Lonely as a Cloud)|William Wordsworth|1
The Rime of the Ancient Mariner|Samuel Taylor Coleridge|2
Kubla Khan|Samuel Taylor Coleridge|2
Ode to a Nightingale|John Keats|2
Ode on a Grecian Urn|John Keats|2
To Autumn|John Keats|2
Ozymandias|Percy Bysshe Shelley|2
She Walks in Beauty|Lord Byron|2
Don Juan (epic poem)|Lord Byron|3
The Charge of the Light Brigade|Alfred, Lord Tennyson|1
The Lady of Shalott|Alfred, Lord Tennyson|2
In Memoriam A.H.H.|Alfred, Lord Tennyson|3
Ulysses (poem)|Alfred, Lord Tennyson|3
How Do I Love Thee? (Sonnet 43)|Elizabeth Barrett Browning|2
My Last Duchess|Robert Browning|2
The Pied Piper of Hamelin (poem)|Robert Browning|2
Dover Beach|Matthew Arnold|3
Goblin Market|Christina Rossetti|3
Remember|Christina Rossetti|3
If—|Rudyard Kipling|1
Gunga Din|Rudyard Kipling|3
The Road Not Taken|Robert Frost|1
Stopping by Woods on a Snowy Evening|Robert Frost|2
Do Not Go Gentle into That Good Night|Dylan Thomas|1
Fern Hill|Dylan Thomas|3
Under Milk Wood|Dylan Thomas|2
The Waste Land|T. S. Eliot|1
The Love Song of J. Alfred Prufrock|T. S. Eliot|2
Old Possum's Book of Practical Cats|T. S. Eliot|2
Dulce et Decorum Est|Wilfred Owen|1
Anthem for Doomed Youth|Wilfred Owen|2
The Soldier ("If I should die, think only this of me")|Rupert Brooke|2
In Flanders Fields|John McCrae|2
For the Fallen ("They shall grow not old")|Laurence Binyon|2
Funeral Blues ("Stop all the clocks")|W. H. Auden|2
Night Mail|W. H. Auden|3
The Second Coming|W. B. Yeats|2
The Lake Isle of Innisfree|W. B. Yeats|2
Sailing to Byzantium|W. B. Yeats|3
Digging|Seamus Heaney|2
Death of a Naturalist|Seamus Heaney|3
This Be the Verse|Philip Larkin|2
The Whitsun Weddings|Philip Larkin|3
Daddy|Sylvia Plath|2
Ariel (collection)|Sylvia Plath|3
Birthday Letters|Ted Hughes|3
The Hawk in the Rain|Ted Hughes|3
Not Waving but Drowning|Stevie Smith|2
Warning ("When I am an old woman I shall wear purple")|Jenny Joseph|2
Still I Rise|Maya Angelou|1
Phenomenal Woman|Maya Angelou|2
Howl|Allen Ginsberg|2
Leaves of Grass|Walt Whitman|2
O Captain! My Captain!|Walt Whitman|2
"Hope" is the thing with feathers|Emily Dickinson|2
Because I could not stop for Death|Emily Dickinson|2
The Song of Hiawatha|Henry Wadsworth Longfellow|2
Paul Revere's Ride|Henry Wadsworth Longfellow|3
A Visit from St. Nicholas ('Twas the Night Before Christmas)|Clement Clarke Moore|2
The Owl and the Pussy-Cat|Edward Lear|1
Jabberwocky|Lewis Carroll|1
The Walrus and the Carpenter|Lewis Carroll|2
Auld Lang Syne|Robert Burns|1
To a Mouse|Robert Burns|2
Tam o' Shanter|Robert Burns|2
Address to a Haggis|Robert Burns|2
The Tyger|William Blake|1
Jerusalem (And did those feet in ancient time)|William Blake|1
Elegy Written in a Country Churchyard|Thomas Gray|2
Paradise Lost|John Milton|1
The Canterbury Tales|Geoffrey Chaucer|1
The Faerie Queene|Edmund Spenser|2
Sonnet 18 ("Shall I compare thee to a summer's day?")|William Shakespeare|1
The Highwayman|Alfred Noyes|2
Sea-Fever|John Masefield|2
Adlestrop|Edward Thomas|3
Cargoes|John Masefield|3
The Listeners|Walter de la Mare|3
Matilda Who Told Lies, and Was Burned to Death|Hilaire Belloc|3
Revolting Rhymes|Roald Dahl|2
The Gruffalo (rhyming picture book)|Julia Donaldson|1
The Iliad|Homer|1
The Odyssey|Homer|1
The Aeneid|Virgil|1
Metamorphoses|Ovid|2
The Prophet|Kahlil Gibran|2
Gitanjali|Rabindranath Tagore|3
""", 3)
for p, poet, d in poems:
    t = p
    for suf in (" (poem)", " (epic poem)", " (collection)", " (rhyming picture book)"):
        t = t.replace(suf, "")
    b.add("Poetry", int(d), f"Who wrote the poem '{t}'?" if "Rubáiyát" not in t and t not in ("Under Milk Wood", "Old Possum's Book of Practical Cats", "Leaves of Grass", "Birthday Letters", "Ariel", "The Hawk in the Rain", "Revolting Rhymes", "The Gruffalo", "Paradise Lost", "The Canterbury Tales", "The Faerie Queene", "The Iliad", "The Odyssey", "The Aeneid", "Metamorphoses", "Beowulf", "Sir Gawain and the Green Knight", "The Prophet", "Gitanjali", "Death of a Naturalist", "The Whitsun Weddings", "In Memoriam A.H.H.") else f"Who wrote '{t}'?", poet)

shakes = table("""
Plays|1|In which Shakespeare play does the line "To be, or not to be" appear?|Hamlet
Plays|1|In which Shakespeare play do two "star-crossed lovers" from feuding families appear?|Romeo and Juliet
Plays|1|In which Shakespeare play do three witches predict that the title character will become king?|Macbeth
Plays|2|In which Shakespeare play does the character Shylock demand a "pound of flesh"?|The Merchant of Venice
Plays|2|In which Shakespeare play does Puck appear?|A Midsummer Night's Dream
Plays|2|In which Shakespeare play does Prospero appear?|The Tempest
Plays|2|In which Shakespeare play is Iago the villain?|Othello
Plays|2|In which Shakespeare play does an old king divide his kingdom among his daughters?|King Lear
Plays|2|In which Shakespeare play does Malvolio wear yellow cross-gartered stockings?|Twelfth Night
Plays|2|In which Shakespeare play does the line "Friends, Romans, countrymen, lend me your ears" appear?|Julius Caesar
Plays|2|In which Shakespeare play does the line "Now is the winter of our discontent" appear?|Richard III
Plays|2|In which Shakespeare play does the line "All the world's a stage" appear?|As You Like It
Plays|2|In which Shakespeare play does the stage direction "Exit, pursued by a bear" appear?|The Winter's Tale
Plays|2|In which Shakespeare play does Katherina get "tamed" by Petruchio?|The Taming of the Shrew
Plays|2|In which Shakespeare play does Beatrice spar with Benedick?|Much Ado About Nothing
Plays|2|In which Shakespeare play does Falstaff first appear?|Henry IV, Part 1
Plays|2|In which Shakespeare play does the St Crispin's Day speech appear?|Henry V
Plays|2|In which Shakespeare play is Yorick's skull held?|Hamlet
Plays|2|In which Shakespeare play does the line "Out, damned spot!" appear?|Macbeth
Plays|2|In which Shakespeare play does the line "If music be the food of love, play on" appear?|Twelfth Night
Plays|2|In which Shakespeare play does the line "A horse! a horse! my kingdom for a horse!" appear?|Richard III
Plays|2|In which Shakespeare play does the line "Et tu, Brute?" appear?|Julius Caesar
Plays|2|In which Shakespeare play does the line "Something is rotten in the state of Denmark" appear?|Hamlet
Plays|2|In which Shakespeare play does the line "The course of true love never did run smooth" appear?|A Midsummer Night's Dream
Plays|2|In which Shakespeare play does the line "We are such stuff as dreams are made on" appear?|The Tempest
Plays|2|In which Shakespeare play does the line "Is this a dagger which I see before me?" appear?|Macbeth
Plays|2|In which Shakespeare play does the line "The quality of mercy is not strained" appear?|The Merchant of Venice
Plays|2|In which Shakespeare play does Bottom get an ass's head?|A Midsummer Night's Dream
Plays|2|In which Shakespeare play does the character Caliban appear?|The Tempest
Plays|2|In which Shakespeare play do Rosencrantz and Guildenstern appear?|Hamlet
Plays|2|In which Shakespeare play does Desdemona appear?|Othello
Plays|2|In which Shakespeare play do Goneril and Regan appear?|King Lear
Plays|2|In which Shakespeare play does Mercutio appear?|Romeo and Juliet
Plays|2|In which Shakespeare play does Ophelia appear?|Hamlet
Plays|2|In which Shakespeare play do Titania and Oberon appear?|A Midsummer Night's Dream
Plays|2|In which Shakespeare play does Lady Macbeth sleepwalk?|Macbeth
Plays|2|In which Shakespeare play does Viola disguise herself as Cesario?|Twelfth Night
Plays|2|In which Shakespeare play does Portia disguise herself as a lawyer?|The Merchant of Venice
Plays|2|In which Shakespeare play does Rosalind disguise herself as Ganymede?|As You Like It
Plays|3|In which Shakespeare play does Lavinia have her hands cut off?|Titus Andronicus
Plays|3|In which Shakespeare play do Antipholus and Dromio twins cause confusion?|The Comedy of Errors
Plays|3|In which Shakespeare play does the Egyptian queen die from an asp's bite?|Antony and Cleopatra
Plays|3|In which Shakespeare play does a misanthrope abandon Athens?|Timon of Athens
Plays|3|In which Shakespeare play does Imogen appear?|Cymbeline
Plays|3|In which Shakespeare play does Angelo demand Isabella's virtue?|Measure for Measure
Plays|3|In which Shakespeare play does Coriolanus appear as a Roman general?|Coriolanus
Plays|3|In which Shakespeare play does Pericles appear as Prince of Tyre?|Pericles, Prince of Tyre
Plays|3|In which Shakespeare play does Hermione appear to come back to life as a statue?|The Winter's Tale
Plays|3|In which Shakespeare play does Falstaff woo two married women?|The Merry Wives of Windsor
Plays|3|In which Shakespeare play does Helena pursue Bertram?|All's Well That Ends Well
Plays|3|In which Shakespeare play do Proteus and Valentine appear?|The Two Gentlemen of Verona
Plays|3|In which Shakespeare play does the King of Navarre swear off women?|Love's Labour's Lost
Plays|3|In which Shakespeare play does Cressida appear?|Troilus and Cressida
Plays|3|In which Shakespeare play does Banquo's ghost appear at a feast?|Macbeth
Plays|3|In which Shakespeare play does the Fool accompany the king on the heath?|King Lear
Plays|3|In which Shakespeare play does Brutus appear?|Julius Caesar
Plays|3|In which Shakespeare play does Joan of Arc (Joan la Pucelle) appear?|Henry VI, Part 1
Plays|2|In which Italian city is Romeo and Juliet set?|Verona
Plays|2|In which Danish castle is Hamlet set?|Elsinore (Kronborg)
Plays|2|What is the name of the theatre built in 1599 where many of Shakespeare's plays were performed?|The Globe Theatre
Plays|2|In which town was William Shakespeare born?|Stratford-upon-Avon
Plays|2|What was the name of Shakespeare's wife?|Anne Hathaway
Plays|2|What was the name of Shakespeare's son, who died aged 11?|Hamnet
Plays|2|In what year did William Shakespeare die?|1616
Plays|2|How many sonnets did Shakespeare publish?|154
Plays|2|What is the name for the "Scottish play", considered unlucky to name in theatres?|Macbeth
Plays|2|Who wrote the play "Waiting for Godot"?|Samuel Beckett
Plays|2|Who wrote the play "Death of a Salesman"?|Arthur Miller
Plays|2|Who wrote the play "The Crucible"?|Arthur Miller
Plays|2|Who wrote the play "A Streetcar Named Desire"?|Tennessee Williams
Plays|2|Who wrote the play "Cat on a Hot Tin Roof"?|Tennessee Williams
Plays|2|Who wrote the play "The Glass Menagerie"?|Tennessee Williams
Plays|2|Who wrote the play "Pygmalion"?|George Bernard Shaw
Plays|2|Who wrote the play "An Inspector Calls"?|J. B. Priestley
Plays|2|Who wrote the play "Look Back in Anger"?|John Osborne
Plays|2|Who wrote the play "The Mousetrap"?|Agatha Christie
Plays|2|Who wrote the play "Doctor Faustus" in the Elizabethan era?|Christopher Marlowe
Plays|2|Who wrote the play "Faust" in German?|Johann Wolfgang von Goethe
Plays|2|Who wrote the play "A Doll's House"?|Henrik Ibsen
Plays|2|Who wrote the play "Hedda Gabler"?|Henrik Ibsen
Plays|2|Who wrote the play "The Seagull"?|Anton Chekhov
Plays|2|Who wrote the play "The Cherry Orchard"?|Anton Chekhov
Plays|2|Who wrote the play "Three Sisters"?|Anton Chekhov
Plays|2|Who wrote the play "Oedipus Rex"?|Sophocles
Plays|2|Who wrote the play "Antigone"?|Sophocles
Plays|2|Who wrote the play "Medea"?|Euripides
Plays|2|Who wrote the trilogy "The Oresteia"?|Aeschylus
Plays|2|Who wrote the comedy "Lysistrata"?|Aristophanes
Plays|2|Who wrote the play "Tartuffe"?|Molière
Plays|2|Who wrote the play "Cyrano de Bergerac"?|Edmond Rostand
Plays|2|Who wrote the play "The Birthday Party"?|Harold Pinter
Plays|2|Who wrote the play "The Caretaker"?|Harold Pinter
Plays|2|Who wrote the play "Rosencrantz and Guildenstern Are Dead"?|Tom Stoppard
Plays|2|Who wrote the play "Arcadia"?|Tom Stoppard
Plays|2|Who wrote the play "Equus"?|Peter Shaffer
Plays|2|Who wrote the play "Amadeus"?|Peter Shaffer
Plays|2|Who wrote the play "Educating Rita"?|Willy Russell
Plays|2|Who wrote the musical "Blood Brothers"?|Willy Russell
Plays|2|Who wrote the play "Abigail's Party"?|Mike Leigh
Plays|2|Who wrote the play "Top Girls"?|Caryl Churchill
Plays|2|Who wrote the play "The History Boys"?|Alan Bennett
Plays|2|Who wrote the monologues "Talking Heads"?|Alan Bennett
Plays|2|Who wrote the play "Jerusalem" (2009)?|Jez Butterworth
Plays|2|Who wrote the play "The Importance of Being Earnest"?|Oscar Wilde
Plays|2|Who wrote the play "Lady Windermere's Fan"?|Oscar Wilde
Plays|2|Who wrote the play "She Stoops to Conquer"?|Oliver Goldsmith
Plays|2|Who wrote the play "The School for Scandal"?|Richard Brinsley Sheridan
Plays|2|Who wrote the play "The Rivals", featuring Mrs Malaprop?|Richard Brinsley Sheridan
Plays|2|Who wrote the play "The Playboy of the Western World"?|J. M. Synge
Plays|2|Who wrote the play "Juno and the Paycock"?|Seán O'Casey
Plays|2|Who wrote the play "Dancing at Lughnasa"?|Brian Friel
Plays|2|Who wrote the play "Long Day's Journey into Night"?|Eugene O'Neill
Plays|2|Who wrote the play "Who's Afraid of Virginia Woolf?"|Edward Albee
Plays|2|Who wrote the play "Our Town"?|Thornton Wilder
Plays|2|Who wrote the play "A Raisin in the Sun"?|Lorraine Hansberry
Plays|2|Who wrote the play "Fences"?|August Wilson
Plays|2|Who wrote the play "Angels in America"?|Tony Kushner
Plays|2|Who wrote the play "Glengarry Glen Ross"?|David Mamet
Plays|2|Who wrote the play "Blithe Spirit"?|Noël Coward
Plays|2|Who wrote the play "Private Lives"?|Noël Coward
Plays|2|Who wrote the play "Journey's End" about World War I?|R. C. Sherriff
Plays|2|Who wrote the play "Peter Pan, or the Boy Who Wouldn't Grow Up"?|J. M. Barrie
Plays|2|Who wrote the play "The Real Inspector Hound"?|Tom Stoppard
Plays|3|Who wrote the play "Volpone"?|Ben Jonson
Plays|3|Who wrote the play "The Duchess of Malfi"?|John Webster
Plays|3|Who wrote the play "The Spanish Tragedy"?|Thomas Kyd
Plays|3|Who wrote the play "Tamburlaine the Great"?|Christopher Marlowe
Plays|3|Who wrote the play "The Jew of Malta"?|Christopher Marlowe
Plays|3|Who wrote the play "Mother Courage and Her Children"?|Bertolt Brecht
Plays|3|Who wrote "The Threepenny Opera" text?|Bertolt Brecht
Plays|3|Who wrote the play "Six Characters in Search of an Author"?|Luigi Pirandello
Plays|3|Who wrote the play "Blood Wedding"?|Federico García Lorca
Plays|3|Who wrote the play "No Exit" (Huis Clos)?|Jean-Paul Sartre
Plays|3|Who wrote the play "Rhinoceros"?|Eugène Ionesco
Plays|3|Who wrote the play "The Bald Soprano"?|Eugène Ionesco
Plays|3|Who wrote the play "Endgame"?|Samuel Beckett
Plays|3|Who wrote the play "Krapp's Last Tape"?|Samuel Beckett
Plays|3|Who wrote the play "The Homecoming"?|Harold Pinter
Plays|3|Who wrote the play "Betrayal"?|Harold Pinter
Plays|3|Who wrote the play "Noises Off"?|Michael Frayn
Plays|3|Who wrote the play "Copenhagen"?|Michael Frayn
Plays|3|Who wrote the play "Art"?|Yasmina Reza
Plays|3|Who wrote the play "Shirley Valentine"?|Willy Russell
Plays|3|Who wrote the play "The Norman Conquests" trilogy?|Alan Ayckbourn
Plays|3|Who wrote the play "Absurd Person Singular"?|Alan Ayckbourn
Plays|3|Who wrote the play "The Ferryman"?|Jez Butterworth
Plays|3|Who wrote the play "Fleabag" as a one-woman show?|Phoebe Waller-Bridge
Plays|3|Who wrote the play "Translations"?|Brian Friel
Plays|3|Who wrote the play "The Plough and the Stars"?|Seán O'Casey
Plays|3|Who wrote the play "Saint Joan"?|George Bernard Shaw
Plays|3|Who wrote the play "Man and Superman"?|George Bernard Shaw
Plays|3|Who wrote the play "Major Barbara"?|George Bernard Shaw
Plays|3|Who wrote the play "Hay Fever"?|Noël Coward
Plays|3|Who wrote the play "The Iceman Cometh"?|Eugene O'Neill
Plays|3|Who wrote the play "Sweet Bird of Youth"?|Tennessee Williams
Plays|3|Who wrote the play "A View from the Bridge"?|Arthur Miller
Plays|3|Who wrote the play "All My Sons"?|Arthur Miller
Plays|3|Who wrote the play "The Lion in Winter"?|James Goldman
Plays|3|Who wrote the play "The Mousetrap", the longest-running West End play?|Agatha Christie
""", 4)
for sub, d, q, a in shakes:
    b.add(sub, int(d), q, a)

misc = table("""
Literary Facts|2|What is the pen name of Samuel Clemens?|Mark Twain
Literary Facts|2|What is the pen name of Mary Ann Evans?|George Eliot
Literary Facts|2|What is the pen name of Eric Arthur Blair?|George Orwell
Literary Facts|2|What is the pen name of Charles Lutwidge Dodgson?|Lewis Carroll
Literary Facts|2|What is the pen name of Theodor Geisel?|Dr. Seuss
Literary Facts|2|What pen names did the Brontë sisters use?|Currer, Ellis and Acton Bell
Literary Facts|2|What is the pen name of François-Marie Arouet?|Voltaire
Literary Facts|2|What is the pen name of Hector Hugh Munro?|Saki
Literary Facts|2|What is the pen name used by J. K. Rowling for her crime novels?|Robert Galbraith
Literary Facts|2|What is the pen name of David Cornwell?|John le Carré
Literary Facts|2|What is the pen name of Amandine Dupin?|George Sand
Literary Facts|3|What is the pen name of Ruth Rendell for some of her novels?|Barbara Vine
Literary Facts|3|What pen name did Agatha Christie use for romance novels?|Mary Westmacott
Literary Facts|3|What is the pen name of Alice Mary Norton, who wrote science fiction?|Andre Norton
Literary Facts|3|What is the real first name of the author O. Henry?|William (William Sydney Porter)
Literary Facts|3|What is the full name of the poet known as H.D.?|Hilda Doolittle
Literary Facts|3|What does the "J. R. R." in J. R. R. Tolkien stand for?|John Ronald Reuel
Literary Facts|3|What does the "C. S." in C. S. Lewis stand for?|Clive Staples
Literary Facts|3|What does the "P. G." in P. G. Wodehouse stand for?|Pelham Grenville
Literary Facts|3|What does the "H. G." in H. G. Wells stand for?|Herbert George
Literary Facts|3|What does the "E. M." in E. M. Forster stand for?|Edward Morgan
Literary Facts|3|What does the "T. S." in T. S. Eliot stand for?|Thomas Stearns
Literary Facts|3|What does the "W. B." in W. B. Yeats stand for?|William Butler
Literary Facts|3|What does the "A. A." in A. A. Milne stand for?|Alan Alexander
Literary Facts|3|What does the "J. M." in J. M. Barrie stand for?|James Matthew
Literary Facts|2|Which fictional detective lives at 221B Baker Street?|Sherlock Holmes
Literary Facts|2|Which fictional detective was created by Agatha Christie and is Belgian?|Hercule Poirot
Literary Facts|2|Which elderly amateur detective lives in St Mary Mead?|Miss Marple
Literary Facts|2|Which fictional detective was created by Ian Rankin and works in Edinburgh?|John Rebus
Literary Facts|2|Which fictional detective was created by Colin Dexter and works in Oxford?|Inspector Morse
Literary Facts|2|Which fictional detective was created by Georges Simenon?|Jules Maigret
Literary Facts|2|Which fictional Swedish detective was created by Henning Mankell?|Kurt Wallander
Literary Facts|2|Which fictional private eye was created by Raymond Chandler?|Philip Marlowe
Literary Facts|2|Which fictional detective was created by Dashiell Hammett in The Maltese Falcon?|Sam Spade
Literary Facts|2|Which fictional priest-detective was created by G. K. Chesterton?|Father Brown
Literary Facts|2|Which fictional aristocratic detective was created by Dorothy L. Sayers?|Lord Peter Wimsey
Literary Facts|2|Which fictional monk-detective was created by Ellis Peters?|Brother Cadfael
Literary Facts|2|Which fictional detective was created by Alexander McCall Smith in Botswana?|Precious Ramotswe
Literary Facts|2|Which fictional detective, a former military policeman, was created by Lee Child?|Jack Reacher
Literary Facts|2|Which fictional detective was created by Michael Connelly in Los Angeles?|Harry Bosch
Literary Facts|2|Which fictional detective, a war veteran, was created by Robert Galbraith?|Cormoran Strike
Literary Facts|2|Which fictional spy was created by Ian Fleming?|James Bond
Literary Facts|2|Which fictional boy wizard has a lightning-bolt scar?|Harry Potter
Literary Facts|2|What is the name of the Hogwarts headmaster for most of the Harry Potter books?|Albus Dumbledore
Literary Facts|2|What is the name of Harry Potter's owl?|Hedwig
Literary Facts|2|What is the name of the sport played on broomsticks in Harry Potter?|Quidditch
Literary Facts|2|What is the name of the train that takes students to Hogwarts?|Hogwarts Express
Literary Facts|2|From which London station platform does the Hogwarts Express depart?|Platform 9¾, King's Cross
Literary Facts|2|What are the four Hogwarts houses?|Gryffindor, Hufflepuff, Ravenclaw and Slytherin
Literary Facts|2|What is the name of the Weasleys' home?|The Burrow
Literary Facts|2|What is the name of the village near Hogwarts?|Hogsmeade
Literary Facts|2|What is the name of Hagrid's three-headed dog?|Fluffy
Literary Facts|2|What is the name of the house-elf freed by Harry?|Dobby
Literary Facts|2|What is the final book in the Harry Potter series?|Harry Potter and the Deathly Hallows
Literary Facts|2|What is the name of the land where The Lord of the Rings is set?|Middle-earth
Literary Facts|2|What is the name of the region where hobbits live?|The Shire
Literary Facts|2|What is the name of the fictional land in C. S. Lewis's children's books?|Narnia
Literary Facts|2|What is the name of the fictional land Gulliver visits with tiny people?|Lilliput
Literary Facts|2|What is the name of the land of giants Gulliver visits?|Brobdingnag
Literary Facts|2|What is the name of the fictional county in Thomas Hardy's novels?|Wessex
Literary Facts|2|What is the name of the fictional town in Dylan Thomas's Under Milk Wood?|Llareggub
Literary Facts|2|What is the name of the fictional world in Terry Pratchett's novels?|Discworld
Literary Facts|2|What is the name of the fictional continent in A Song of Ice and Fire where most action happens?|Westeros
Literary Facts|2|What is the name of the boarding school in Enid Blyton's Malory Towers? — skip|-
Literary Facts|2|What is the name of the fictional town where Anne of Green Gables lives?|Avonlea
Literary Facts|2|What is the name of the plantation in Gone with the Wind?|Tara
Literary Facts|2|What is the name of the house in Wuthering Heights' rival estate?|Thrushcross Grange
Literary Facts|2|What is the name of the estate in Rebecca?|Manderley
Literary Facts|2|What is the name of Mr Rochester's house in Jane Eyre?|Thornfield Hall
Literary Facts|2|What is the name of Mr Darcy's estate in Pride and Prejudice?|Pemberley
Literary Facts|2|What is the name of the ship in Moby-Dick?|Pequod
Literary Facts|2|What is the name of Captain Nemo's submarine?|Nautilus
Literary Facts|2|What is the name of the ship in Treasure Island?|Hispaniola
Literary Facts|2|What is the name of the ship in Swallows and Amazons? — two boats: Swallow and Amazon|Swallow and Amazon
Literary Facts|2|What is the name of the dog in The Famous Five?|Timmy
Literary Facts|2|What is the name of Tintin's dog?|Snowy
Literary Facts|2|Who created the comic character Tintin?|Hergé
Literary Facts|2|Who created the comic characters Asterix and Obelix?|René Goscinny and Albert Uderzo
Literary Facts|2|What is the name of Asterix's village's druid?|Getafix
Literary Facts|2|Who wrote the Discworld series?|Terry Pratchett
Literary Facts|2|Who wrote the Chronicles of Narnia?|C. S. Lewis
Literary Facts|2|Who wrote the Hunger Games trilogy?|Suzanne Collins
Literary Facts|2|Who wrote the His Dark Materials trilogy?|Philip Pullman
Literary Facts|2|Who wrote the Percy Jackson series?|Rick Riordan
Literary Facts|2|Who wrote the A Song of Ice and Fire series?|George R. R. Martin
Literary Facts|2|Who wrote the Bridgerton novels?|Julia Quinn
Literary Facts|2|Who wrote the Outlander novels?|Diana Gabaldon
Literary Facts|2|Who wrote the Jack Reacher novels?|Lee Child
Literary Facts|2|Who wrote the Rebus novels?|Ian Rankin
Literary Facts|2|Who wrote the Sharpe novels?|Bernard Cornwell
Literary Facts|2|Who wrote the Hornblower novels?|C. S. Forester
Literary Facts|2|Who wrote the Aubrey-Maturin series, including Master and Commander?|Patrick O'Brian
Literary Facts|2|Who wrote the Flashman novels?|George MacDonald Fraser
Literary Facts|2|Who wrote the Poldark novels?|Winston Graham
Literary Facts|2|Who wrote the Barsetshire novels, including The Warden?|Anthony Trollope
Literary Facts|2|Who wrote the Jeeves and Wooster stories?|P. G. Wodehouse
Literary Facts|2|Who wrote the Just William stories?|Richmal Crompton
Literary Facts|2|Who wrote the Mr Men books?|Roger Hargreaves
Literary Facts|2|Who wrote the Thomas the Tank Engine stories (The Railway Series)?|Rev. W. Awdry
Literary Facts|2|Who wrote the Moomin books?|Tove Jansson
Literary Facts|2|Who wrote the Goosebumps series?|R. L. Stine
Literary Facts|2|Who wrote the Alex Rider series?|Anthony Horowitz
Literary Facts|2|Who wrote the Twilight series?|Stephenie Meyer
Literary Facts|2|Who wrote the Mr Gum books?|Andy Stanton
Literary Facts|2|Who wrote the Wimpy Kid series?|Jeff Kinney
Literary Facts|2|Who wrote the Bridget Jones novels?|Helen Fielding
Literary Facts|2|Who wrote the Inspector Morse novels?|Colin Dexter
Literary Facts|2|Who wrote the Inspector Wexford novels?|Ruth Rendell
Literary Facts|2|Who wrote the Adam Dalgliesh novels?|P. D. James
Literary Facts|2|Who wrote the Maigret novels?|Georges Simenon
Literary Facts|2|Who wrote the Millennium trilogy, beginning with The Girl with the Dragon Tattoo?|Stieg Larsson
Literary Facts|2|Who wrote the Wallander novels?|Henning Mankell
Literary Facts|2|Who wrote the No. 1 Ladies' Detective Agency series?|Alexander McCall Smith
Literary Facts|2|Who wrote the Hannibal Lecter novels?|Thomas Harris
Literary Facts|2|Who wrote the Earthsea series?|Ursula K. Le Guin
Literary Facts|2|Who wrote the Foundation series?|Isaac Asimov
Literary Facts|2|Who wrote the Dune series?|Frank Herbert
Literary Facts|3|What is the name of the annual prize for the best novel in English, published in the UK and Ireland?|Booker Prize
Literary Facts|3|Who was the first author to win the Booker Prize twice?|J. M. Coetzee
Literary Facts|3|Which author won the Booker Prize twice for Wolf Hall and Bring Up the Bodies?|Hilary Mantel
Literary Facts|3|Which novel won the Booker Prize in 1981 and the "Booker of Bookers"?|Midnight's Children
Literary Facts|3|Which novel won the Booker Prize in 2002?|Life of Pi
Literary Facts|3|Which novel won the Booker Prize in 1989?|The Remains of the Day
Literary Facts|3|Which novel won the Booker Prize in 1997?|The God of Small Things
Literary Facts|3|Which novel won the Booker Prize in 2020?|Shuggie Bain
Literary Facts|3|Which novel won the Booker Prize in 2019, shared by two books?|The Testaments and Girl, Woman, Other
Literary Facts|3|Which British author won the Nobel Prize in Literature in 2007?|Doris Lessing
Literary Facts|3|Which British-Japanese author won the Nobel Prize in Literature in 2017?|Kazuo Ishiguro
Literary Facts|3|Which American singer-songwriter won the Nobel Prize in Literature in 2016?|Bob Dylan
Literary Facts|3|Which British prime minister won the Nobel Prize in Literature in 1953?|Winston Churchill
Literary Facts|3|Which Irish poet won the Nobel Prize in Literature in 1995?|Seamus Heaney
Literary Facts|3|Which Irish poet won the Nobel Prize in Literature in 1923?|W. B. Yeats
Literary Facts|3|Which author of The Jungle Book became the youngest Nobel Literature laureate in 1907?|Rudyard Kipling
Literary Facts|3|Which French author declined the Nobel Prize in Literature in 1964?|Jean-Paul Sartre
Literary Facts|3|What is the name of the American prize for fiction, journalism and music established by a newspaper publisher?|Pulitzer Prize
Literary Facts|3|Which British honour is given to a poet appointed by the monarch?|Poet Laureate
Literary Facts|3|Who was the first female UK Poet Laureate?|Carol Ann Duffy
Literary Facts|3|Who was UK Poet Laureate from 1850 to 1892?|Alfred, Lord Tennyson
Literary Facts|3|Who was UK Poet Laureate from 1984 to 1998?|Ted Hughes
Literary Facts|3|Who was appointed UK Poet Laureate in 2019?|Simon Armitage
Literary Facts|3|Who was UK Poet Laureate from 1972 to 1984?|John Betjeman
Literary Facts|3|Which poet is buried in Westminster Abbey's Poets' Corner as its first occupant?|Geoffrey Chaucer
Literary Facts|3|Which novel begins "It was the best of times, it was the worst of times"?|A Tale of Two Cities
Literary Facts|3|Which novel begins "Call me Ishmael"?|Moby-Dick
Literary Facts|3|Which novel begins "Last night I dreamt I went to Manderley again"?|Rebecca
Literary Facts|3|Which novel begins "It was a bright cold day in April, and the clocks were striking thirteen"?|Nineteen Eighty-Four
Literary Facts|3|Which novel begins "All happy families are alike; each unhappy family is unhappy in its own way"?|Anna Karenina
Literary Facts|3|Which novel begins "In a hole in the ground there lived a hobbit"?|The Hobbit
Literary Facts|3|Which novel begins "Mr and Mrs Dursley, of number four, Privet Drive"?|Harry Potter and the Philosopher's Stone
Literary Facts|3|Which novel begins "Marley was dead: to begin with"?|A Christmas Carol
Literary Facts|3|Which novel begins "The past is a foreign country: they do things differently there"?|The Go-Between
Literary Facts|3|Who wrote The Go-Between?|L. P. Hartley
Literary Facts|3|Which novel begins "Happy families are all alike" — skip|-
Literary Facts|3|Which novel begins "There was no possibility of taking a walk that day"?|Jane Eyre
Literary Facts|3|Which novel begins "Whether I shall turn out to be the hero of my own life"?|David Copperfield
Literary Facts|3|Which novel begins "Lolita, light of my life"?|Lolita
Literary Facts|3|Which novel begins "It was a pleasure to burn"?|Fahrenheit 451
Literary Facts|3|Which novel begins "Many years later, as he faced the firing squad"?|One Hundred Years of Solitude
Literary Facts|3|Which novel begins "As Gregor Samsa awoke one morning from uneasy dreams"?|The Metamorphosis
Literary Facts|3|Which novel begins "All children, except one, grow up"?|Peter Pan
Literary Facts|3|Which novel begins "Where's Papa going with that axe?"|Charlotte's Web
Literary Facts|3|Which novel begins "The sky above the port was the color of television, tuned to a dead channel"?|Neuromancer
Literary Facts|4|Which famous diarist wrote in shorthand during the 1660s?|Samuel Pepys
Literary Facts|4|Who compiled the 1755 Dictionary of the English Language?|Samuel Johnson
Literary Facts|4|Who wrote the biography The Life of Samuel Johnson?|James Boswell
Literary Facts|4|Which group of writers included Virginia Woolf and E. M. Forster?|Bloomsbury Group
Literary Facts|4|Which group of writers, including Tolkien and C. S. Lewis, met at an Oxford pub?|The Inklings
Literary Facts|4|What was the name of the Oxford pub where the Inklings met?|The Eagle and Child
Literary Facts|4|Which Romantic poets were known as the "Lake Poets"?|Wordsworth, Coleridge and Southey
Literary Facts|4|In which Lake District village did William Wordsworth live at Dove Cottage?|Grasmere
Literary Facts|4|In which Yorkshire village did the Brontës live?|Haworth
Literary Facts|4|In which Hampshire village is Jane Austen's House?|Chawton
Literary Facts|4|In which city is Charles Dickens buried? — Westminster Abbey|-
Literary Facts|4|What is the name for a novel told through letters?|Epistolary novel
Literary Facts|4|What is the name for a coming-of-age novel?|Bildungsroman
Literary Facts|4|What is the name for a novel whose story is based on real events but uses fictional names?|Roman à clef
Literary Facts|4|What is the name for a 14-line poem?|Sonnet
Literary Facts|4|What is the name for a three-line Japanese poem of 5-7-5 syllables?|Haiku
Literary Facts|4|What is the name for a humorous five-line poem with an AABBA rhyme scheme?|Limerick
Literary Facts|4|What is the name for a 19-line poem with two refrains, like "Do Not Go Gentle"?|Villanelle
Literary Facts|4|What is the name for unrhymed iambic pentameter?|Blank verse
Literary Facts|4|What is the name for poetry without regular rhyme or metre?|Free verse
Literary Facts|4|What is the name for a long narrative poem about heroic deeds?|Epic
Literary Facts|4|What is the name for a poem lamenting the dead?|Elegy
Literary Facts|4|What is the name for a lyric poem addressed to a subject, often praising it?|Ode
Literary Facts|4|What is the name for a pair of rhyming lines?|Couplet
Literary Facts|4|What is the name for a four-line stanza?|Quatrain
Literary Facts|4|What is the name for the repetition of initial consonant sounds?|Alliteration
Literary Facts|4|What is the name for a word that imitates the sound it describes?|Onomatopoeia
Literary Facts|4|What is the name for giving human qualities to non-human things?|Personification
Literary Facts|4|What is the name for an exaggerated statement not meant literally?|Hyperbole
Literary Facts|4|What is the name for a comparison using "like" or "as"?|Simile
Literary Facts|4|What is the name for a figure of speech combining contradictory terms, like "deafening silence"?|Oxymoron
Literary Facts|4|What is the name for a story's central conflict reaching its turning point?|Climax
Literary Facts|4|What is the name for a narrator whose credibility is compromised?|Unreliable narrator
Literary Facts|4|What is the name for an interruption of a story to show earlier events?|Flashback
Literary Facts|4|What is the name for a hint of what is to come later in a story?|Foreshadowing
Literary Facts|4|What is the name for the main character in a story?|Protagonist
Literary Facts|4|What is the name for the character who opposes the main character?|Antagonist
Literary Facts|4|What is the name for an unexpected plot device that resolves a story, literally "god from the machine"?|Deus ex machina
""", 4)
for sub, d, q, a in misc:
    if a == "-" or "skip" in q or "— two boats" in q:
        continue
    b.add(sub, int(d), q, a)

b.write()
