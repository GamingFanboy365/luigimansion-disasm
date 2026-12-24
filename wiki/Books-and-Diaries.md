# Books and diaries

Seven books in the mansion can be read. Most of them are hints, and we checked which ones are true. Stand in front of the book and press A.

| Room | Book | What it says, in short | Is it true? |
|---|---|---|---|
| Study | Book of Riddles | Don't turn away from a mystery. Turn to the side and look at it another way | we don't know which mystery it means |
| Study | Neville's Big Baby Care Diary | The twins shake when fire, water, cold or wind comes near | yes, see below |
| Study | Darkness is Their Cheese! | Golden mice love the dark. Get close before the lights come on | yes: see [gold mice](Mice-Bats-and-Flying-Things.md) |
| Study | The Book of Pericles | Spirits live in fire, water and ice. You need a medal to handle them | yes: see [fire, water and ice](Fire-Water-and-Ice.md) |
| Study | E. Gadd's Guide to Ghosts | Some ghosts don't fall for the light. Wait until they drop their guard and show their heart | yes: see [catching portrait ghosts](Catching-Portrait-Ghosts.md) |
| Study | Lydia's Child-Care Diary | The twins hid the key to their room far away, and hate it when somebody spins their toy helicopter | yes, see below |
| Nana's Room | a moldy old journal | Nana filled Miss Petunia's bath with ice. She shivered badly | yes: see [Miss Petunia's bath](Miss-Petunias-Bath.md) |

You can read every book as often as you like.

## Neville's diary helps with hide-and-seek

In [hide-and-seek](Hide-and-Seek.md) the twins sit in two of five boxes. The vacuum makes the right boxes shake:
that must be the wind in the diary. The other three work too: **spray fire, water or ice at a box, and it shakes if a twin is inside.**
An empty box does nothing.

## Lydia's diary tells you how to begin

The key to the Twins' Room lies in a chest in [Nana's Room](Keys-and-Doors.md). And the toy is what starts the
scene with the twins: hold the vacuum on it until it [has turned](Things-That-Wake-a-Ghost.md).

## The Japanese books

| USA | Japan | |
|---|---|---|
| The Book of Pericles | パラケルスの　しょ (*Parakerusu no sho*) | probably Paracelsus, who wrote about spirits of fire and water, not Pericles |
| Darkness is Their Cheese! | やみのチーズ (*yami no chīzu*) | "Cheese of Darkness" |
| Book of Riddles | なぞの　ほん (*nazo no hon*) | "The Mysterious Book" |
| E. Gadd's Guide to Ghosts | オヤ・マーの　オバケにゅうもん | "Oya Mā's Introduction to Ghosts" |

- **The cheese:** the Japanese book is a plainer hint. It says that mice move into *cheese* that lies in the dark. That is where five of the gold mice are.
- **The riddle:** the Japanese book says to turn your back and look at things that way.
- **The toy:** in Japan, Lydia doesn't tell of a time she spun it. She wants to sneak into the room one day and do it.

## An older version

The scripts still hold a first draft of two of the diaries. In Neville's, the twins hated only water and ice. In Nana's, Miss Petunia was called
Rosanna, with a note that the name might change. More of these are in [the first drafts](The-First-Drafts.md).

## What was tested

In an emulator, with the USA version.

- **All seven books:** we put Luigi in front of each one and pressed A. Every one opened.
- **The boxes:** Luigi got an element from our program and sprayed it with the L button. Fire, water and ice each made boxes with a twin rattle, ten of twelve in all.
  The two that didn't were sprayed with fire, and in the next game fire worked on both boxes. We probably missed them. Eleven empty boxes were sprayed too, and none moved.

The Japanese books were only read, not opened in play.

**Where this comes from:** the scripts and texts of the events 39 and 55 to 60, and `AEnNoMove2_ForceRattleIfHiderInside` (`0x800FAAD4`),
which fire, water and ice all call. The function names are ours.
