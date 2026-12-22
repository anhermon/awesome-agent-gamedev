<!-- Generated from data/scopes.yaml by scripts/build.py; edit the YAML or templates/SCOPES.md. -->
# How big is your game?

Pick the step before you plan anything. It decides how many tokens, tools, months
and people the game needs, and whether agents can finish it at all. Tiny was
measured with agents that had only this repository. Everything else is worked out
or guessed, and says so.

## Six questions

Answer each one. Your step is the highest one that at least two answers reach.

{{QUESTIONS}}

**Micro or tiny:** follow [FACTORY.md](FACTORY.md) as it stands. **Small:** follow it for
one round of play first, and add a [reference study](guides/reference-study.md).
**Above that:** use the list to choose tools, and build the smallest step that proves
the idea before you commit to the rest.

## What each step contains

{{COUNTS}}

## Tokens

Output, fresh input and cache are listed apart because their prices differ by a
factor of up to 100. Most of the volume is an agent rereading its own conversation from the cache.

{{TOKENS}}

- **measured:** the range of the runs below, rounded. **scaled:** worked out on a constant
  ratio between the measured tiny games and one private project, a big-indie 3D
  action game that had used tens of millions of output tokens about 25 days in and was not
  finished. Expect to be off by a factor of three. **guess:** no measurement behind it.
- Much of the private project's use was rework and coordination between agents. A
  smaller, tidier team of agents may need clearly less.
- The larger the game, the more is reread for every line written: about 23 to 41
  times in a tiny game, and many times that in a large one. Short sessions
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
one sentence of task and no help. "Checks" is [evals/grade.mjs](evals/grade.mjs);
"Quality" is a score from 1 to 5 by a model from another family that sees only the
clip and pictures; 4.0 is a pass.

{{RUNS}}
