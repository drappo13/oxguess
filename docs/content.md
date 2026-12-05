# OxGuess content

The questions live in `site/data/questions.json` (the bank) and `site/data/schedule.json` (which five play on
which date, in the order when, big, far, many, wild). The launch set was 105 questions written and checked as below;
the ids (`d01-when` and so on) come from that first draft's day numbers and mean nothing now.

## What makes a good question

From the owner's Ready questions, edits in the question editor and notes (5 Dec 2026). How well players score is
not the aim: a question isn't better because the herd does well or badly on it.

**The test: can anyone reason towards it, while nobody just knows it?**

1. **Estimation, not recall.** The best questions make everyone think: picture the thing, compare it with something
   they know, and land on a guess. Avoid "I know this fact" questions, where people either know the answer or flail.
   Fastest cricket delivery is the warning case: anyone who follows cricket puts it at 90 to 105 mph and is right,
   while someone who doesn't could say 60 or 150. Tiny spread for insiders, pure luck for everyone else.
2. **Not workable out either.** No arithmetic shortcut (Rubik's stickers retired), and no common knowledge (days in a
   year).
3. **Everything mentioned must be tier-one famous, and easy to picture.** Big Ben, the Oscar statuette, the Eiffel
   Tower, a football pitch, the Moon: yes. The Tsar Cannon, the Tsar Bell, the Statue of Unity (even as the most famous
   statue in India): no, most players can't picture them. This applies to every thing a question names, both sides of
   a comparison included.
4. **Famous thing into famous thing.** "How many football balls would fit on a football pitch in one layer"; A4
   sheets over a pitch; pennies up the Shard; pints in Wembley. Both things are well known, the result is not, and it
   is fun to think about. Not just sport: any two everyday or iconic things.

**Topics that work** (keep these coming)

- Populations of countries (an easy, reliable seam).
- Valuations of famous companies at their IPO, old, recent and in between.
- When countries gained independence; when super-famous wars, battles and events happened (a few people will
  simply know some of these, which is acceptable).
- All-time totals: balls ever bowled in Test cricket, goals ever scored at World Cups.
- People at famous moments and human records (ages, heights).
- Pop-culture dates (a film, a song, a gadget): fine, and a nice 20/20 now and then since not everyone knows them,
  but dotted about, roughly one every couple of days, never the default When.
- Distances in space; end-to-end lengths of famous structures; distances between famous places.
- Fresh 2026 news, pinned with "as of" where the figure changes.

**Word it**

5. **Short and plain, the way people talk.** "What is the population of Brazil?"; "How many countries (UN members) are
   there in Africa?"; "Disneyland, California to Disneyland, Florida". Pin only what is genuinely ambiguous (to the tip
   of the torch, not counting the reunion special).
6. **Anchor every subject.** Name the city or country for landmarks ("the Eiffel Tower in Paris"), and hook a lesser
   thing onto a famous one ("the Saturn V, the rocket that launched Neil Armstrong's Apollo 11 mission to the Moon").
7. **No "as the crow flies".** Distances between places are straight-line by default; just ask "How far is it from A
   to B?".
8. **Keep it current.** Use the latest instance of anything that repeats (the 2026 World Cup, not 2022).

**Numbers and units**

9. **Weights in kg, even big ones** (Big Ben 13,760 kg; the Sydney Harbour Bridge 52,800,000 kg).
10. **Answers people can say.** Whole numbers where possible; decimals only where the source gives them and they
    matter (42.195 km).

**Build a day**

11. **Spread the subjects.** No repeated landmark, country or theme in a day; at most one space question, one
    population question and one "famous thing into famous thing" a day.
12. **No same type two days running (soft rule).** Don't follow a population with a population, an IPO with an IPO,
    a pop-culture date with a pop-culture date, and so on, on consecutive days.

## Sources

- **When, Big, Many, Wild**: English Wikipedia articles, one per question. `source.url` is the article. Wikipedia
  articles on rulebook items (tennis court, cricket pitch, bowling lane, FIBA court, golf hole) cite the governing body's
  rules.
- **How far**: coordinates (P625) of the two places from Wikidata, read through the QLever mirror
  (`scripts/explore/wd.py`). `source.url` and `source.url2` are the two Wikidata items. `evidence` lists both points
  (`Point(lon lat)`) and the result. The distance is great-circle (haversine, R = 6371.0088 km), rounded to whole km;
  `alt` is the same distance in miles. Items with more than one P625 value were checked: the spread changed nothing after
  rounding.
