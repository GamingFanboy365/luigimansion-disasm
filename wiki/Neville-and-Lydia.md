# Neville and Lydia

Father and mother of the family. Neither of them ever attacks Luigi. Neville reads in the Study, Lydia combs her hair in the
Master Bedroom, and both only let themselves be seen while Luigi looks somewhere else.

## What the two share

| | Neville | Lydia |
|---|---|---|
| Room | Study | Master Bedroom |
| Visible | while Luigi's face is turned away from him | the same |
| Damage if Luigi bumps into them | none, he only steps back | the same |
| Heart | by himself, while he yawns | only after the curtain is opened |
| How long | 2.7 seconds | 1.3 seconds |

**What counts is where Luigi's face points,** not his flashlight. Most other hidden ghosts
[look at the flashlight](When-Ghosts-Come-Out.md#turn-the-light-away) instead. You don't have to turn your back completely: about 77 degrees
to either side of "straight away" is still fine, so standing with your side to them is nearly enough.

**Lydia comes second.** Until Neville is caught, she isn't in the house at all. Her room is empty and stays dark.

## Neville

1. Look away. He fades in within half a second and reads.
2. One round of reading takes 2.7 seconds. After **two** rounds he yawns and stretches.
3. The heart shows during the yawn, for 2.7 seconds. Then he reads again, two more rounds, another yawn, and so on.

So look away for five and a half seconds, then turn round. It can be a little less, because the first round may already have begun while
he was invisible.

- **Too early costs you everything.** If Luigi faces him while he still reads, he fades out, and the two rounds start again from
  zero.
- **Once he yawns, turn as you like.** From that moment on he no longer checks where Luigi looks.

If the light only slips off him, he finishes his yawn as if nothing had happened. If he breaks free of the vacuum, or
the light was on him for [too long](Flashlight.md), he vanishes. Then:

- he waits one second, **and Luigi has to be more than 100 units away from the chair**. The chair itself usually keeps Luigi just that far off.
- he comes back to the same chair and reads two rounds again before the next yawn.

Leaving the room does the same: he starts over.

## Lydia

She never shows her heart by herself, however long you wait. She has to feel the draught.

1. Open the [curtain](Things-That-Wake-a-Ghost.md#curtains) with the vacuum. [Leaves](Leaves-in-the-Wind.md) blow in.
2. She waits one second, then turns round.
3. About 1.6 seconds after the curtain has opened, the heart shows. It lasts 1.3 seconds.
4. If nobody stuns her, she floats to the window and shuts the curtain. **While she does that, the light has no effect on her.**
5. Then she vanishes, and is back at her mirror a second or more later. Here, too, Luigi must be more than 100 units away
   from her place.

After that the curtain has to be opened again, every time: when she has shut it, when she has broken free of the vacuum, and when Luigi
has left the room.

**Don't be quicker than she is.** If the curtain opens again in the short moment while she is just coming back, she goes
straight to closing it, without showing her heart.

## What follows from this

- With Neville, patience is all. Count to six before you turn round.
- With Lydia, be ready before the curtain opens. Stand so that you can turn from the window to her in a second and a half.
- Neville is the ghost with the [weakest pull](Rumble.md) of all.

## What was tested

In an emulator, with a small program of ours that read the game's memory:

- **It is the face.** We turned Luigi round and swung his flashlight on its own, and noted 534 times whether Neville showed himself. The direction of
  Luigi's face explained every one of them: he appears once Luigi looks more than 104 degrees away from him. The direction of his body and of the flashlight
  were wrong 3 times each. A second run, with Luigi's head moving all the time, had 13 misses for the face and 25 for the body.
- **Two rounds, then the yawn.** The heart showed again and again, each time for 81 frames.
- **After too much light** Neville was gone for about a second and came back while Luigi stood right at the chair, 103 units away. Closer we couldn't get.
- **Lydia:** the Master Bedroom was empty before Neville was marked as caught, and she was there afterwards. Her heart lasted 44 frames in
  [an earlier test](Catching-Portrait-Ghosts.md#what-was-tested), 40 in the code.

Read from the code only: what happens if the curtain opens at the wrong moment, and that the light does nothing while she closes it.

**Where this comes from:** the class `AEnFamily` (`father` is its kind 0, `mother` its kind 1), with `AEnFamily_ExecHiddenUntilFacingCheck`,
`AEnFamily_ExecVisibleUntilChance`, `AEnFamily_VisibleFramesByMode` (`0x80369F4C`), `AEnFamily_MotherSinpakuFrames` (`0x804D4814`),
`AEnFamily_ExecReady`, `AEnFamily_ExecSimeru` and `AEnFamily_ResetAndRespawn`; `EnThought_IsPlayerFacingAway` (`0x800F548C`). The settings
are built into the code; the game asks for a file `AEnFamily.prm`, but the disc has none. That Lydia waits for Neville is event flag 62 in
the tables `characterinfo` and `observerinfo` of `Map/map2.szp`. The function names are ours.

See also: [when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md), [leaves in the wind](Leaves-in-the-Wind.md).
