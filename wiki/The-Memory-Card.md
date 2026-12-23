# The memory card

How the game protects your save, and every message it can show about the card in Slot A. The game needs **three blocks**.

## There are always two saves

The save on the card is stored **twice**. Each copy holds all three files and the options, with a counter and a checksum.

- Every save writes over the **older** copy and leaves the newer one alone.
- When the game starts, it checks both and takes the newer one that is intact.
- So if the power fails while saving, you lose the last save, not everything.

| Damaged copy | What the game loads |
|---|---|
| none | the newer one |
| the older one | the newer one, without a word |
| the newer one | **the older one, without a word** |
| both | nothing: "Your saved data was corrupted. It has been erased." |

If a file seems to have gone back by one save, this can be the reason. The game does not tell you.

**"It has been erased" is not quite true yet.** At that moment only the game's memory is empty. The damaged file on the card is still
there and is only overwritten by the next save.

## It has to be the same card

When a file is loaded, the game remembers a number that belongs to the save on that card. If another save of the game is in the slot later, saving is refused:
"The Memory Card in Slot A is not the same one used to start this game." Nothing is written.

If you start without a card, you can put one in later: the save screen asks for one and goes on once it is there. By the code this only works with a card
that has no save of this game yet. With an old save on it, it counts as a different card.

## Messages on the file screen

| Situation | Message | You can still play |
|---|---|---|
| no card | "There is no Memory Card in Slot A." | yes, without saving |
| something else in the slot, or a card that cannot be read | "The object inserted in Slot A cannot be used." | yes, without saving |
| fewer than three free blocks | "There are no empty spaces on this Memory Card. You must have three blocks of memory available to save your game." | yes, without saving |
| too many files on the card | "No more files can be saved. You have exceeded the file limit." | yes, without saving |
| unformatted card | "The Memory Card in Slot A must be formatted. Do you want to format it now?" | after an answer |

In the first four cases the three files are replaced by a single picture called **START**, with "This game can't be saved." below it.

## Formatting

The game asks twice. The pointer starts on Yes for the first question and on **No** for the second: "If the Memory Card is formatted, all saved
data will be erased. Is this OK?" While it formats, the screen says "Saving...".

## Messages when saving in the mansion

They are the same, with "Unable to save." above them. In addition:

- "Saving... Do not touch the Memory Card or the POWER Button."
- "The game was saved."
- "The game may not have been saved." The game reads every save back and compares it.

## What was tested

In an emulator, with the USA version.

- **The two copies:** we wrote saves with 1,000 G and 2,000 G into them and damaged one byte. All four rows of the table came out as shown.
  It also worked with the newer save in the other place.
- **After "It has been erased"** we pressed A. The file on the card was still the same, byte for byte.
- **Another card:** we changed the remembered number instead of swapping cards. The game refused to save and left the card alone. With the right
  number it saved.
- **No card** and **an unformatted card** were real. The second was formatted by the game after Yes and Yes.
- The other messages were called up by our program, to read them.

Only read from the code: that the game compares every save after writing it, what counts as too many files, and putting a card in later.

**Where this comes from:** `MemCard_ReadSaveFile` (`0x801863CC`), `MemCard_WriteSaveFile` (`0x80186290`), `SaveFile_CalcChecksum`,
`SaveData_IsSameFileStamp` (`0x801860C4`), `MemCard_GetStatus` (`0x80185CA0`), `DataSelectMenu_UpdateStateFromCardStatus` (`0x80047798`) and
`SaveScreen_UpdateStateFromCardStatus` (`0x80054324`).
