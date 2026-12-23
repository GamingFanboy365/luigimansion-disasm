# The ringleader: a Mario and a Luigi who turn on you

The disc holds a complete opponent that the finished game never uses: a player character steered by the computer, with a Poltergust of his own.
He walks up to Luigi, hurts him, and sucks him into his vacuum.

His part of the program is called `KtOyadama`. 親玉 (おやだま, *oyadama*) means **boss** or **ringleader**.

## Two bodies

| Name in the files | Looks like | Notes |
|---|---|---|
| `bmario` | Mario with Luigi's build and the straps of a vacuum on his shoulders | has a model of his own with 116 movements, many of them copies of Luigi's |
| `waluige` | Luigi | uses Luigi's own model. The name looks like *warui* (悪い, "bad") + Luigi |

Both have the same mind. The object list also holds a second set of vacuum parts for them: `bvhead`, `bvbody`, `bwplight`, `bwpwater` and
`bwpair`.

## What he does

He runs on the same code as Luigi. The difference is that nobody holds his controller: the program makes up the button presses. Every 100
frames (a little over 3 seconds) it picks one of seven behaviours at random:

| Number | Behaviour |
|---|---|
| 1 | stands and turns slowly from side to side |
| 2 | walks straight at Luigi |
| 3 | presses buttons at random moments |
| 4 | turns to Luigi and switches his vacuum on |
| 5 | turns to Luigi, holds the trigger that sprays fire, water or ice, and swings the nozzle |
| 6 | **copies you**: he gets everything you do with the sticks and most of the buttons |
| 7 | does nothing |

- **Touching him costs 10 HP.** While Luigi is [safe after a hit](When-Nothing-Can-Hurt-Luigi.md) it costs nothing, but if he keeps standing
  there, the next hit follows as soon as that time is over.
- **His vacuum works on Luigi.** In front of the nozzle Luigi is dragged closer. Within 400 units he is
  [sucked in](Into-the-Vacuum.md#luigi-can-be-sucked-in-too), just as [Bowser](Swallowed-by-Bowser.md) does it. By itself that costs no HP. He
  comes out again right away, and if he is still in front of the nozzle, it starts over.

## Can he be beaten?

He has 100 HP, like Luigi, and he can die. But we found nothing of Luigi's that hurts him:

- **The vacuum** pulls at him and gets no grip. The game only lets you catch things that are on a list of kinds of ghosts, and neither of the two
  is on it.
- **The flashlight** skips him for the same reason.
- **Fire, water and ice** do nothing to him.
- **Other ghosts** can't hurt him by touch. When Luigi bumps into a ghost, his part of the program tells the ghost whom it has hit, and the
  ghost then takes the HP. In the ringleader's version, that step is empty, so the ghost never hears of him.

When we took his HP away ourselves, he switched his vacuum off, fell over with the same movement as Luigi (`death_01`) and stayed on the floor.
The game did not end: no "Good night !", and Luigi could go on.

## What he was for

The files don't say. The name, the hits and the vacuum fit an enemy, perhaps a boss. Copying the controller and pressing buttons at random would
also be handy for testing. Nothing of Luigi's can hurt him, and there is no scene for the end of a fight. So whatever he was meant to be, he looks
unfinished.

## Why you never meet him

- No map places either of the two, and no event names them.
- None of the places in the program that create a character ask for one of them by number.
- The program has a slot for one extra player outside the normal list. It is emptied, but never filled.
- `bmario` does not even fit: unpacked, his file needs 1.7 MB, and loading it takes another megabyte. In the mansion there is not that much free.

## What was tested

In an emulator, with the USA version. A small program of ours created each of them in the Billiards Room with the game's own functions, gave him a
vacuum and put him into the empty slot. Everything after that was the game's own code.

- `waluige` ran with the normal amount of memory. Left alone for 900 frames, he changed his behaviour every 100, sucked Luigi in
  again and again, then walked up to him and hit him twice.
- In another run we kept him at behaviour 2. He walked 420 units to Luigi, stayed close and hit him for 10 HP twice within 150 frames.
- In a third we kept him at behaviour 6 and moved Luigi's control stick. He walked the same way at the same moment.
- To find out what hurts `waluige`, we also put him on the game's list of enemies. Then Luigi vacuumed him from 230 units away for 300 frames, and
  sprayed him with each element for as long. For fire and ice the game itself reported that the shot touched him. He kept all 100 HP. The
  flashlight's rule is only read from the code.
- To find out whether ghosts hurt `waluige`, we held him right against the mice in hallway 43. In 79 frames the game pushed him and a mouse apart,
  so they really touched. He kept all 100 HP, while the same mice cost Luigi 5 HP at a time. Other ghosts were not tried, but the empty step is the same for all of them.
- These two tests were made with `waluige` only. `bmario` runs on the same code, so the result should be the same.
- `bmario` needed more memory than the console has, so the emulator was set to 32 MB. He behaved the same, but he sank through the floor
  until our program held him up. That may be the fault of our setup.

**Where this comes from:** `Character_Create` (`80068F04`), `KtOyadama_Ctor` (`800AB71C`), `KtOyadama_UpdateAiInput` (`800AB944`),
`KtOyadama_UpdatePlayerTracking` (`800AB984`), `KtOyadama_UpdateBehaviorAndSuction` (`800ABA70`), `KtOyadama_ApplyBehaviorToInput` (`800ABD44`),
`Player_Get` (`800AC164`), `Player_Global` (`804D8C28`), `CharColDef_bmario` (`80216C0C`), the [object table](../docs/object_table.md), and
`model/bmario.szp`.
