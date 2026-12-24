# Spooky and the bone

Spooky, the guard dog in the Boneyard, only shows his heart while he eats a bone. This is where
the bone comes from, step by step.

1. **He is hidden** until Luigi comes close enough for him to see. A bone lying in the yard wakes him as well.
2. **He barks, runs at Luigi and bites.** His second attack starts a scene.
3. **A skeleton appears.** It is a small Mr. Bones with 30 HP, and it belongs to this scene alone.
   It is not there before the scene.
4. **Catch the skeleton** like any [ordinary ghost](Ordinary-Ghosts.md#light-first-then-the-vacuum): light, then vacuum. It drops a bone.
5. **Spooky smells the bone,** goes to it and eats. His heart shows, and now he can be caught.

If nothing happens after his attacks, he hides again, and it starts from the beginning.

## When he bites

Spooky doesn't just hit. He holds on to Luigi, and Luigi loses 1 HP every 10 frames until he is free.

- **Flick the stick ten times.** Each new push counts as one. That is twice as many as for a [Grabbing Ghost](How-Ghosts-Attack.md#being-grabbed).
- **Be quick.** With a flick every 5 frames Luigi was free after 51 frames and lost 5 HP. With one every 10 frames it took 101 frames and 10 HP.
- **Do nothing,** and he lets go by himself after 128 frames. That costs 13 HP.

The ten is an accident: his settings file says 5, but [the game never finds it](Settings-That-Do-Nothing.md#spookys-file-is-in-the-wrong-folder).

## Good to know

- The bone falls at the moment the vacuum begins to swallow the skeleton, so it lies where the skeleton was at the end.
- The skeleton also leaves a bone when it goes away in some other ways.
- The bone has to stay near him. If it is gone, so is the heart.

**Where this comes from:** `AEnDog_ExecHiddenWatchBoneOrPlayer` (`0x80106FE8`), `AEnDog_CountActionSetEvtFlag58`
(`0x80108DAC`), the script of event 23, which switches on the generator `eskul_aji`,
`AEnESkull_SpawnBoneOnCaptureStart` (`0x8010A2E8`) and `AEnESkull_SpawnBoneOnDespawn` (`0x8010A30C`). The bite is `AEnDog_OnPlayerContact` (`0x80108A08`)
and `Player_UpdateStatusTimers`.

**What was tested** (USA version, in an emulator, with the real flashlight and vacuum; a small program of ours put
Luigi in the yard and near the ghosts): the scene came after the same steps in every run. The
skeleton appeared less than a second later. In the run in which it was caught, the bone lay there at once, and
Spooky's heart showed twice, for 4 and for 8.6 seconds. The bite was measured
in nine bites with the real setting: four at each of the two speeds, and one without moving the stick.
