/** One-based positions in one reviewed export. Keep bank content and SQL IDs local. */
import { createHash } from 'node:crypto';

type BookRow = {
  id: number; question: string; answer: string; wrongOptions: string[]; kind: 'Title' | 'Author';
  sources: { title: string; author: string; date: string; url: string }[];
  matched?: string[];
};

const fingerprint = (value: unknown) => createHash('sha256').update(JSON.stringify(value)).digest('hex');

const held = new Map<number, string>([
  [14, "Kafka leaves the creature’s exact nature unspecified. Use “vermin” or “insect-like creature”."],
  [16, "Clarify the connection through Hugh Auchincloss, who was stepfather to each at different times."],
  [54, "Billy Budd is usually classified as a novella. Call them works."],
  [69, "The Compsons also appear in other Faulkner works. Add a narrator or year."],
  [86, "Use “story” to avoid the disputed classification as a novella."],
  [91, "Distinguish the UK title from The Golden Compass and add a unique scene."],
  [105, "The text describes a boy who looks like a mouse. Avoid assuming his species."],
  [115, "Resolve the Kasper versus Casper spelling against the book edition."],
  [125, "Use released in 1984 to distinguish filming from release."],
  [129, "Specify that A Tramp Abroad is a later travel book. Roughing It intervened."],
  [143, "Specify first published novel. Verne had written earlier novels."],
  [147, "Use released in 1960 to distinguish filming from release."],
  [157, "Phrase the haunting as the governess’s account to preserve the story’s ambiguity."],
  [163, "Use released in 1939 to distinguish filming from release."],
  [165, "Confirm the international exhibitions separately from authorship."],
  [166, "The setting is Sullivan’s Island. Verify the rank and timing of the Charleston posting."],
  [168, "The book mentions the heat ray on Chobham Road and fires near Chobham. Specify the scene."],
  [188, "Specify first published novel. Malamud destroyed an earlier manuscript."],
  [198, "Distinguish the original title from the later nickname and identify the prosecuted publisher."],
  [209, "The story about the publisher’s wife and suppressed distribution is disputed."],
  [211, "The identity of the dreamer is an interpretation."],
  [212, "Give the complete name including de Maupassant or ask for given names."],
  [225, "The Lesters are former tenant farmers. Clarify their status."],
  [230, "Correct Lenny to Lennie."],
  [247, "The Sicilian overlaps the chronology of The Godfather. Specify Michael’s role."],
  [248, "Describe the governess’s reported sightings without assuming ghosts are real."],
  [259, "1913 is the publication date. Specify publication rather than composition."],
  [264, "Confirm exact opera titles and their number."],
  [275, "Check the claim about children’s suggestions for this particular volume."],
  [276, "Specify the interview or remove the claim about inspiration."],
  [278, "Distinguish literary interpretation from documented authorial intent."],
  [292, "The twins are forced to join Jack’s tribe. Clarify the point in the story."],
  [296, "Rewrite the relationship. West married Eileen, the inspiration for her sister’s stories."],
  [307, "Specify co-writing the musical’s book and sole authorship of the novel."],
  [311, "Confirm the proposed inspiration and the family connection."],
  [314, "Specify the war trilogy. Other novels intervened in publication order."],
  [322, "Ask for the story’s title. The insect is a beetle and the cipher gives directions."],
  [330, "Use the full Dowson poem title or qualify Cynara as its familiar short name."],
  [338, "The outbreak in Venice is cholera."],
  [342, "Confirm the source for the character and distinguish other possible models."],
  [352, "The Lavette series grew beyond three books."],
  [364, "The question asks for one word but the stored answer gives the entire title."],
  [374, "The same three men feature in Allan Quatermain. Add the diamond mines."],
  [390, "Verify the specific storage detail or just say the manuscript was unpublished."],
  [393, "Qualify this as the author’s account. Its authenticity and location are disputed."],
  [395, "Two residents survive. Say nearly the entire town."],
  [399, "Check the spelling of Gutman’s first name against the novel and film credits."],
  [415, "Verify the city in the novel separately from the film, or say four men from Georgia."],
  [425, "Confirm the claim about Cather’s favourite work."],
  [426, "Define popularity and provide a dated measure or remove the claim."],
  [442, "Check the dedication against the book itself."],
  [443, "Clarify that this is an origin story published after the earlier books."],
  [446, "The first edition appeared under Willy’s name. Ask who wrote it."],
  [455, "Confirm the extent of the inspiration and specify half-sister."],
  [458, "Confirm ownership and inheritance or ask which house they live in."],
  [459, "Check the duration and location of Ferber’s research."],
  [462, "Remove the unattributed comparison. The central character is Salvatore Giuliano."],
  [469, "Check the dedication against the book itself."],
  [475, "The 1923 category was Novel. Use “Pulitzer Prize for the Novel”."],
  [497, "Verify the opening location on the Tokaido road outside Yokohama."],
  [503, "The sisters also appear in The Rainbow. Add a distinguishing plot point."],
  [513, "Check the English book’s Fantastica against the film’s Fantasia."],
  [528, "The Chronic Argonauts was a separate earlier story."],
  [541, "Sources differ about the exact membership dates. Remove the dates."],
  [544, "Kreizler is a psychiatrist and also appears in the sequel. Specify the first case."],
  [552, "The Crying of Lot 49 came between these books."],
  [554, "Distinguish limited promotion from the disputed suppression story."],
  [562, "Specify the original British title to distinguish the US title."],
  [567, "Use final completed novel. An unfinished sequel appeared posthumously."],
  [572, "Verify current museum wording or refer to the historic site."],
  [596, "The 1849 publication title was Resistance to Civil Government."],
  [613, "The film was released in 2003. Distinguish production dates."],
  [620, "Eliza crosses on floating pieces of ice, not a solid frozen river."],
  [625, "The novel’s city is unnamed. Distinguish it from the Boston model."],
  [632, "The count varies by bibliography. Use “about 300”."],
  [639, "Specify serialisation beginning in 1874. Publication continued into 1875."],
  [647, "The Martians arrive in cylinders and later use tripods."],
  [657, "Kafka was born in Prague in Austria-Hungary. Use Prague-born."],
  [661, "Identify the character and verify the claim about the author’s father."],
  [667, "The novel opens with “London”, not “House”."],
  [683, "Identify the work as a trilogy."],
  [687, "Cedric becomes heir. His grandfather is still alive during the novel."],
  [699, "Her first novel was serialised before its 1912 book publication."],
  [702, "Wharton was already fluent in French. Clarify the origin as a French exercise."],
  [703, "The descendants evolve, not the original castaways."],
  [704, "Specify publication dates rather than years of composition."],
  [711, "The land is Nod, east of Eden. Ask for the biblical location phrase."],
  [723, "Distinguish the English book’s Fantastica from the film’s Fantasia."],
  [734, "Only Dravot becomes king. Both men set out to establish themselves as rulers."],
  [745, "The film was released in 2008. Filming began in 2007."],
  [750, "The friends and jeans recur across the series. Specify the first book."],
  [751, "Use released in 2002. Distinguish production from release."],
  [755, "The duck hunt frames the story. The colonel dies on the journey back."],
  [762, "Panem is the setting of multiple novels. Specify the opening volume."],
  [767, "Antoinette is one of several narrators."],
  [775, "The film was shot in 2013 and released in 2014."],
  [788, "His original name included Zane. Check the birth spelling of Gray."],
  [790, "Use released in 1999. Distinguish filming from release."],
  [804, "Specify contempt of court over bail fund records rather than a general refusal to name names."],
  [816, "Define the six completed novels and use a consistent word count."],
  [835, "Briony’s accusation occurs early. The ending is narrated in old age."],
  [840, "Specify the final Little House volume, published posthumously."],
  [842, "Clarify that 1972 refers to the release of the film."],
  [850, "The original illustrations do not establish green as the Grinch’s colour."],
  [852, "Page count varies with edition. Use a story clue."],
  [858, "The film was released in 1996 and shot in 1995."],
  [862, "The film was shot in 1986 and released in 1987."],
  [865, "The film was released in 2000. Distinguish production from release."],
  [869, "Use released in 1991. Distinguish filming from release."],
  [874, "The film was shot in 1996 and released in 1997."],
  [882, "Kovacs appears across a trilogy. Specify the first novel."],
  [890, "Verify Leiber’s reason for choosing the title or remove the etymological claim."],
  [895, "Faria dies before the escape. Specify his indirect role."],
  [900, "Begbie is not a heroin addict. Separate him from the heroin users."],
  [901, "The pupae are placed in throats. Check the precise location."],
  [915, "The original title is longer. Say the title begins with these words."],
  [923, "More than one Ringworld novel uses this setting. Specify the first."],
  [931, "Check Josef versus Joseph Knecht against the intended translation."],
  [934, "Disambiguate Butler’s death in 1902 from the book’s 1903 publication."],
  [951, "Mayday also appears in The Testaments."],
  [952, "The original book did not establish green as the Grinch’s colour."],
  [953, "The ten include two employees. Specify a modern edition for Soldier Island."],
  [965, "Dora is his first wife. He ultimately marries Agnes."],
  [967, "Distinguish the title story from the full title of the collection."],
  [972, "Check the claim against a biography or the reported family account."],
  [976, "The film was shot in 2007 and released in 2008."],
]);

