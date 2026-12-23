# Several ghosts at once

What happens when more than one ghost attacks Luigi, and when more than one hangs on his vacuum.

## Being attacked by a crowd

After a hit Luigi is [safe for a while](When-Nothing-Can-Hurt-Luigi.md). That time counts for every ghost in the room, not only for the one
that hit him. So a crowd is less dangerous than it looks:

| Who attacked | Luigi | Time | Hits | Shortest gap between two hits |
|---|---|---|---|---|
| One Mr. Bones | stood still | 88 s | 21 | not noted |
| Three Mr. Bones | stood still | 173 s | 38 | 2.5 s |
| The four ghosts of a box in the Sealed Room | stood still | 130 s | 5 | 9.9 s |
| The same four | ran in circles, twice | 272 s | 13 | 4 s |

**Three Mr. Bones do no more harm than one.** One alone hits every 4.2 seconds, three together every 4.5 seconds. Bones that
arrive while he is safe do nothing.

The four in the Sealed Room are a Gold Ghost, a Purple Puncher, a Blue Twirler and a Purple Bomber. Between
attacks they vanish and come back, which costs them time.

## Several on the vacuum

The vacuum can hold up to **six** ghosts. We held one, two and three.

- **Each ghost loses its own HP.** A ghost loses HP while the stick points [away from that ghost](Vacuum-and-Damage.md#pulling-the-right-way).
  If all of them are on the same side of Luigi, one pull works on all of them.
- **Nobody loses less because others hang on.** With two on the vacuum each lost about as much as one ghost alone, so together they lost
  nearly twice as much:

| Ghosts on the vacuum | HP lost per second, each | Together |
|---|---|---|
| 1 | 3.7 | 3.7 |
| 2 | 2.7 and 3.4 | 6.1 |
| 3 | 3.4, 2.8 and 2.4 | 8.5 |

- **They are caught one by one.** A ghost at 0 HP is sucked in at once. The code also has a switch that would make it wait until all the
  others are at 0 as well. Nothing ever turns it on.
- **Two or more give a sure heart.** See [what ghosts leave behind](What-Ghosts-Leave-Behind.md).

## One hit frees them all

This is the real danger of a big catch. We hit Luigi once while two ghosts hung on the vacuum:

| [Kind of hit](When-Luigi-Is-Hit.md) | The two ghosts |
|---|---|
| 1, a cry | both stayed on |
| 2, a flinch | both free at once |
| 3, a step back | both free at once |

Bumping into a ghost is a hit of kind 3, and punches, shockwaves and spears are stronger still. So one ghost that is *not* on the vacuum
can undo the whole catch. The freed ghosts keep the HP they have lost.

Holding ghosts does not protect Luigi. Only the last moment does: while a caught ghost is being [sucked in](Into-the-Vacuum.md), for about 1.4 seconds, nothing can
hurt him.

## What was tested

In an emulator, with the USA version.

- **Crowds:** the Mr. Bones were in the Graveyard. The Sealed Room box was opened with the A button. Our program filled up Luigi's HP
  again and again and wrote down every loss.
- **On the vacuum:** our program put the Gold Ghost, Purple Puncher and Blue Twirler in front of Luigi, hooked them, gave them extra HP and
  steered the stick. The table is from one run each, of 3 to 5 seconds, so small differences mean nothing.
- **Hits during a pull:** one run for each kind, sent by our program. Kinds 4 to 7 were not sent.
- That there are six places, and the switch for waiting, are read from the code.

**Where this comes from:** `VacLinkMgr_Ctor` (`0x8008279C`, the six places), `VacLink_DrainEnemyHp` (`0x80081BCC`),
`VacLink_UpdateCapture` (`0x800821D8`), `VacLinkMgr_WaitForAllDrainsDone` (`0x804D8C10`), `Player_UpdateVacLinks` (`0x800B41E0`) and
`Player_ApplyHitDamage` (`0x800B9124`).
