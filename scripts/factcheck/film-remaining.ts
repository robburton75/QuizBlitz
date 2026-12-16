/** Decisions apply only to this single, ordered export. No general rule for new matches. */
import { createHash } from 'node:crypto';
import type { firstFilmReview } from './film-search';

// One-based positions in the original file. Keep the question bank and SQL IDs local.
const exclusions: [number, string][] = [
  [3, "Specify the 1999 film to rule out sequels."],
  [41, "Confirm the claim of a first comedy or remove it."],
  [53, "Specify the ninth main-series instalment, excluding spin-offs."],
  [104, "Garner plays Marshal Zane Cooper. Clarify the gambler clue."],
  [140, "Mike assists Sulley. Do not describe both as scarers."],
  [164, "Specify US release to distinguish the 1985 premiere from the 1986 release."],
  [173, "Describe it as another adaptation of the same novel."],
  [213, "Replace first project with a precise directing credit."],
  [215, "The regiment also had white officers. Specify Black enlisted soldiers."],
  [232, "Specify live-action film debut because of her earlier voice work."],
  [233, "Hanks plays the plaintiff. Use represents rather than defends."],
  [238, "Clarify the fictional training unit."],
  [246, "The clue gives away almost the entire title."],
  [255, "Specify the international title. In Australia and New Zealand it was Evil Angels."],
  [261, "Add the release year to make the pairing specific."],
  [265, "Specify theatrical feature debut."],
  [275, "Specify immediately followed in Disney feature release order."],
  [277, "Remove the repeated feature."],
  [299, "Specify the live-action adaptation year."],
  [303, "Specify the release year rather than when filming took place."],
  [314, "Clarify that the clique is targeted, not collectively murderous."],
  [325, "Check the mouse versus rat description or use pet rodent."],
  [343, "Specify first feature, rather than first directing work."],
  [357, "Hoffman plays a producer recruited by a spin doctor."],
  [363, "Only Neal is trying to get home to his family."],
  [370, "Specify feature directing debut."],
  [381, "Clarify that she is a former guide."],
  [405, "Confirm when their relationship started, or just ask which film they made together."],
  [414, "The film has Popeye initially disliking spinach."],
  [417, "Giselle is sent away before her wedding. Use fairy-tale heroine."],
  [421, "Clarify film year versus 2011 Academy Awards ceremony."],
  [433, "Jennifer Lopez voices Azteca, not Marsha."],
  [434, "Specify feature film rather than screen debut."],
  [452, "The film spells the character’s surname Ballantyne."],
  [465, "Distinguish the diary title and its play and film adaptations. Use secret annex."],
  [512, "Remove the unsupported reason for leaving the TV series."],
  [515, "Add 2004 to distinguish the sequel."],
  [521, "Correct the spelling to Virginia Cherrill."],
  [529, "Filming was suspended before her death. Rephrase."],
  [534, "Use the release year rather than the unconfirmed filming date."],
  [540, "Add 1994 to distinguish other adaptations."],
  [542, "Ask which show was adapted for the film. Cruise did not star in the TV show."],
  [543, "Specify theatrical directing debut. He had directed for television."],
  [571, "Specify all-female crew of thieves rather than an all-female film."],
  [577, "Jackman played Wolverine again in 2024."],
  [591, "Remove the repeated boy wording."],
  [596, "Verify the subject of the degree from the dialogue or screenplay."],
  [612, "Only Lemmon plays Ensign Pulver."],
  [635, "Only Stewart plays the clown."],
  [650, "Use released in 2014 rather than filmed in 2014."],
  [661, "The inspiration claim needs a direct source."],
  [667, "Confirm the novel title against the film or a transcript."],
  [674, "Berry plays Miss Sharon Stone. Correct the character name."],
  [675, "Browning portrayed the creature underwater. Clarify the role."],
  [685, "Drop the personal relationship claim."],
  [702, "Matt Damon plays Private Ryan. That is not the character name."],
  [705, "Correct Steven King to Stephen King."],
  [707, "First major role is subjective. Use the character name."],
  [716, "Check the closing words and avoid interpreting the unfinished sentence."],
  [720, "Avoid the disputed first documentary claim."],
  [729, "Clarify Scar intervenes in the succession."],
  [745, "One directing Oscar, another for producing. Use the singular."],
  [772, "O'Toole acted the part but the singing was dubbed."],
  [784, "The source was a novella."],
  [806, "Specify film debut. Lake had already appeared on television."],
  [814, "Check the dedication against the closing titles."],
  [816, "Clarify that the trigger is dropping below 50 mph."],
  [821, "Pacino plays the boss. Correct the possessive."],
  [855, "Clarify US release versus 1986 premiere."],
  [871, "Specify first released film role. An earlier performance was cut."],
  [873, "Confirm the river named in the film."],
  [886, "The film was released after Perry died. Distinguish filming from release."],
  [897, "Use the full titles Before Sunset and Before Midnight."],
  [901, "Require a reliable source for the Israeli release title."],
  [905, "Distinguish the two flag raisings. The famous photograph identification changed."],
  [910, "Reverse the order of the actors or specify who plays whom."],
  [912, "Confirm the proposed casting from a production source."],
  [922, "Correct Max Fisher to Max Fischer."],
  [929, "They escape a disaster after a premonition, not the premonition itself."],
  [930, "Add 2015 to distinguish the sequel."],
  [949, "Clarify drill instructor and rank."],
  [951, "Clarify the objection and withdrawal at Venice."],
  [958, "Only her character travels through time."],
  [962, "Specify that he cannot remember his agency career."],
  [971, "The husband makes the pact, not his wife."],
  [975, "Distinguish the release date from filming dates."],
  [994, "Specify her feature film debut. She had already acted on television."],
  [1000, "Specify the US title. The original Australian title is Mad Max 2."],
  [1010, "Specify last live-action feature. Other credits include The Fox and the Hound."],
  [1018, "Six brothers abduct women. Adam is already married to Milly."],
  [1035, "Change “a island” to “an island”."],
  [1039, "Verify the claim about popularising the expression."],
  [1043, "Specify her age when writing the screenplay, not the film year."],
  [1059, "The final line continues with “it’s Chinatown”."],
  [1061, "Confirm the costume detail from a production still."],
  [1067, "Check the claim about rescuing RKO against a financial history."],
  [1077, "1999 was the release year. Principal photography took place in 1998."],
  [1084, "M’Baku also appears in Avengers: Infinity War in 2018."],
  [1093, "Clarify that they were a couple before the film."],
  [1094, "The Bandit drives the decoy car. Snowman hauls the beer."],
  [1097, "There are other survivors. Say most of humanity."],
  [1118, "Specify the Spanish market and the translated title."],
  [1124, "The stage play predates the film. Distinguish origin from popularisation."],
  [1132, "Amy also helps fight the outlaws."],
  [1142, "Distinguish the splinter group and the target from the novel."],
  [1144, "Verify the precise number against the dialogue."],
  [1149, "The ship reappears near Neptune. That is not where it returned from."],
  [1154, "Clarify the timing of the separation and public announcement."],
  [1164, "Qualify “last” as the last known copy."],
  [1168, "Reword so that Bridges is not described as playing the rug."],
  [1171, "Check the specific scene and recipient of the toy."],
  [1174, "Distinguish Sony’s Spider-Man Universe from the MCU."],
  [1182, "Specify the US title. The film has several English titles."],
  [1191, "The childhood scenes precede the montage."],
  [1209, "Shot in colour and converted to black and white."],
  [1211, "Find a fashion history source for the claimed trend."],
  [1222, "Find a fashion history source for the claimed trend."],
  [1232, "Check the turtles’ names and return against a source covering both films."],
  [1235, "Distinguish the soundtrack album from the songs heard in the original film."],
  [1244, "Spider-Man: Far From Home ends the Infinity Saga."],
];