export function bookHolds() {
  // An accidental edit to even one position must not expand the approval list.
  if (fingerprint([...held.keys()]) !== '0bff336675e629d55c2ea90432d645b0cfb4869ed8b9c5015a838ab13ba01937')
    throw new Error('Book review exclusions have changed.');
  return new Map(held);
}

export function reviewedBooks(text: string): BookRow[] {
  const rows = JSON.parse(text.replace(/^\uFEFF/, ''))?.rows;
  if (!Array.isArray(rows) || rows.length !== 995 ||
      fingerprint(rows) !== 'd88ab1b2d96b2d15408d3224113cf52ef2ff618c15b8944870ac003bad17450d')
    throw new Error('Expected the original 995 ordered rows in book-review.json. Other exports cannot use these decisions.');
  return rows;
}

// Additional evidence for biographical details, adaptations and awards.
const related = new Map<number, string>([
  [207, 'The_Shoes_of_the_Fisherman_(novel)'],
  [219, 'Columbo'],
  [317, 'The_Treasure_of_the_Sierra_Madre_(film)'],
  [321, 'Charles_Dickens'],
  [368, 'Topsy_and_Eva'],
  [471, 'The_Treasure_of_the_Sierra_Madre_(film)'],
  [532, 'The_Big_Sleep_(1946_film)'],
  [643, 'Bel_canto'],
  [719, 'Lucy_Barfield'],
  [731, 'List_of_The_Neverending_Story_characters'],
  [825, 'The_Other_Boleyn_Girl'],
  [843, 'Outlander_(book_series)'],
  [860, 'James_Redfield'],
  [868, 'Less_Than_Zero_(Elvis_Costello_song)'],
  [887, 'Get_Happy%21%21_(Elvis_Costello_album)'],
  [994, 'The_Last_King_of_Scotland_(film)'],
]);

