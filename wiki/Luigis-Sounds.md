# The sounds Luigi makes

Luigi shouts, groans and pants all the time. [His call](Luigis-Voice.md) is the best known sound, but most of the others work in
families: very different moments share the same few recordings.

## One family, many moments

| Family | When you hear it | Recordings from 40 HP up | Below 40 HP |
|---|---|---|---|
| **Joy** | a ghost or a Boo gets caught in the suction, Luigi holds up something he found, he poses after a win | 1 | 1 other |
| **Effort** | he shakes furniture, and again and again while he pulls at a ghost | 2 | 2 others |
| **Small sounds** | he looks around, opens a door, pushes, nods, gets up after a fall | 2 | 4 others |
| **Startled** | a [scare](Lightning-Breath-and-Scares.md#the-fright), water in his face, the first shake of a [fake door](Fake-Doors.md) | 2 | 2 others |
| **Big fright** | some scenes, and when the treasure flies out of a chest | 1 | 1 other |
| **Scream** | he burns, he runs away in a scene, one kind of [hit](When-Luigi-Is-Hit.md) | 2 | the same |
| **Dragged** | a ghost pulls him off his feet, something bites him, he looks up in a scene | 1 | 1 other |
| **Relief** | he relaxes, the ice melts off him, he gets away from a fake door | 2 | 2 others |
| **Pain** | almost every hit | 3 | the same |
| **Cold** | he shivers | 2 | the same |
| **Poison** | a poison mushroom, or something has got into him | 1 | 1 other |
| **Healed** | his HP goes up | 1 | 1 other |

The names of the families are ours and go by the moment, not by how it sounds. A few more sounds stand alone, such as those for falling
over, freezing, and answering the Game Boy Horror.

## Things to listen for

- **He pants when he is weak.** At 30 HP or less he stands [bent and exhausted](When-Luigi-Stands-Still.md), and about every 26 frames,
  a little less than a second, you hear one of the small sounds. It stops as soon as he walks.
- **Two new pants for the USA.** The Japanese version has only two recordings for the small sounds below 40 HP. The USA version has four,
  so a weak Luigi repeats himself less.
- **Pulling is hard work.** While a ghost hangs on the hose, he groans about twice a second.
- **The chest surprise is late on purpose.** The game waits 20 frames after the treasure comes out before he reacts.

## Never heard

Five entries in the sound list have recordings of their own that nothing starts: no movement, no scene and no code that we found. Together
they are **12 recordings**. They still play when they are started by hand.

There is also the opposite. The movement for a frightened Luigi standing still asks for a sound that has no recording, so it stays silent.

## What was tested

In an emulator, with the USA version. Our program read which recording the sound chip was given and which movement Luigi was in. We did
not judge the sounds by ear.

- **Heard in play:** joy, effort and dragging in a long pull on Lydia, effort at a chest that he shook, looking around, getting up, and the panting at 30 HP.
- **Set off by our program:** the scare, healing, the late chest sound, and all kinds of hits, at 100 HP and mostly at 30 HP too.
- **Started directly:** the five leftover sounds, and the silent one.
- The rest is read from the lists: doors, nodding, fire, ice, water, cold, poison, relief and the scenes. So is the Japanese version.

**Where this comes from:** the `.bas` files in `luige.arc`, joined to his movements with `MotionTbl_luige` and `KeyLink_luige`; the third
table in `LuigiSe.bms`; `PlayerVac_HitEnemy` (`0x800849EC`), `Player_UpdateVacLinks` (`0x800B41E0`), `Player_UpdateFootSounds`,
`SaEnTakara1_ExecNotifyPlayerThenGotoSt6` (`0x80154058`) and `Player_SetHp`. The leftover sounds are `2825`, `282A`, `282D`, `2831` and
`2832`; the silent one is `287E`.
