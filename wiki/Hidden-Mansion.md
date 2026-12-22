# Hidden Mansion

The scripts call it `urayasiki` (裏屋敷, "the mansion's other side"). It is
offered in the lab once the save file has been cleared. Choosing it sets one
flag, and everything that differs comes from the few places that read it.

| Effect | Japan | USA |
|---|---|---|
| Ghosts lose HP twice as fast at the start of a pull ([details](Vacuum-and-Damage.md)) | yes | yes |
| Ghosts stay stunned by the flashlight half as long | yes | yes |
| Luigi takes double damage | no | yes |
| More coins needed for the better heart | no (100) | yes (400 instead of 200) |
| An extra panel on the screen display | yes | yes |

Some fan pages say the double damage is in the Japanese version too
([Super Mario Wiki on Fandom](https://mario.fandom.com/wiki/Hidden_Mansion)).
The Japanese code we read (revision 0) subtracts the plain damage: the function
that doubles it exists only in the USA version.

The hidden mansion uses the same map file, so rooms, treasure and
[Boos](Boos.md) come from the same tables. The European version is known to
differ more than this and has not been studied here.

**Where this comes from:** `MainGame_HiddenMansionFlag` (`0x804D80C0`), set by the
script command `URALUIGI`; every reader is listed in
[version_code_changes.md](../docs/version_code_changes.md).
