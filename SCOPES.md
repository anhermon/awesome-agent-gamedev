<!-- Generated from data/scopes.yaml by scripts/build.py; edit the YAML or templates/SCOPES.md. -->
# How big is your game?

Pick the step before you plan anything. It decides how many tokens, tools, months
and people the game needs, and whether agents can finish it at all. Micro
and tiny were measured with agents that had only this repository. Everything else is
worked out or guessed, and says so.

## Six questions

Answer each one. Your step is the highest one that at least two answers reach.

| Question | Micro | Tiny | Small indie | Medium indie | Big indie | AA | AAA |
| --- | --- | --- | --- | --- | --- | --- | --- |
| How many different things can the player do, in rules rather than buttons? | 1 | 2 to 3 | 3 to 6 | 6 to 12 | 12 to 25 | 10 to 30 | 50 or more |
| How long until a player has seen everything once? | under 5 minutes | under 30 minutes | 1 to 5 hours | 5 to 15 hours | 15 to 60 hours | 8 to 40 hours | 40 hours or more |
| How many levels, enemies, items and tools must be made? | up to 5 | up to 30 | up to 150 | up to 700 | up to 3000 | up to 5000 | 10000 or more |
| How many separate animations? | up to 5 | up to 20 | up to 100 | up to 400 | up to 2000 | up to 10000 | 50000 or more |
| What must be remembered between rounds or shared between players? | a best score | a best score | unlocks | full save files | long progression, maybe co-op | long progression, often online | accounts and a live service |
| Where is it sold? | a web page | itch.io | one store | two stores | several stores with certification | all stores with a publisher | a worldwide launch |

**Micro or tiny:** follow [FACTORY.md](FACTORY.md) as it stands. **Small:** follow it for
one round of play first, and consider a [reference study](guides/reference-study.md).
**Above that:** use the list to choose tools, and build the smallest step that proves
the idea before you commit to the rest.

## What each step contains

