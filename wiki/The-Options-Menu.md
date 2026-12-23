# The options menu

E. Gadd's picture on [the file screen](The-File-Screen.md) opens the options.

| Row | Choices | Good to know |
|---|---|---|
| Sound | Mono, Stereo, Surround | works at once. It also changes the console's own setting: Mono to mono, the others to stereo |
| Rumble | ON, OFF | works when you leave the menu. See [rumble](Rumble.md) |
| Controls | Standard, Sidestep | A shows a picture of the controller. See [controls](Controls.md) |
| Brightness | none | shows a test picture, see below |
| OK! | | back to the file screen, the same as B |
| View a Pikmin(TM) Movie | | USA version only. It is the only film file on the disc |

## Brightness changes nothing

This row has no setting. E. Gadd's picture turns into two halves with ghosts on them: brighter ones on the left, very dark ones on the right. "Adjust the
brightness on your TV until the ghosts on the right start to disappear."

## Sound follows the console

If the console is set to mono, the game starts in mono, whatever was saved. If the console is set to stereo and the save says mono, the
game starts in stereo.

## One set for all three files

The options belong to the card, not to a file. All three files share them.

**They are not saved right away.** Leaving the menu only puts them into the game's memory. They reach the [memory card](The-Memory-Card.md) with
the next save, or when a file is copied or erased. Change something and switch off, and it is gone.

## What was tested

In an emulator, with the USA version. We walked through all six rows and changed the first three.

- Rumble was still allowed after choosing OFF and was cut off on leaving the menu.
- The controller picture opened with A and closed with B.
- Three seconds after leaving the menu, the save file on the card had not changed.

Only read from the code: how the console's sound setting is used, and that copying, erasing and saving write the options. The film was not played.

**Where this comes from:** `DataSelect_Run` (`0x8004A004`), `GameOptions_StoreToSave` (`0x8004D400`), `GameOptions_ApplySoundMode`
(`0x8005582C`), `GameOptions_ApplyRumble` (`0x8004D448`), `GameOptions_CopyLiveTo` (`0x80055AA0`) and `ControllerScreen_Run` (`0x80051380`).
