<!-- Generated from data/scopes.yaml by scripts/build.py; edit the YAML or templates/SCOPES.md. -->
# How big is your game?

Pick the step before you plan anything. It decides how many tokens, tools, months
and people the game needs, and whether agents can finish it at all. Micro
and tiny were measured with agents that had only this repository. Everything else is
worked out or guessed, and says so.

## Six questions

Answer each one. Your step is the highest one that at least two answers reach.

{{QUESTIONS}}

**Micro or tiny:** follow [FACTORY.md](FACTORY.md) as it stands. **Small:** follow it for
one round of play first, and consider a [reference study](guides/reference-study.md).
**Above that:** use the list to choose tools, and build the smallest step that proves
the idea before you commit to the rest.

## What each step contains

{{COUNTS}}

## Tokens

Output, fresh input and cache are listed apart because their prices differ by a
factor of up to 100. Most of the volume is an agent rereading its own conversation from the cache.

{{TOKENS}}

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

{{NEEDS}}

**Where agents stop being the limit.** From AA on, more tokens do not make the game. Actors,
motion capture, licensed music and brands, console certification, servers, ratings,
contracts and the people who decide what is good set the time and the cost. An
agent speeds up pieces of that work.

Prices read on {{CHECKED}}, before tax:

{{PRICES}}

## The runs behind "measured"

Each run is a new agent (Claude Sonnet 5.6, medium effort) with this repository,
one short task and no human help. "Checks" is [evals/grade.mjs](evals/grade.mjs);
"Quality" is a score from 1 to 5 by a model from another family that sees only the
clip and pictures. A pass here is an average of 4.0 with nothing under 3.5. That is higher
than the 3.5 in FACTORY.md because this judge scored kinder than the one that bar was set with.

{{RUNS}}

Read these as single tries, not averages. Scores this close together can differ by chance.
Token counts include helper agents.

**How wrong the first guess was.** It was written down, outside this repository,
before any run had finished:

{{GUESSES}}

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