- **Fun facts** come from the same article as the answer. For How far, the fact comes from the English Wikipedia
  article on one of the two places.

## How it was checked

1. Every article was fetched (MediaWiki `action=parse`, November 2026), converted to plain text and cached.
2. Each `evidence` field is an exact quote from that text, including infobox lines such as
   `Running time | 201 minutes`. Where an answer needs two facts (the `old` questions, which need a birth date and an
   event date), both quotes are given, joined by ` … `. A build script checked that every quote appears word for word in
   the fetched article.
3. Where a thing has several legitimate figures, the question pins one: Statue of Liberty "from the ground to the tip
   of her torch", Burj Khalifa "to the top of its spire", Statue of Unity "not counting its base", Great Pyramid "when
   it was first built", Sydney Harbour Bridge "steelwork ... arch and approach spans included", Friends "not counting
   the 2021 reunion special", Bohemian Rhapsody "the original 1975 single".
4. Ages (`old`) were worked out from the two dates in the evidence (for example, Pelé was born on 23 October 1940 and
   the 1958 final was on 29 June 1958, so he was 17).
5. Unit conversions not stated in the source: bowling lane 60 ft is 18.29 m (the article gives both), golf hole
   108 mm is shown as 10.8 cm, Bohemian Rhapsody 5:55 is 355 s, Isner v Mahut 11 h 5 min is 665 min.
6. Structure checks: the JSON parses, there are 21 days of 5 questions in the right order, ids are unique, every
   How far answer is over 100 km, `lin` questions carry `min` and `max` with the answer between 20% and 80% of the
   range, and no question or fact contains an em-dash.

## Slider ends

Worked out on 20 Nov 2026 from the 25 sliders the owner set by hand, and used for every question set since.

1. **Round, natural ends.** 1, 2, 5, 10, 20, 25, 50, 100, 150, 200, 250, 500 and so on. Low end is the honest floor
   where there is one (1 for counts and lengths, 0 for ages and temperatures, absolute zero, the present year 2026 as
   the top for anything recent).
2. **Realistic for the kind of thing, but room for the clueless.** The high end is a believable ceiling for that kind
   of thing (a film runs up to 240 minutes, a train tops out near 1,000 km/h, nowhere on Earth is over 20,000 km
   away), and the range still holds the guesses someone with no idea would make. Don't narrow it so far that it
   gives the answer away.
3. **Even (`lin`) for small counts and sizes** with a floor of 1 that stay within about two orders of magnitude
   (piano keys, episodes, letters, minutes, a court's length). **Log** for distances, heights, weights and
   populations that span many.
4. **A and B put the answer either side of the middle**, typically one around 20 to 45% along and the other 55 to
   90%. Every slider starts in the middle and guesses drift towards it (the A/B test, 19 to 20 Nov), so the answer
   should never sit near 50% on both. Up to about 90% along is fine when the realistic ceiling forces it; when it
   can't be done honestly (a recent year can't pass 2026), both on one side is fine.
5. **B is its own slider, not a mechanical mirror.** Often B is the wider, more open one (floor of 1, or a higher
   ceiling) and A the tighter, realistic one, or the other way round.

Years: modern things get a window ending at 2026 or a round year near it, from a sensible era start (Gangnam Style
2000 to 2026, Star Wars 1950 to 2026); older things a few centuries (the Colosseum 500 BC to AD 1500).

## Changes since launch

- 15 Nov 2026: reshuffled so day 1 had Lake Baikal's depth (as How big) and Isner v Mahut (wildcard); the rest dealt
  randomly with no repeated landmark in a day and at most one space question a day. Tsar Bell moved to the wildcards.
- 16 Nov 2026: split into a bank and a dated schedule. Ages (How old) moved to a plain 0 to 100 years slider. Statue
  of Unity (too obscure) and the Rubik's Cube stickers (too easy to work out) retired. Today got the Titanic and the
  lowest recorded temperature; the CN Tower and the 747s filled the gaps, so the schedule now runs to 4 Dec, with
  Herschel's Uranus, Angkor Wat to the Forbidden City and the Wright brothers' flight left as spares.
