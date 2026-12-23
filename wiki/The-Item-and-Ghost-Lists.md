# The item and ghost lists

Z opens them on the [Game Boy Horror](Game-Boy-Horror.md). The Control Stick changes between ITEM and GHOST. B or Z closes them.

## Items

| Panel | What is in it | When a row appears |
|---|---|---|
| top left | coins, bills, gold bars | always, even at 0 |
| bottom left | sapphires, emeralds and rubies, then diamonds, pink diamonds and gold diamonds | each one once Luigi has it |
| top right | small, medium and large pearls | all three as soon as he has any pearl |
| small, on the right | the fire, water and ice medals | each one once he has it |
| tall, far right | Mario's hat, letter, star, glove and shoe | each one while he has it |

An empty panel is not a mistake. It only means that there is nothing to show yet. What everything is worth is on
[treasure and rank](Treasure-and-Rank.md), and Mario's things have [their own page](Marios-Lost-Things.md).

There are no keys in the list. A key shows up on [the map](Game-Boy-Horror.md#map), at the door it fits.

## Ghosts

22 pictures: three rows of six and one of four. A ghost Luigi has not caught is an empty blue square.

- The C Stick moves the frame. At the edge it goes round to the other side.
- A opens a card with a bigger picture, the name, the age and a short text. The first one: "The Bookish Father, Neville, 42 Years Old. Neville
  spends his afterlife reading all the books he missed while living."
- On an empty square, A only makes a sound.
- B closes the card first, then the list.

One small touch: the game changes "Years Old" to "Year Old" for a single ghost, the baby.

## A switch for everything

The list has a hidden switch. With it on, all 22 ghosts and the three medals are shown, and every card can be opened, whatever Luigi has caught. The
game sets it to off each time the list opens, and nothing ever turns it on. It still works: with our program we switched it on and read
a card of a ghost that was still free.

It looks like a helper from the making of the game.

## What was tested

In an emulator, with the USA version. We gave every row its own number and gave Luigi the medals and Mario's things, to see which picture belongs
to which. The empty lists come from a new game.

Only read from the code: when a single row appears, how the frame goes round the edges, and the sound on an empty square.

**Where this comes from:** `ListScreen_Run` (`0x8005232C`), `ListScreen_BuildLayout` (`0x800519E0`), `ListScreen_LoadArchive` (`0x80051908`), `ListScreen_GhostObjTypes`
(`0x8033804C`) and the layouts `list_1.blo` and `list_2.blo`.
