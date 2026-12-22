# Hidden Mansion

The scripts call it `urayasiki` (裏屋敷, "the mansion's other side"). It is
offered in the lab once the save file has been cleared. Choosing it sets one
flag, and everything that differs comes from the few places that read it.

| Effect | Japan | USA |
|---|---|---|
| Ghosts lose HP twice as fast at the start of a pull ([details](Vacuum-and-Damage.md)) | yes | yes |
| Ordinary ghosts stay [stunned](Flashlight.md) by the flashlight half as long | yes | yes |
| Luigi takes double damage | no | yes |
| More coins needed for the better heart | no (100) | yes (400 instead of 200) |
| An extra panel on the screen display | yes | yes |

## What it means in play

- **Catching ghosts is easier.** The faster loss lasts for the first 10 frames of a pull.
  In that time a ghost loses 10 HP instead of 5, so one with 10 HP is caught right away.
  After that, both mansions are the same.
- **Stunning ordinary ghosts is harder.** The flashlight leaves half the time to start the
  vacuum. Portrait ghosts are not affected.
- **Mistakes cost more** in the USA version. A hit that takes 10 HP takes 20.

## What stays the same

Some fan pages say the double damage is in the Japanese version too.
The Japanese code we read (revision 0) subtracts the plain damage: the function
that doubles it exists only in the USA version.

The hidden mansion uses the same map file, so rooms, treasure and
[Boos](Boos.md) come from the same tables.

## The European version

It has not been studied here. It is public knowledge that its hidden mansion goes much
further: the building is mirrored, other ghosts appear and the boss fights are harder.

**Where this comes from:** `MainGame_HiddenMansionFlag` (`0x804D80C0`), set by the
script command `URALUIGI`; every reader is listed in
[version_code_changes.md](../docs/version_code_changes.md).
