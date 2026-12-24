# Reading a ghost's heart

[Portrait ghosts](Portrait-Ghosts.md) have thoughts, and the [Game Boy Horror](Game-Boy-Horror.md) can read them. Press X, aim at the ghost's
heart and press A.

The thought is often a hint for [making its heart show](Catching-Portrait-Ghosts.md).

## How to aim

- The heart is a thing of its own, separate from the ghost. It is only there while the scan view is open.
- The line from the middle of the view must pass close to the heart. The ghost's body does not count.
- Furniture in front of the heart gets in the way. Then Luigi talks about the furniture instead. If that happens, try from another side.
- The distance matters little. It worked from 690 units away, across Neville's room.
- Only portrait ghosts have thoughts. [Ordinary ghosts](Ordinary-Ghosts.md) do not.
- The ghost and everything else stand still while you read. Reading a thought does not wake or stun the ghost.

## Thoughts that help

| Ghost | What it thinks about |
|---|---|
| Neville | you cannot see him, but he can see you |
| Lydia | her hair, and all the time she spends at the mirror |
| Chauncey | "(Horsey...rocky...horsey...)" |
| Mr. Luggs | nobody can see him in the dark |
| Shivers | Melody, and how he burns for her |
| Miss Petunia | her hot shower |
| Sir Weston | how much he loves the cold |
| Uncle Grimmly | nobody will find him |

## Thoughts that only show off

| Ghost | What it thinks about |
|---|---|
| Biff Atlas | his muscles, and Luigi as a punching bag |
| Slim Bankshot | "(You want some of this?)" |
| The Floating Whirlindas | one says Luigi will never find their weakness, the other "(I don't think this gent can even see us!)" |
| Melody Pianissima | Luigi can't play a note |
| Madame Clairvoya | destiny |
| Vincent Van Gore | the power of his creations |
| Nana | a funny man she could play with |
| Sue Pea | she won't wet the bed |
| Spooky | "(Woof woof woof!)" |

The three Clockwork Soldiers each have a thought. The first one only squeaks, the second asks you not to look, and the third thinks of its valve.

## Thoughts that change

| Ghost | When |
|---|---|
| Melody | during her fight she thinks of her music sheets. See [Melody's quiz](Melodys-Quiz.md) |
| Shivers | after his candles catch fire, he mixes up his own words |
| Chauncey | "(Stay away!)", after a certain mark is set |
| Uncle Grimmly | he has two entries, but the one for the time before the [blackout](Areas-and-Blackout.md) is empty. He is only there during it |
| Henry and Orville | in their fight, one shouts "(Guh-waaaa!)" and the other "(SMASH!)". Before that they have no heart to read |

Chauncey's mark is shared: several tricks with the vacuum in other rooms set it as well.

## What was tested

In an emulator, with the USA version. Our program put Luigi in front of 22 of the ghosts, turned the view to the heart and pressed A. We read every
thought in the first two tables this way, and those of all three soldiers. For the later thoughts of Melody, Shivers and Chauncey we set the marks
directly. Uncle Grimmly was read during a real blackout. For Chauncey, Lydia and Shivers we set the marks that make them appear, and we
took the Whirlindas' six helpers away.

The twins were read in the middle of their fight. Their toys race around, so our program held them still for the moment of the question.
Before and during the [hide-and-seek](Hide-and-Seek.md) they have no heart. The twins who invite Luigi to play are stand-ins for the scene, and the game counts them as
ordinary ghosts. They carry the number of the line about "this gent", but nobody can ask them for it. Only the Whirlindas say it.

**Where this comes from:** `PlayerExamine_Update` (`0x80085D00`), `PlayerExamine_FindCharacterInFront` (`0x80086434`), the character `heart`,
`event78`, the `msg_no` column in `characterinfo` and `teidencharacterinfo`, and `SaEnSituji_TryLightCandles`.