export function remainingFilmReview(text: string): ReturnType<typeof firstFilmReview> {
  const rows = JSON.parse(text)?.rows;
  if (!Array.isArray(rows) || rows.length !== 1250 ||
      createHash('sha256').update(JSON.stringify(rows)).digest('hex') !==
        'a11d96ba16ee2039cb638dea169d8ab425eadb94cc5e37a7b09d63cbd196fc88')
    throw new Error('Expected the original 1,250 reviewed rows in film-remaining.json. No other report can use these decisions.');
  return rows;
}

export function remainingHolds() {
  const held = new Map(exclusions);
  if (held.size !== 120 || held.size !== exclusions.length ||
      exclusions.some(([pos, reason]) => !Number.isInteger(pos) || pos < 1 || pos > 1250 || !reason.trim()))
    throw new Error('Incomplete film review exclusions.');
  return held;
}

// Additional references for claims beyond the film itself.
const ceremony = new Map([
  [77, 1995], [95, 1946], [137, 2009], [364, 1977], [372, 1994], [375, 1997],
  [391, 1998], [392, 1977], [401, 1996], [461, 1954], [462, 1984], [498, 2010],
  [519, 2002], [555, 1969], [574, 2000], [614, 1994], [618, 1972], [621, 1979],
  [654, 2019], [672, 1988], [673, 1954], [692, 1936], [708, 1996], [713, 1996],
  [740, 2001], [771, 1956], [781, 2016], [793, 1993], [803, 1978], [804, 1976],
  [805, 1984], [824, 1949], [839, 2010], [852, 2008], [856, 1997], [872, 1998],
  [888, 1940], [893, 1988], [894, 1980], [911, 1974], [927, 2013], [934, 1982],
  [942, 1984], [948, 1958], [961, 1973], [969, 1971], [984, 1975], [1008, 1994],
  [1013, 2003], [1014, 1980], [1015, 1987], [1030, 1975], [1047, 2014], [1048, 1965],
  [1062, 1993], [1066, 1969], [1069, 1985], [1091, 1989], [1099, 2014], [1115, 1952],
  [1117, 1975], [1123, 2013], [1130, 2014], [1133, 2018], [1139, 1989], [1153, 1992],
  [1156, 1956], [1167, 2009], [1181, 2003], [1183, 1987], [1199, 1956], [1210, 1995],
  [1215, 2001], [1220, 2008], [1228, 1974], [1233, 2014], [1234, 1995], [1246, 2006],
  [1247, 1966],
]);

const related = new Map([
  [264, 'Jack_Nicholson'], [266, 'Patrick_Swayze'], [680, 'Autumn_in_New_York_(song)'],
  [785, 'Don_Rickles'], [801, 'The_Vanishing_(1988_film)'], [959, 'Danny_Glover'],
  [987, 'Ides_of_March'], [1025, 'Mechanical_bull'], [1106, 'Danny_Trejo'],
  [1111, 'Linda_Fiorentino'], [1113, 'Trapp_Family_Lodge'], [1237, 'Mean_Girls_(musical)'],
  [1242, 'Here%27s_Love'],
]);

export function supportingLink(position: number) {
  const year = ceremony.get(position);
  if (year) return 'https://www.oscars.org/oscars/ceremonies/' + year;
  const article = related.get(position);
  if (article) return 'https://en.wikipedia.org/wiki/' + article;
}
