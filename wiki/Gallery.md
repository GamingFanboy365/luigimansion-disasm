# The Gallery

The Gallery is map 6: a front room, two halls and a room at the far end. It has 23
numbered frames, one for each [portrait ghost](Portrait-Ghosts.md) and one for King
Boo, plus one large picture by the entrance that shows your best
[rank](Treasure-and-Rank.md).

## Who hangs where

The number is the one on the wooden plate under the frame. It is a different order
from the in-game ghost list, and it matches the Professor's own numbers: he says
"The last ghost I caught was No. 22, Boolossus."

| Plate | Ghost | Where |
|---|---|---|
| 1 | Neville | front room |
| 2 | Lydia | front room |
| 3 | Nana | first hall |
| 4 | Chauncey | first hall |
| 5 | Melody Pianissima | second hall |
| 6 | Miss Petunia | second hall |
| 7 | Madame Clairvoya | first hall |
| 8 | Shivers | first hall |
| 9 | Sue Pea | second hall |
| 10 | The Floating Whirlindas | second hall |
| 11 | Mr. Luggs | first hall |
| 12 | Jarvis | first hall |
| 13 | Spooky | second hall |
| 14 | Henry and Orville | second hall |
| 15 | Clockwork Soldiers | first hall |
| 16 | Biff Atlas | first hall |
| 17 | Slim Bankshot | second hall |
| 18 | Sir Weston | second hall |
| 19 | Bogmire | first hall |
| 20 | Uncle Grimmly | first hall |
| 21 | Vincent Van Gore | second hall |
| 22 | Boolossus | second hall |
| 23 | King Boo | far end |

The two halls run side by side, ten frames each. "First hall" is the one on the
side where the Professor stands.

## Frames

Each picture has four versions on the disc, and the best grade so far picks one:

| Grade | Frame |
|---|---|
| 0 | the ghost has not been caught: a bare canvas |
| 1 | bronze |
| 2 | silver |
| 3 | gold |

The grade changes the picture too, not just the frame: every ghost has three
different ones. [Portrait ghosts](Portrait-Ghosts.md) explains how each grade is earned.

- A picture goes up when the tally screen at the end of an area runs. The game
  then copies the grade of every ghost caught so far into the Gallery's record.
- King Boo's place is the exception. Until he is caught nothing hangs there, not
  even a frame.
- The record only ever goes up. It is also kept when a finished file starts over,
  so a gold frame from an earlier game stays.

Pressing A in front of a frame opens a close-up, and B closes it. Each frame has
three trigger spots side by side.

## The rank picture

The large picture near the entrance shows a house on a hill. There are nine
versions: one bare canvas and one for each rank, from a small heap on a brown hill
(H) to a mansion with two towers (A).

It uses the **best** money total ever reached on the file, not the last one. Until
the game has been cleared once, it stays bare. The close-up also shows that best
total in numbers.

## Getting out the first time

The Professor stands by the entrance. If Luigi has not come back from the mansion
yet, talking to him only gives an explanation and a hint: "Don't try that on the
Angel Statues! Heh heh heh..." There is no choice to leave.

The hint is the answer. Pressing A at either of the two tall angel statues in the
front room sets a flag, and from then on the Professor offers a menu:

- Where am I?
- What's a GB Horror?
- Go back to the Lab.
- Sorry to bother you.

After the first trip to the mansion, or on a cleared file, the menu is there from
the start. We checked in an emulator that talking to him twice changes nothing and
that either statue sets the flag, and that King Boo's wall starts out bare.

**Where this comes from:** `Gallery_Init` (`0x80186B40`), `UpModel_Load`
(`0x8018712C`), the number table `Gallery_PortraitSlotById`, `Rank_CalcFromMoney`,
`AccountTally_ApplyPortraitGrades` (`0x8007361C`), `SaveScreen_ResetSlotAfterClear`
(`0x8004D220`), `event28` (the Professor), `event79` (the close-ups), message 57 of
`event77` (the statues), and `gal.pos` in `gallery.bin`.

**Details:** [Events](Events.md), [Maps](Maps.md)
