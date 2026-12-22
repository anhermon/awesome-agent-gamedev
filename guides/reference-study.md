# Reference study: learn from a game that already feels right

Skip it for a micro or tiny game: measured once on a micro game, it took almost three times as
long and did not raise the score ([SCOPES.md](../SCOPES.md)). Try it when someone says "like in
that game", or when a feel pass keeps failing on something larger; nobody has measured that yet. It takes behaviour from the reference:
timing, counts, sizes, order. Never its art, colours, names, screens or sound.

1. **Ask one question.** Not "how does it look" but "what happens in the half
   second after a hit?" One or two questions per study.
2. **Find moving footage**, not articles: official trailers, press kits, or your
   own recording of a copy you have. Raw play without overlays, 60 frames per second if
   possible. Open the frames before you trust a title. Keep footage outside the
   game's folder and never ship it.
3. **Cut it to the moment and count frames.**
   `ffmpeg -ss 12.5 -t 1 -i ref.mp4 -vf "fps=30,scale=320:-1,tile=6x5" -frames:v 1 ref.jpg`
   At 30 frames per second each picture is 33 ms.
4. **Write a target table** before building: what the reference does, what ours
   should do, what ours does now.

   | Behaviour | Reference | Our target | Built |
   | --- | --- | --- | --- |
   | Freeze on a heavy hit | 3 frames, 100 ms | 80 to 100 ms | |
   | Shake after it | 4% of screen height, gone in 0.3 s | the same | |

   If the footage cannot show a value, write "cannot tell". Do not guess one.
5. **Compare side by side** once built, the same moment at the same size:
   `ffmpeg -i ref.mp4 -i ours.mp4 -filter_complex "[0]scale=-2:720[a];[1]scale=-2:720[b];[a][b]hstack" side.mp4`
   Fill in the last column from your own frames and fix the rows that miss.