const names = new Map([
  ['James Jones', 'James Jones (author)'], ['Joe Hill', 'Joe Hill (novelist)'],
  ['Mary Stewart', 'Mary Stewart (novelist)'], ['Paul Scott', 'Paul Scott (novelist)'],
  ['Richard Wright', 'Richard Wright (author)'], ['Samuel Butler', 'Samuel Butler (novelist)'],
  ['James Hilton', 'James Hilton (novelist)'],
]);

export function extraBookSource(position: number, row: BookRow) {
  if (position === 695) return 'https://www.oscars.org/oscars/ceremonies/2000';
  if (position === 903) return 'https://www.oscars.org/oscars/ceremonies/1997';
  const other = related.get(position);
  if (other) return 'https://en.wikipedia.org/wiki/' + other;
  if (row.kind !== 'Author') return;
  const author = row.sources[0].author;
  return 'https://en.wikipedia.org/wiki/' + encodeURIComponent((names.get(author) ?? author).replace(/ /g, '_'));
}

// Repair catalogue misattributions and a dead link only in this fingerprinted report.
export function bookSources(position: number, row: BookRow) {
  const [work] = row.sources;
  if (position === 60) return [{
    ...work, author: 'Hans Christian Andersen', date: '1844', url: 'https://en.wikipedia.org/wiki/The_Snow_Queen',
  }];
  if (position === 161 || position === 531) return [{ ...work, author: 'Edgar Allan Poe' }];
  if (position === 929) return [{ ...work, author: 'Laura Ingalls Wilder' }];
  if (position === 586) return [{ ...work, url: 'https://www.gutenberg.org/ebooks/74' }];
  return row.sources;
}
