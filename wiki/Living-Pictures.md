# Living pictures

Twice in the game, a flat picture moves: the shadow on the shower curtain upstairs, and Mario in the painting at the Secret Altar. Neither is a recorded film.
A second, tiny scene is played out of sight, and the game takes a new picture of it in every frame.

## How it works

1. A model stands in a place of its own, with nothing around it.
2. A second camera looks at it from the front.
3. What it sees is drawn into a picture of 128 by 128 dots.
4. That picture is put onto the curtain, or into the frame.

## The shadow on the curtain

When Luigi comes into the bathroom upstairs, he sees somebody large in the bath, black on the cloth. **It isn't the shadow of Miss Petunia.**

- **It is a separate model**, called `shower`: she, the tub and the shower head in one piece, with a movement of its own.
- **So it doesn't care about the flashlight.** Shine on the curtain from any side, and the outline stays where it is, just as black.
- The real [Miss Petunia](Miss-Petunias-Bath.md) only shows up when the curtain has been opened.
- **It is thrown onto the cloth like a slide.** When the cloth moves, the picture bends with it.

## Mario in the painting

At the Secret Altar, Mario is caught in the painting and keeps moving. Luigi first sees him from [the bottom of the well](The-Bottom-of-the-Well.md). The model is called `dmario`. He has four movements and goes through them in a circle:

| Movement | How often |
|---|---|
| 1 | one to three times, by [chance](Chance-and-Luck.md) |
| 2 | once |
| 3 | one to three times, by chance |
| 4 | once, then from the start |

From one to the next, he takes 6 frames (a fifth of a second) to change over. Because of the chance, he never does quite the same thing for long.

**The picture wavers** a little, as if seen through water. For that, the game fills 8,192 bytes with random numbers once, when it is switched on, and pushes the
dots of the picture around with them.

**Then Bowser comes.** On the way to [the last fight](The-Last-Fight.md) the painting changes from Mario to Bowser. Both pictures are there at the same time, and Mario
slowly becomes transparent. That takes 128 frames, a good four seconds. Bowser is a model of his own as well, `dkoppa`.

The painting stops moving for good when Luigi takes it with him.

## What was tested

In an emulator, with the USA version. We put Luigi in both rooms with a small program and lit the Secret Altar.

- **Bathroom:** the outline was on the curtain at once. The flashlight passed over it several times, and it stayed the same.
- **Secret Altar:** Mario moved in the frame. We logged how the first movement ended and the second began. Then we set the switch that the script for the last fight sets, and took
  pictures: Bowser showed through more and more, and Mario went away at the speed given above.
- The other two movements, the chances and the bending of the cloth are read from the code.

**Where this comes from:** `Event05_OnStart` (`0x8002CC8C`) and `Event06_UpdateModels` (`0x800605BC`), which play the two scenes; `EvtModelTex_Render`, the second camera; `Cloth_SetupProjTexStage`
for the curtain; `EvtModelTex_DrawWarpedWorldQuad` (`0x8005FDD4`) and `NoiseBytes_Fill` (`0x8005FD80`) for the wavering; the command `OVERLAP` in `event74`. The function names are ours.

See also: [the talking pictures](The-Talking-Pictures.md), [things that wake a ghost](Things-That-Wake-a-Ghost.md).
