# The ending

What the game shows after the last cutscene, second by second. How much money each rank needs is on
[treasure and rank](Treasure-and-Rank.md#rank).

## The staff roll

It lasts a little over two minutes and has four parts:

| Part | Length | What it shows |
|---|---|---|
| 1 | 24 seconds | the first names, each beside a picture from the mansion |
| 2 and 3 | 26 and 31 seconds | more names and pictures |
| 4 | 45 seconds | the long list, rolling up the screen |

After that the game waits for the music to end. The USA version waits ten seconds at most;
[the Japanese one](Release-Versions.md) waits as long as it takes.

## Luigi's new house

This takes exactly 45 seconds:

| After | What you see |
|---|---|
| 0 seconds | a text: the Professor thanks Luigi and builds him a house with the treasure |
| 6 seconds | the old mansion appears behind the text |
| 12 seconds | both fade out, and Luigi's new house fades in |
| 14 seconds | a message |
| 16 seconds | the rank |
| 22 seconds | the house turns into a **painting of itself** in a golden frame |
| 25 seconds | "THE END" |
| 33 seconds | **the money, in the lower right corner of the painting, like a painter's signature** |
| 42 seconds | everything fades out, and the title screen comes back |

**No button does anything here.** Neither the staff roll nor the ending looks at the controller, so there is no way to skip them.

## Eight houses, three messages

| Rank | House | Style of the painting |
|---|---|---|
| A | a stone mansion with an L on the front | thick, swirling strokes |
| B | a large mansion with two wings | a red evening |
| C | a wide house with two gables | black outlines, like a comic |
| D | a house with three gables | soft colours under a violet sky |
| E | a house with one tall gable | many small dots |
| F | a small house with a door in the middle | soft and fuzzy, with round clouds |
| G | a hut with a window and a chimney | night, with lights at the gate |
| H | **a tent** | an old brown photograph |

There are only three messages, each with its own music:

| Rank | Message | Music |
|---|---|---|
| A | "Congratulations! Your mansion is complete!" | `Ochi01` |
| B to G | "Welcome to Luigi's NEW Mansion!" | `Ochi02` |
| H | "The haunted mansion disappeared without a trace..." | `Ochi03` |

*Ochi* (落ち) is Japanese for the outcome of a story, and for the punch line of a joke.

**A rank nobody gets.** With no money at all the rank would be 0, below H. The game is ready for that: it would show the tent and the letter H,
but with the friendly message for B to G. It can't happen, because King Boo's crown alone is worth 5,000 G.

The disc also holds [pictures for an ending that is not used](Unused-Content.md#pictures-and-text), among them a sad Luigi with a flower.

## What was tested

In an emulator, with the USA version. Our program switched straight to the staff roll or the ending and set the money.

- The staff roll's four parts took 1,459, 1,578, 1,879 and 2,697 pictures at 60 a second. About two seconds later the ending
  began, and after it came the title screen.
- With 1 G, 20 million, 100 million and no money the game chose the ranks and the music as described. Every step of the ending came
  within three pictures of the times in the table.
- We looked at the staff roll and at the ending for rank A. The other seven houses are described from the pictures on the disc.
- We did not press any button. That none works is read from the code.

**Where this comes from:** `StaffRoll_Run` (`0x8000F874`), `SceneEnding_Init` (`0x8000D1CC`), `SceneEnding_Update` (`0x8000D624`),
`SceneEnding_Draw` (`0x8000E050`), `Rank_CalcFromMoney` (`0x8000D0AC`), `ResHisc_DrawWithFade` (`0x8005772C`), and the pictures in `Ending/`.
