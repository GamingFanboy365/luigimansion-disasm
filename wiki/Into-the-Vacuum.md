# Into the Vacuum

When a ghost runs out of HP, it is stretched, shrunk and pulled into the nozzle. The game has several ways of drawing this. It picks one
of two for each ghost.

## Two ways to go

| Way | How it looks | Who |
|---|---|---|
| The wave | the body swings from side to side like a flag | ordinary and portrait ghosts, half of the time |
| The twist | the body is wrung like a towel | ordinary and portrait ghosts, the other half, and **every Boo** |

It is a coin flip at the moment of the catch. Boos are the only exception: they always twist.

## How it goes

1. The ghost reaches 0 HP and stays on the vacuum for another ten frames, a third of a second.
2. The pull begins. It starts at 8 to 10 units per frame, a little different each time, and gets faster.
3. The ghost keeps its full size until its remaining way is shorter than 250 units. Then it shrinks to nothing. In the wave it shrinks
   quickly at first; in the twist it shrinks evenly.
4. At the end of the way it counts as caught.

The four catches we measured took 21 to 25 frames for the pull, about 0.8 seconds. A ghost's glow
[shrinks with it](Reading-a-Ghosts-Heart.md).

## It cannot get away any more

Once the pull has begun, the ghost is lost. We turned Luigi away in the middle of it, and we switched the vacuum off. Both times the
ghost still went in, just as fast. Luigi is [safe](When-Nothing-Can-Hurt-Luigi.md) during this time.

## Luigi can be sucked in too

There is a third way, made for Luigi himself. The program has two users for it:

- **Bowser's head**, when it [inhales](Swallowed-by-Bowser.md) and Luigi comes too close. It takes 24 to 29 frames, most of them spent shrinking.
- **Professor E. Gadd's vacuum**, if Luigi stands right in front of its nozzle. We do not know a scene in which this happens.

## The machine in the Lab

The machine that turns portrait ghosts back into [paintings](Gallery.md) uses two more ways, in which the ghosts tumble round and round as if in a
washing machine.

## Never used

The program knows more ways than it uses: numbers 3 to 10, and two more spinning ones, 121 and 122. Two of them, 5 and 9, start at the nozzle and
grow longer, as if something came *out* of the vacuum.

## What was tested

In an emulator, with the USA version. We caught three Garbage Can Ghosts and a Purple Bomber and logged every frame: three waved, one twisted. To
save time a small program of ours set the ghosts' HP to 0 while they were on the vacuum. We also
watched Bowser swallow Luigi. The Boos' twist, the Professor's vacuum, the machine and the unused ways are only read from the code.

**Where this comes from:** `EnThought_UpdateVacLink` (`800C0364`), `VacLink_DrainEnemyHp` (`80081BCC`), `VacLink_UpdateCapture` (`800821D8`),
`Character_StartSuctionWarp` (`80068268`), `SuctionWarp_UpdateStandardType` (`8013F160`), `SuctionWarp_CalcEasedProgress` (`80141558`),
`SuctionWarp_CalcPointDeformMtx` (`8013F620`), `SuctionWarp_StaticData` (`80379750`), `Player_HandleMessage`, `KtEnKoopahead_ExecInhalePlayer`,
`KtOyadama_UpdateBehaviorAndSuction` and `AEnKiFxCue_Update` (`801235A8`).
