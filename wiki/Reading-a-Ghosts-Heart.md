# Reading a ghost's heart

[Portrait ghosts](Portrait-Ghosts.md) have thoughts, and the [Game Boy Horror](Game-Boy-Horror.md) can read them. Press X, aim at the ghost's
heart and press A.

The thought is often a hint for [making its heart show](Catching-Portrait-Ghosts.md).

## How to aim

- The line from the middle of the view must pass close to the heart.
- Furniture in front of the ghost gets in the way. Then Luigi talks about the furniture instead.
- The distance does not matter. It worked from across Neville's room.
- Only portrait ghosts have thoughts. [Ordinary ghosts](Ordinary-Ghosts.md) do not.
- The ghost and everything else stand still while you read. Reading a thought does not wake or stun the ghost.

## Thoughts that help

| Ghost | What it thinks about |
|---|---|
| Neville | you cannot see him, but he can see you |
| Lydia | her hair, and all the time she spends at the mirror |
| Chauncey | his rocking horse |
| Mr. Luggs, Uncle Grimmly | nobody can see them, or find them |
| Shivers | Melody, and how he burns for her |
| Miss Petunia | her hot shower |
| Sir Weston | how much he loves the cold |
| Clockwork Soldiers | one of them thinks of its valve |

Others only show off. Biff Atlas talks about his muscles, and Spooky thinks "Woof woof woof!"

## Thoughts that change

| Ghost | When |
|---|---|
| Melody | during her fight she thinks of her music sheets. See [Melody's quiz](Melodys-Quiz.md) |
| Shivers | after his candles catch fire, he mixes up his own words |
| Uncle Grimmly | he has a second thought for the [blackout](Areas-and-Blackout.md), the only time he is there. The one for before is empty |
| Chauncey | "Stay away!", after a certain mark is set |

Chauncey's mark is shared: several tricks with the vacuum in other rooms set it as well.

## What was tested

In an emulator, with the USA version, our program aimed at the hearts of Neville, Melody and Madame Clairvoya. Neville's could be read from
350 and from 690 units away. Melody's thought changed when we set the mark for her fight.

The other thoughts are only read from the game's files. Aiming at Lydia and Chauncey did not work from where we stood.

**Where this comes from:** `PlayerExamine_Update` (`0x80085D00`), `PlayerExamine_FindCharacterInFront` (`0x80086434`), `event78`, the `msg_no` column
in `characterinfo` and `teidencharacterinfo`, and `SaEnSituji_TryLightCandles`.