|  | Micro | Tiny | Small indie | Medium indie | Big indie | AA | AAA |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Known game | [Flappy Bird](https://www.macrumors.com/2014/02/11/flappy-bird-pulled-addictive-product/): 1 person, 2 to 3 days | [Celeste Classic](https://en.wikipedia.org/wiki/Celeste_(video_game)): 2 people, 4 days | [Vampire Survivors (early access)](https://en.wikipedia.org/wiki/Vampire_Survivors): 1 person, about 1 year | [Celeste](https://en.wikipedia.org/wiki/Celeste_(video_game)): small team, about 2.5 years | [Hades](https://gamedeveloper.com/design/supergiant-s-fourth-outing-i-hades-i-introduces-a-more-mature-organized-dev-process): under 20 people, about 3 years | [Hellblade: Senua's Sacrifice](https://news.xbox.com/en-us/2018/12/19/10-things-hellblade-xbox-one/): about 20 people, length not given there | [Grand Theft Auto VI](https://gtaboom.com/rockstar-nearly-doubled-its-workforce-and-built-a-whole-la-office-just-for-gta-6-npcs-3bc2): team size not published; the company has 4711 people, about 8 years |
| Core mechanics | 1 | 2 to 3 | 3 to 6 | 6 to 12 | 12 to 25 | 10 to 30 | 50 or more |
| Content pieces | 1 to 5 | 5 to 30 | 30 to 150 | 150 to 700 | 700 to 3000 | 1000 to 5000 | 10000 or more |
| Unique play | under 5 minutes | 5 to 30 minutes | 1 to 5 hours | 5 to 15 hours | 15 to 60 hours | 8 to 40 hours | 40 hours to years |
| Art | shapes or simple 2D | 2D | 2D, or simple 3D | detailed 2D or modest 3D | rigged 3D or painted 2D | realistic 3D with captured motion | photorealistic open world |
| Animations | 0 to 5 | 5 to 20 | 20 to 100 | 100 to 400 | 400 to 2000 | 2000 to 10000 | 50000 or more |
| Audio and voice | 3 to 6 sounds | 6 to 15 sounds, 1 loop | 30 to 80 sounds, 3 to 8 tracks | 100 to 300 sounds, 10 to 25 tracks | 300 to 2000 sounds, voices, full score | actors, recorded score | hundreds of actors, licensed music |
| Platforms | 1 | 1 to 2 | 1 to 3 | 2 to 4 | 3 to 5 | 3 to 5 | 2 to 3, highest certification |
| Saves | best score | best score | unlocks between rounds | full save files | long progression | long progression | account based |
| Online | none | none | leaderboard at most | optional | optional co-op | often | a live service |
| Release | web page | itch.io | Steam or one phone store | Steam plus a console or phone store | several stores with certification | all stores plus a publisher | worldwide launch |

## Tokens

Output, fresh input and cache are listed apart because their prices differ by a
factor of up to 100. Most of the volume is an agent rereading its own conversation from the cache.

| Step | Output tokens | Fresh input | Written to cache | Read from cache |
| --- | --- | --- | --- | --- |
| Micro | 61 to 98 thousand (**measured**) | under 16 thousand (**measured**) | 171 to 327 thousand (**measured**) | 1.9 to 5.6 million (**measured**) |
| Tiny | 42 to 91 thousand (**measured**) | under 10 thousand (**measured**) | 86 to 296 thousand (**measured**) | 0.95 to 4.5 million (**measured**) |
| Small indie | 0.6 to 6 million (scaled) | 0.05 to 1 million (guess) | 5 to 40 million (scaled) | 40 to 600 million (scaled) |
| Medium indie | 10 to 100 million (scaled) | 5 to 50 million (guess) | 50 to 400 million (scaled) | 1 to 25 billion (scaled) |
| Big indie | 100 to 300 million (scaled) | 50 to 500 million (guess) | 0.4 to 1.5 billion (scaled) | 20 to 90 billion (scaled) |
| AA | 0.3 to 2 billion (guess) | 0.2 to 3 billion (guess) | 1 to 10 billion (guess) | 50 to 500 billion (guess) |
| AAA | no useful number (guess) | no useful number (guess) | no useful number (guess) | no useful number (guess) |

- **measured:** the range of the runs below, rounded, for one attempt. Plan for two or
  more attempts: with the guide, 2 of 6 passed. **scaled:** worked out
  from the measured games and one private project, a big-indie 3D
  action game that had used tens of millions of output tokens about 25 days in and was not
  finished. Expect to be off by a factor of three. **guess:** no measurement behind it.
- Much of the private project's use was rework and coordination between agents. A
  smaller, tidier team of agents may need clearly less.
- For every token written, 23 to 57 were reread in the measured games, and more than that
  in the large one. Short sessions
  with a written brief are the cheapest saving there is.

## Everything else

| Step | Models | Outside resources | Subscriptions | People |
| --- | --- | --- | --- | --- |
| Micro | one mid-size model does everything; a model of another family scores the clip (**measured**) | none: drawn in code, generated sound (**measured**) | entry plan, 1 month (scaled) | 10 minutes: play it, say yes or no (guess) |
| Tiny | one mid-size model does everything; a model of another family scores the clip (**measured**) | none, or one open font (**measured**) | entry plan, 1 month (scaled) | 1 to 3 hours: play on a real phone, listen, choose between two versions (guess) |
| Small indie | large model plans and judges; mid-size builds; small one does lookups; another family reviews (guess) | CC0 packs or one art generator, one sound generator, store fee (guess) | one mid plan, 1 to 2 months; 1 month each of art and voice tools (scaled) | 2 to 4 weeks part time: taste, outside playtests, store page (guess) |
| Medium indie | as small, with a fixed art direction and one agent that only integrates (guess) | an engine, a consistent art source, a composer or licensed music, test devices, signing (guess) | one top plan plus an entry plan from a second vendor, 2 to 4 months (scaled) | 3 to 9 months, close to full time; some hired art or music (guess) |
| Big indie | large model for design, combat feel and review; mid-size for most code; vision model watching clips all day (scaled) | an engine, 3D generation or artists, motion library, voice, music, several devices, signing, certification (scaled) | two or three top plans, 3 to 8 months; art, 3D and voice tools for most of them (scaled) | 1 to 2 years full time for a director, plus artists, testers and a sound person (guess) |
| AA | no longer the question (guess) | motion capture, actors, licensed tools, console kits, lawyers (guess) | company contracts, not subscriptions (guess) | a team of 15 to 60 for 2 to 4 years; agents shorten parts of their work (guess) |
| AAA | no longer the question (guess) | studios, capture stages, licensed music and brands, servers, worldwide legal and rating work (guess) | company contracts, not subscriptions (guess) | thousands of people for most of a decade (sourced) |

**Where agents stop being the limit.** From AA on, more tokens do not make the game. Actors,
motion capture, licensed music and brands, console certification, servers, ratings,
contracts and the people who decide what is good set the time and the cost. An
agent speeds up pieces of that work.

Prices read on 2026-12-22, before tax:

| Item | Price |
| --- | --- |
| [Claude Pro / Max](https://claude.com/pricing) | $20 / from $100 a month |
| [ElevenLabs Starter (first plan with a commercial licence)](https://elevenlabs.io/pricing) | $6 a month |
| [Steam](https://partner.steamgames.com/steamdirect) | $100 per game |
| [Apple Developer Program](https://developer.apple.com/programs/) | $99 a year |
| [Google Play](https://support.google.com/googleplay/android-developer/answer/6112435) | $25 once |

## The runs behind "measured"

Each run is a new agent (Claude Sonnet 5.6, medium effort) with this repository,
one short task and no human help. "Checks" is [evals/grade.mjs](evals/grade.mjs);
"Quality" is a score from 1 to 5 by a model from another family that sees only the
clip and pictures. A pass here is an average of 4.0 with nothing under 3.5. That is higher
than the 3.5 in FACTORY.md because this judge scored kinder than the one that bar was set with.

| Run | Step | Minutes | Output tokens | Fresh input | Written to cache | Read from cache | Checks | Quality | Passed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Arcade, list only, no guide | tiny | 5.5 | 41,631 | 32 | 86,156 | 953,363 | 11/11 | 3.7 | no |
| Arcade, first guide | tiny | 43.6 | 85,007 | 84 | 237,598 | 3,462,491 | 11/11 | 4.1 | yes |
| Arcade, second guide | tiny | 27.3 | 91,459 | 9,745 | 295,740 | 3,421,442 | 11/11 | 3.9 | no, 0.1 short |
| Arcade, final guide | tiny | 27.9 | 86,004 | 72 | 279,543 | 2,972,098 | 11/11 | 3.9 | no, 0.1 short |
| Turn-based puzzle, final guide, a game the guide was never tuned on | tiny | 28.9 | 84,810 | 94 | 230,525 | 4,513,778 | 11/11 | 4.0 | yes |
| One button, final guide | micro | 13.6 | 61,287 | 63 | 171,184 | 1,875,979 | 11/11 | 3.9 | no, 0.1 short |
| One button, final guide and a reference study | micro | 38.4 | 98,371 | 15,440 | 327,487 | 5,586,162 | 11/11 | 3.5 | no, 0.5 short |

Read these as single tries, not averages. Scores this close together can differ by chance.
Token counts include helper agents.

**How wrong the first guess was.** It was written down, outside this repository,
before any run had finished:

|  | Micro, guess | Micro, measured | Tiny, guess | Tiny, measured |
| --- | --- | --- | --- | --- |
| Output tokens | 20 to 60 thousand | 61 to 98 thousand | 60 to 150 thousand | 42 to 91 thousand |
| Fresh input | 1 to 20 thousand | under 16 thousand | 1 to 50 thousand | under 10 thousand |
| Written to cache | 60 to 150 thousand | 171 to 327 thousand | 100 to 300 thousand | 86 to 296 thousand |
| Read from cache | 1 to 4 million | 1.9 to 5.6 million | 3 to 12 million | 0.95 to 4.5 million |
| Minutes | 6 to 20 | 13.6 to 38.4 | 15 to 45 | 5.5 to 43.6 |
| Tries to pass with the guide | 1 to 2 | neither of 2 passed | 1 to 2 | 2 of 4 passed |

- **Micro was guessed too low.** Its output guess was a third of the tiny guess. With
  the same guide and no reference study it needed about 70%: the rules are smaller, but
  filming, looking and fixing remain.
- **Tiny was guessed too high**, mostly in what is reread from the cache.
- **One try is often not enough.** Every run passed all hard checks (the one without the guide
  only after we connected its game to the grader by hand). The quality score decides,
  and three of the four guided misses were by 0.1.

**A reference study did not help the micro game.** With the study the agent took almost three
times as long, wrote 1.6 times the tokens and scored lower (3.5 against 3.9). It is one run of
each, and one of the pictures the judge marked down showed the game just after a loss, so
this does not prove that a study hurts. We saw no gain to set against the cost. It has not
been measured on a larger game.
