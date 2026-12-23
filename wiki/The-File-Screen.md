# The file screen

What the three pictures tell you before you load, and a joke that takes a few seconds to appear.

## Welcome to whose mansion?

Under "Which file would you like to load?" the game says "**Welcome to your mansion...**". Wait a few seconds and watch the **"y"**. It
fades away by itself, and for a moment the line reads "**Welcome to our mansion...**". Then the whole line fades out and starts again.

The other two questions have lines of their own:

| Question | Line below it |
|---|---|
| Which file would you like to copy? | "More files mean more fear." |
| Do you really want to erase this file? | "You can erase the files," and, a little later, "but not the fear." |

## What a file shows

An empty file is a picture of the mansion from outside. A used file shows Luigi in the Foyer. The chosen file is in colour and adds:

| On the picture | What it means | When it is there |
|---|---|---|
| "Up to Area 1" to "Up to Area 4" | one more than the last boss caught: Chauncey, Bogmire, Boolossus | always |
| a number with "G" | the money of the last report at the end of an area | always, 0 before the first report |
| a Boo and "17/50" | Boos caught | once the game has explained the Boos |
| a small green number | how often the game was finished on this file | after the first time |

**The money is not what Luigi carries now.** It only changes when an area ends and the game adds everything up. See
[treasure and rank](Treasure-and-Rank.md).

## Copy and erase

- **Y copies**, and only if at least one file is empty. Without an empty file the words "Y Button ... Copy" are missing and Y does nothing. With
  two empty files, the stick picks one.
- The copy is exact: area, Boos, money and how often the game was finished.
- **X erases.** The ghost pointer always starts on **No**, so pressing X and then A by mistake is harmless. After Yes, the file is empty at once and
  cannot be brought back.
- An empty file cannot be copied or erased.

What the game says about a missing, full or damaged card is on [the memory card](The-Memory-Card.md).

## Loading a finished file

A file on which the game was finished starts with seven story marks already set. Two of them matter most in the [lab](The-Lab.md):

- "the first visit is over", so E. Gadd skips his introduction and the menu comes up at once;
- "this file has been finished", so the menu also lists the [Hidden Mansion](Hidden-Mansion.md).

## What was tested

In an emulator, with the USA version. Our program wrote three made-up files into memory while the screen was open and moved the stick and
buttons.

- All three pictures showed what the table says: Area 1 with 123,456 G and nothing else, Area 3 with 17 Boos, and Area 4 with 50 Boos, a green 3
  and 123,456,780 G.
- We took pictures of the disappearing "y" and of both lines of the erase question.
- A copy was the same, byte for byte, apart from the marks that say how the file is used. A on No kept the file, and A on Yes emptied it.
- Of two files that differed in being finished once or never, only the finished one started with the seven marks.

Only read from the code: what an empty file refuses, when the money is written, and what the two marks change in the lab (that comes from the scripts).

**Where this comes from:** `DataSelect_Run` (`0x8004A004`), `DataSelect_UpdateSlotInfoPanes` (`0x80049818`), `DataSelect_CopySlot`
(`0x8004D15C`), `DataSelect_EraseSlot` (`0x8004D134`), `DataSelect_SetFlagsForClearedSave` (`0x8000B910`) and `AccountTally_BuildLayout`.
