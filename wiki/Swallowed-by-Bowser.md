# Swallowed by Bowser

In the last fight Bowser sometimes breathes in instead of breathing fire. If he gets Luigi, he swallows him and spits him out again.

## When he does it

When Luigi is in front of him and fairly close, Bowser picks fire or breathing in at random, half and half.

1. **He gets ready**, for 1.5 seconds.
2. **He breathes in**, for up to 2 seconds.
3. If Luigi comes closer than 350 units to his mouth, he is swallowed. He shrinks and
   [flies into the mouth](Into-the-Vacuum.md#luigi-can-be-sucked-in-too) in about a second.
4. He stays inside for a little more than 3 seconds.
5. Bowser spits him out. **Landing costs 15 HP.**

**Sometimes it costs 35.** In some of our tries Luigi lost 20 more *while he was inside*. The game does not really put him away: he is
only invisible, and stands near Bowser's body. 20 HP is what Bowser's feet cost, so they are the likely reason.

## How to get away

| Luigi | What happened |
|---|---|
| stands still in front, 400 to 1300 units away | pulled in, about 28 units per frame |
| runs straight away, from 700 or less | pulled in all the same: the wind is faster than he is |
| runs straight away, from 850 or more | got away more often than not |
| runs sideways, from 900 or less | pulled in every time but once |
| runs sideways, from 1100 | got away |
| uses his vacuum | does not help |

So **don't try to outrun the wind. Leave before it starts.** The 1.5 seconds before it are the time to get far away or to
Bowser's side. If Luigi is far enough away, Bowser gives up after less than a second. But stay out of reach of the tail, which waits
[close behind him](Boss-Fights.md#bowser-and-king-boo).

- **Blinking does not protect Luigi.** He was swallowed while he was [safe](When-Nothing-Can-Hurt-Luigi.md) after a hit.
- **Holding on to a ghost does.** Bowser cannot swallow Luigi while a ghost hangs on his vacuum. The wind still pulls.

## What was tested

In an emulator, with the USA version. A small program of ours made Bowser breathe in, put Luigi at a chosen distance and steered him:
about 50 tries. We left out those in which Luigi was stuck and could not move at all. The distances are measured along the floor,
from the mouth. There are only a few tries for each row of the table, so take it as a rough guide. The rule about a ghost on the
vacuum and the choice between fire and breathing in are read from the code.

**Where this comes from:** `KtEnKoopa_GotoFireStOrSuikoSt` (`0x800A4388`), `KtEnKoopa_ExecSuikoSt` (`0x800A52F0`), `KtEnKoopa_Execire`
(`0x800A537C`), `KtEnKoopa_ExecHakidasi` (`0x800A5544`), `KtEnKoopahead_ExecInhalePlayer` (`0x800A7EE8`),
`KtEnKoopahead_UpdateSuctionAndShot` (`0x800A79E8`), `KtKiryuu_TestSphere` (`0x8008AC78`), `Player_HandleMessage`,
`Player_UpdateSuctionWarp` (`0x800B1F3C`) and `Player_UpdateCrashAndSpitLanding` (`0x800B5110`).
