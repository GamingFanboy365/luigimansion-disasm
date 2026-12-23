# Starting over

You can go back to the title screen at any time without getting up from the couch.

**Hold B, X and Start together for half a second.**

- **All three, without a break.** Let go of one and the count starts again at zero.
- **Everywhere.** The game checks this in every frame of every scene, not only in the mansion.
- **Once per press.** To do it a second time, you have to let go first.
- **Nothing is saved.** What you did since your last talk with a [Toad](Toad-and-Saving.md) is gone.

The Reset button on the console does the same, but at the moment you let go of it.

## What happens then

1. The game measures the neutral position of the sticks again. If Luigi walks on his own because a stick was not in the middle when you switched
   the console on, this helps.
2. [Rumble](Rumble.md) stops.
3. The music fades out.
4. The screen [fades to black](Fades-and-Wipes.md), and the title screen loads.

**If the disc is no longer in the drive,** the game restarts the whole console instead. It waits until the
[memory card](The-Memory-Card.md) is finished first, so this can't cut a save in half.

## What was tested

In an emulator, with the USA version, in the Billiards Room. B and X alone did nothing. All three for less than half a second did nothing. All three for
half a second led to the title screen. The Reset button and the missing disc are only read from the code.

**Where this comes from:** `Reset_CheckButtonCombo` (`80005CF8`), `Reset_Update` (`80005E04`), `Scene_RequestChange` (`8000B334`),
`Scene_CheckChange` (`8000B4A0`).
