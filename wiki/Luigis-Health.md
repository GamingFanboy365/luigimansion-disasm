# Luigi's health

Luigi has 100 HP when he is healthy. The heart in the corner shows the number, but the game tells you in other ways too.

## What changes on the way down

| HP | What changes |
|---|---|
| below 70 | [his call](Luigis-Voice.md) comes from the second group of recordings |
| 70 or less | his [humming](Music-and-Sound.md#the-mansion-music) in dark rooms changes |
| below 40 | the call changes again, and so do most of his other voice sounds |
| 40 or less | the humming changes again |
| 30 or less | he [stands bent and exhausted](When-Luigi-Stands-Still.md) as soon as he stops |
| 30 or less | he makes [the worst of his three faces](Luigis-Three-Faces.md) while he stands |
| 30 or less | [ghosts](What-Ghosts-Leave-Behind.md) and [some furniture](Chests-and-Furniture.md) leave hearts more often |
| 0 | the game is over |

So 30 HP is the important border. Below it the game helps, and that is worth using: search furniture and catch small ghosts before you
look for a Toad. Toads [do not heal](Toad-and-Saving.md).

What costs HP is on [Vacuum and damage](Vacuum-and-Damage.md), [Dragged by a ghost](Dragged-by-a-Ghost.md) and [Items and hazards](Items-and-Hazards.md).

## Good night!

At 0 HP this happens, all within six seconds:

1. The music changes to `GoodNight.com`, and Luigi falls down. The heart turns pale.
2. The picture loses its colours, a little more in every frame.
3. **"Good night !"** appears over it. The writing is fully there after less than four seconds.
4. The screen goes dark and the title screen comes back.

There is no second try from the same spot. You go on from the last time you [saved](Toad-and-Saving.md), and a loaded game starts in the
lab. Only the [Training Room](Training-Room.md) is different: there the room simply starts again.

In the USA version Luigi also makes a last sound, and most other sounds are switched off for it. The Japanese version has only the
music.

## What was tested

In an emulator, with the USA version. Our program set Luigi's HP with the game's own function, or gave him one last hit of 10 HP.

- After the last hit, the title screen was called 180 frames later, which is six seconds. The writing reached its full strength after
  a little more than 100 frames.
- We looked at the pictures: the pale heart, the grey room and the writing.
- The borders of the call, the humming and the standing were each tested with the HP just above and below. See their own pages.
- The difference to the Japanese version is read from the code.

**Where this comes from:** `Player_SetHp`, `MainGame_UpdateGoodNight` (`0x8005F814`), `GoodNight_Update` (`0x800442EC`),
`GoodNight_DrawDesaturatedScreen` (`0x8005F8B8`), `Sound_PlayPlayerDeathSeAndSilenceCategories` (`0x8018B7C8`),
`Sound_SelectBgm07LayerTrack` (`0x8018B83C`) and `ItemAppearTable_RemapRowWhenLowHp` (`0x800E85C8`).
