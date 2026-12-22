# From an idea to a small finished game

Follow this when someone gives you an idea and expects a playable game back.
Decide open questions yourself and note them in the game's README. Work through
the steps in order; each ends in a gate. Agents reliably get the program right
and stop there: the first complete version is usually about half of the work.
What is missing by then is feedback, a finale and a picture worth looking at,
so steps 4 to 6 are where most of your effort goes.

This is for micro and tiny games, under half an hour of play. If the idea
is larger, find its size in [SCOPES.md](SCOPES.md) and build the smallest slice that proves it.

## 1. One-page design

Write `DESIGN.md` in the game folder, under a page:

- The one decision the player keeps making, and why both options are tempting.
- Goal, danger, controls: each in one sentence a stranger understands.
- **Three stages.** Each adds something new, not only a bigger number: a new
  threat, then two threats at once, then a finale unlike anything before it.
- The look in one line: a named light source or time of day, five colours, and
  what is big in the frame. The thing the player controls or protects should
  take up at least a sixth of the screen height.
- What makes a second round different (seeded variation, a choice, a best score).

Gate: read only the design; if stage 3 sounds like stage 1 faster, rewrite it.

## 2. Stack

| Game | Default | Leave it when |
| --- | --- | --- |
| 2D | one HTML page, canvas 2D, plain ES modules, no build step | thousands of sprites: PixiJS |
| 3D | three.js, packed with Vite | you need an editor or a console build: Godot |
| Text or menus | HTML and CSS | never |

Sound: generate it with WebAudio or ZzFX. Fonts and art: draw in code, or take
CC0 or OFL files and ship them in the folder. Look anything else up with
`python3 scripts/query.py --search "word"`; do not read the whole data file.

## 3. Grey-box that a script can play

Fixed time step, one seeded random generator for rules (a separate one for
looks), all tuning numbers in one file. Expose a read-only hook:

```js
window.__game = {
  get phase() {},      // 'title' | 'playing' | 'paused' | 'won' | 'lost'
  snapshot: () => ({}), // plain JSON of the rules state, with `time` = seconds this round
  bot: (kind) => ({ keys: ['ArrowLeft'], pointer: null }),
  // kind 'win' or 'lose': which keys to hold now, or pointer {x, y, down} in page pixels.
  // It only answers. It must never change the game.
};
```

`?seed=5` in the address fixes the round. Enter, Space or a tap starts and
restarts. It plays both with the keyboard (arrows, WASD or Space) and by touch on
a 390 by 844 phone. Give the main action a simple sound now. Add tests that
`npm test` or `node --test` runs, and a `CREDITS.md` with one line per item: the
game code and every shipped font, picture, sound and package, each with its
source (a URL or "original") and licence.

Gate: `node evals/grade.mjs ../game` from this repository exits 0 (Node 22+, Chrome). If a check fails,
fix the game, not the check. It takes about half a minute; run it after every change.
If you start a server of your own, let it pick a free port (port 0): a fixed one
may already belong to another program on the machine.

Second gate, before any art: is there a game in it? In your tests, not through the hook,
play twenty seeds with each of these. If a line fails, change the rules now.

| Player | Must |
| --- | --- |
| careful: the `win` bot | win at least 18 |
| late: the same, half a second behind | win 5 to 15 |
| one slip: the same, but misses the first threat | win at least 10 |
| obvious: always the safe answer, never the tempting one | score under two thirds of careful |
| idle: does nothing | lose, in the first third of a full round |

## 4. Feedback pass

List every event: each player action, each hit taken or dealt, each pickup, each
stage change, the win, the loss. Give every one of them, within a tenth of a second:

1. movement of the thing that acts: recoil, squash, lean;
2. a flash or colour change on the thing that is hit;
3. a burst of at least a dozen particles that fly the way the force went, spread over a
   quarter of the screen width and visible for a third of a second;
4. weight: a 40 to 80 ms freeze or a 3 to 8 pixel shake, larger for larger events;
5. its own sound, pitched slightly differently each time.

A success also shows a rising number or word where it happened. A near miss gets
a smaller version. The danger is announced before it lands, in the scene itself.
Being hurt looks nothing like a success: another colour, the whole scene reacts, and
the thing that was hit shows the damage until it recovers.

Gate: film the winning and the losing round (`--bot lose`, step 6), and cut one second
around a success, a hit taken and a mistake. At 390 pixels wide, cover the text and
the meters: you must still find the frame where it happened and tell good from bad.

## 5. Picture and stages pass

- Fill the frame: background, middle and foreground layers that all move a little.
  Large empty areas read as unfinished.
- Threats are drawn as things, with a body, an edge light and a trail. Not lines,
  outlines or plain shapes. Same line weight and palette as everything else.
- Each stage changes the whole scene: colour, weather or crowd, sound. The last
  fifth of the round is the busiest. After the opening, never leave two seconds
  with nothing to do.
- Nothing passes over or under the score and meters: keep threats and their
  entrances out of that strip. Text stays readable at 390 pixels wide, and the
  scene fills a tall phone screen down to its lower edge.
- The title names what ends the round, not only the keys. A hint leaves the moment
  the player has done what it says or something else becomes more urgent. A new
  threat is explained when it first appears, in a line under eight words. Clear
  floating words before the ending comes up.
- The ending is a scene, not a box over a frozen game: what was won is seen. It
  shows score and how it was made up, best score, one line on why the round ended,
  and how to play again. Check the losing screen as well: praise or
  numbers that contradict it look broken.

## 6. Watch it move, then fix it

A still cannot show feedback. Film the bot's round and look at the motion:

```sh
node evals/grade.mjs ../game --clip clip.mp4 --fps 12 --shots shots
node evals/grade.mjs ../game --clip lose.mp4 --fps 12 --bot lose      # what being hurt looks like
node evals/grade.mjs ../game --clip phone.mp4 --fps 12 --phone
ffmpeg -y -i clip.mp4 -vf "fps=1,scale=390:-1,tile=5x6" -frames:v 1 round.jpg
ffmpeg -y -ss 8 -t 1 -i clip.mp4 -vf "fps=12,scale=390:-1,tile=4x3" -frames:v 1 hit.jpg
```

`round.jpg`: could a stranger order the frames from early to late? Make one `hit.jpg`
for each moment in the step 4 gate, with `-ss` set to when it happens. Look at the
phone film too. `shots/end.jpg` is the losing screen.

Then get a fresh pair of eyes: another model if you have one, otherwise a new
agent that has not seen the code. Give it only the pictures and ask for a score
from 1 to 5 (3 = acceptable, 5 = people would pay) and the worst problem on: clear
to a newcomer, feedback, looks intended, later play richer, wants another round.

Gate: average 3.5 and nothing under 3. Otherwise fix the worst problem at its
cause and film again. Expect three rounds of this; if you passed on the first,
the reviewer was too kind.

## 7. Balance and ship

Run both step 3 gates once more on the exact folder you hand over. The README says how to play, how to run, and what a store upload still needs.
