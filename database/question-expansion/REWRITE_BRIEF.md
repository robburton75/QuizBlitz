# Rewrite task: new quiz questions from trivia facts

You get a TSV file of facts taken from an old trivia set. Columns: ref, source_category, original_question, answer.
The original question is ONLY a source of the fact. Your job: for each row, work out the underlying fact
(subject + answer) and write a BRAND NEW quiz question in your own fresh wording that has that answer.

## Hard rules for the new question
- Fresh wording. Do NOT reuse the original's sentence structure or distinctive phrases. Restructure: change the
  angle (e.g. "Kabul is the capital of which country?" is NOT allowed when answer is Kabul; instead
  "Which city serves as Afghanistan's capital?"). Never copy runs of 5+ words from the original except
  unavoidable proper names/titles. Change the opening and the structure; inserting or swapping one word
  ("At what age did X start..." -> "At roughly what age did X begin...") is NOT enough. Generic stems like
  "What is the name of" should also be avoided when the original used them; ask from a different angle.
- Must stand alone with NO options shown: never "Which of these/the following", never refer to options, pictures,
  audio or "this person" riddles that only work as multiple choice.
- One unambiguous correct answer. If several answers could be right, add a detail that pins it, or drop the row.
- Short: question ideally <= 120 characters, never over 170. Plain British-neutral English, ends with "?".
- Answer: short (<= 40 chars), correctly spelled canonical form (fix typos, e.g. "Brett Farve" -> "Brett Favre",
  "Dagobagh" -> "Dagobah"). Don't give the answer away in the question.
- Do NOT write wrong answers/distractors.

## Drop the row (keep=0) when
- you believe the stated answer is wrong or doubtful, or the fact is out of date / time-sensitive
  (records, "current", ages, totals that change, anything after ~2010 that may have changed);
- it is yes/no, multiple-answer, opinion-based, a riddle/brain-teaser without a fixed fact, needs the options, or
  is too obscure/trivial to be fun for a general audience (e.g. a minor episode detail of an obscure show);
- it is offensive or about tragedy in a way unsuitable for a light social-media quiz.
Give a 2-4 word reason.

## Category (must be one of these exact names) and sub_category
Geography, History, Science, Sport, General Knowledge, Mythology, Music, Film, Television, Celebrity,
Entertainment, Literature, Language, Art, Natural World, Technology, Food & Drink, Hobbies & Pastimes
Pick by the fact, not the source category. Religion facts -> History (sub "Religion") or Mythology if myth.
Video games -> Entertainment / Video Games. Animals & plants -> Natural World.
Prefer these existing sub-categories where one fits (else a short sensible new one):
- Geography: Capitals, Cities, Countries, Mountains, Rivers, Lakes, Islands, Oceans & Seas, Deserts, US States, Landmarks, Demonyms, Physical Geography, World Geography
- History: Ancient History, Medieval History, Early Modern History, Modern History, Wars & Battles, Monarchs & Rulers, US Presidents, UK Prime Ministers, Politics & Leaders, Exploration, Inventions & Discoveries, Treaties & Documents, Religion, History Trivia
- Science: Human Body, Chemistry - Concepts, Elements, Physics Fundamentals, Space & Astronomy, Earth Science, Scientists, Scientific Discoveries, Units
- Sport: Football, American Football, Basketball, Baseball, Ice Hockey, Tennis, Golf, Cricket, Rugby, Motorsport, Olympics, Boxing & Combat Sports, Horse Racing, Cycling, Rules, Other Sports
- Music: Songs & Artists, Bands & Members, Albums, Classical Music, Musical Instruments, Music Theory, Music Awards, Music Facts
- Film: Actors & Roles, Directors, Film Characters, Films, Film Quotes, Oscars, Release Years, Film Trivia
- Television: Actors & Roles, TV Characters, TV Shows & Series, Catchphrases, Game Shows, Presenters, Settings, TV History
- Celebrity: Births, Marriages, Awards, Debuts, Celebrity Facts
- Literature: Books & Authors, Characters, Plays, Poetry, Awards, Literary Facts
- Language: Definitions, Etymology, Idioms & Phrases, Word Types & Terms, World Languages, Abbreviations, Foreign Phrases
- Natural World: Animal Facts, Animal Groups & Terms, Baby Animals, Plants & Trees, Habitats & Ecosystems, Oceans & Marine Life, Dog Breeds, Animal Classification
- Mythology: Greek & Roman, Norse, Egyptian Mythology - Roles, Creatures, Heroes, Gods
- Others: General Knowledge (Symbols, Firsts, Mixed), Art (Paintings, Artists, Movements, Museums), Technology (Computing, Inventions, Engineering, Acronyms), Food & Drink (Food Facts, Drinks, World Cuisine), Hobbies & Pastimes (Games, Crafts, Board Games, Card Games), Entertainment (Video Games, Theme Parks, Comics, Toys)

## Difficulty 1-4 for a general UK/US adult audience
1 Easy (most people know), 2 Medium, 3 Hard (enthusiasts), 4 Expert.

## Output
Write a TSV file (tab separated, header row, no quotes, no tabs inside fields) to the output path you are given:
ref	keep	question	answer	category	sub_category	difficulty	reason
For keep=0 rows leave question..difficulty empty and fill reason. Every input ref must appear exactly once.
Work through the whole file; write the output in several appends if long (e.g. 100 rows at a time with a bash
heredoc using a quoted delimiter like <<'EOF'). Check at the end that the row count matches the input.
Do not read or search any other files and do not use the web.

Give each dropped row its own specific reason after actually considering it; never drop rows in bulk to save time. Most facts (about two thirds) should be usable.
