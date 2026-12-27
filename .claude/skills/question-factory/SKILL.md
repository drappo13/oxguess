---
name: question-factory
description: Write, source-check and schedule new OxGuess questions in bulk. Use for "we need more questions", "add 50 populations", "another batch of history", "fill the schedule to February", "make questions from <Wikipedia list>", or when the schedule is about to run out. Drafts with writer subagents (one per category or seam) or bulk builders from a single list, verifies every quote against the fetched source, merges into the bank (good ones as spares, the rest as backup) and deals new days onto the schedule.
---

# Question factory

Everything lives in `scripts/questions/`. Read `docs/content.md` first: "What makes a good question" is the owner's
taste and the bar every question must clear; "Slider ends" sets min/max/minB/maxB.

## Tools

| File | What it does |
|---|---|
| `wiki.py "Title" "regex" ...` | Fetches an English Wikipedia article as plain text (tables as `a \| b`), cached in `.cache/`; prints matches with context. All fetches share one lock, 1.5 s apart: Wikipedia rate-limits, never parallelise around it. |
| `coords.py Q1 Q2` | Great-circle distance between two Wikidata items (QLever), with each point. |
| `verify.mjs drafts/x.json` | The gate: fields, sliders (answer reachable, 5 to 95% along, not mid on both), every `evidence` quote found in the cited article(s), distances recomputed, id not already in the bank. Must print `0 problems`. |
| `sliders.py` | `log_ends(id, answer)`: round log-slider ends, A and B either side of the middle. |
| `schedule.mjs picks.json START DAYS` | Deals non-backup questions into days, honouring the soft rules (no same `type` on consecutive days, bulk types 4+ days apart and list seams a week apart, at most three list questions a day, per-type caps, one comparison/population/space a day, no proper noun repeated within three days). Give untyped spares a unique type (e.g. `solo-<id>`) before passing them in. |
| `bulk/*.py` | One-list builders: `populations.py` (UN table), `life_expectancy.py`, `billionaires.py` (Forbes), `independence.py`, `city_coords.py` then `city_distances.py`. `countries.py` says which countries count as well known. Each writes `drafts/<name>.json`. |

## Workflow

1. **Check what's needed**: `node scripts/show-schedule.mjs`, and count spares per category and `type` in the bank
   (spares are unscheduled, not retired, not backup). Often the bank already has enough spares: then just schedule.
2. **Draft.** Two routes:
   - *A seam from one list* (populations, a records page, a timeline): write or reuse a `bulk/` builder. Quote the
     table row as evidence; template the fact from the same row or the item's infobox; mark the less famous
     entries `"backup": "less famous"`.
   - *Hand-picked questions*: spawn one general-purpose writer subagent per category or seam, in parallel, each
     with the brief below and its own output file in `scripts/questions/drafts/`. Name the topics, the target count,
     and the bank subjects to avoid.
3. **Verify** every draft file with `verify.mjs` until `0 problems`.
4. **Merge**: one JSON array of all drafts; drop duplicates across writers (same event or subject: keep the
   better-sourced one); keep `type` and `working`; drop helper fields. Questions that are sourced but fall short of
   the bar go in with `"backup": "<a word or two>"` (the owner doesn't want long reasons).
5. **Schedule**: run `schedule.mjs` on the merged list from the day after the schedule's last date. If it can't
   fill the days it says which category ran dry; raise that type's cap only if the type is broad (different
   landmarks, different places), otherwise schedule fewer days.
6. **Write** to `site/data/questions.json` (append) and `site/data/schedule.json` (new dates only), formatted as
   `tools/editor/server.mjs` writes them, then `node scripts/check-content.mjs --live`. Never touch today or earlier.
7. **Hand over**: tell the owner how many went in (main, backup, per category), what was unsure, and that the days
   are Untouched in the editor for review. Publishing is the owner's call (the editor's Save and publish, or a
   commit and push to main when asked).

## Writer brief (paste into each writer's prompt, plus its category and topics)

- Read `docs/content.md` in full. Never edit the repo except your own draft file in `scripts/questions/drafts/`.
- Estimation, not recall: everyone can reason towards it, nobody just knows it. Everything named is tier-one famous
  and easy to picture. Not workable out. Short plain wording, landmarks anchored with city or country, never
  "as the crow flies", weights in kg, British spelling, no em-dashes. Pin "as of" figures.
- Every answer from a fetched source, never memory: `python3 -I scripts/questions/wiki.py "Title" "regex"`.
  `evidence` = exact quotes from that output joined with " … "; `source.url` (and `url2`) the article(s); any
  arithmetic in `working`. Distances: `coords.py` with Wikidata ids, `source.url`/`url2` the two items. The fact comes
  from the same article(s); accurate, but it's a game, don't over-research.
- Fields: `id` (kebab, max 24), `cat`, `kind`, `type` (scheduling tag such as population, battle, pop-culture,
  comparison, sport-cricket), `q`, `answer`, `unit`, `alt`, `scale` (year/log/lin), `fact`, `source`, `evidence`,
  `working`?, `min`, `max`, `minB`, `maxB`, `backup`? (one or two words, for sourced questions below the bar).
- Run `node scripts/questions/verify.mjs <your file>` until `0 problems`, then reread against the taste rules.
- Reply with a short table (id, question, answer, type) and anything unsure.
