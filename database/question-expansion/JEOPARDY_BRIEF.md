# Extra rules for TV quiz clue facts (read after REWRITE_BRIEF.md)

The input TSV here has different columns: ref, band, show_category, clue, answer. Everything in REWRITE_BRIEF.md
still applies (fresh wording, standalone, one answer, output format), with "original question" meaning the clue.

## Reading a clue
- The clue is a statement, not a question. "this", "these", "he" or "she" stands for the answer. The
  show_category gives context the clue leaves out (e.g. category "U.S. STATES" + "Its capital is Juneau" means
  the answer is a state). Work out the plain fact first, then write a new question from a different angle.
- Words in brackets in the answer are optional parts: "(Mary) Surratt" -> "Mary Surratt". Give the full,
  correctly spelled canonical answer (e.g. "Cortez" -> "Hernán Cortés", "Birth of a Nation" -> "The Birth of a
  Nation"). Drop leading "a/an" unless part of a title. Keep answers short and natural.
- Facts date from the 1980s. Anything that may have changed since (who holds an office or record, "the newest",
  "the largest", company ownership, prices, statistics, populations, living people's status) -> keep=0
  "may be out of date", unless you are sure it is still true today and the question is worded so it stays true
  (e.g. "In 1985, who ..." is fine for a fixed historical event).

## Also drop (keep=0) when
- the clue is wordplay or a pun with no real fact behind it (rhymes, puns in quotes, hidden words, letter
  counts, "category in quotes" games, fill-in-the-missing-word quotes where the answer is just the next words of
  a proverb that a fresh question can't ask cleanly) -> "wordplay only";
- it is a quote completion or depends on the exact clue wording -> "needs clue wording";
- it is about a 1980s or 1990s news story, ad campaign, minor celebrity or TV moment nobody remembers now -> "too
  obscure / dated";
- only a specialist or someone who watched 1990s American TV would know it. Be strict about general-audience
  appeal: expect to keep roughly three quarters of a chunk, not nearly all of it -> "too obscure";
- the answer is a description or phrase rather than a name or term (e.g. "grow two back") -> "answer is a
  description".

## Never
- Never mention the show, its host, "clue", "category", "board", dollar values or "daily double" in a question.
- Never write "this X" riddle style; write a direct question: "Which queen led the Dutch government from London
  during the Second World War?"

## Difficulty
Use the band column: pick 1-4 inside the band (e.g. band 2-3 -> 2 or 3). You may go ONE step easier than the
band's low end when the fact is genuinely well known to a general UK/US adult audience (e.g. Red Square in band
2-3 may be 1). Never go above the band's high end.

## Output
Same TSV columns as REWRITE_BRIEF.md: ref, keep, question, answer, category, sub_category, difficulty, reason.
Expect roughly half to two thirds of rows to be usable.
