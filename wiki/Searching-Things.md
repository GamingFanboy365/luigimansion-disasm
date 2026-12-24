# Searching things

Press X to look through the [Game Boy Horror](Game-Boy-Horror.md), aim at something and press A. Luigi says what he thinks of it.
This page is about furniture. What ghosts think is on [its own page](Reading-a-Ghosts-Heart.md).

## How the game picks a thing

1. A straight line goes out from the middle of the view.
2. The game takes the nearest piece of furniture the line hits, but only in the room Luigi is in.
3. It also looks for the heart of a portrait ghost near that line.
4. The nearer of the two wins.

There is no limit for the distance: if the line reaches it, Luigi can search it. The words come about one second after pressing A.
If the line hits nothing, nothing happens.

Each piece is a simple box for this, so the line can hit a little beside the picture you see. A piece can also cover another one behind it.

While words are on the screen, **everything stands still**, ghosts too. You can read in peace.

## The lines

The mansion has 730 pieces of furniture. Each one has a number for its line.

- 92 pieces only get "Looks ordinary... A little TOO ordinary." It is the most common line by far.
- The mansion uses 116 different lines. 27 of them belong to a single piece. The best ones are in [what Luigi thinks](What-Luigi-Thinks.md).
- A few pieces have two lines, one after the other. A sign in the Boneyard is one: Luigi asks what is written on it, then reads
  "HERE LIES MR. BONES...QUIET!"
- Six pieces say nothing at all. Five of them are the [cheese](Mice-Bats-and-Flying-Things.md) that brings out a gold mouse.

## Lines that change

| What | At first | Later |
|---|---|---|
| Toad in the Foyer | Luigi likes his red polka dots | nothing during the [blackout](Areas-and-Blackout.md) |
| The big door in the Foyer | it won't open | "ordinary", once the first part of the game is over |
| The hot bath | someone should cool it | "ordinary", once Miss Petunia is beaten |

## Things that do more

- **Mirrors** do not get a line. They [take Luigi to the Foyer](Game-Boy-Horror.md#going-home-through-a-mirror).
- **Furniture hiding a [Boo](Boos.md)** makes "WHAT'S THIS?" blink.

**One picture stays silent.** In the upstairs Washroom, the left one of two pictures should have a line. Its box is [in the wrong place](Things-in-the-Wrong-Place.md).

## Lines nobody can hear

Three lines are finished, but no piece on any map leads to them:

- one about something that looks as if it was used recently
- one about something that stands still all the time
- one about doors that are meant to open

## What was tested

In an emulator, with the USA version. Luigi searched all around in the Foyer and the Dining Room, up to about 670 units away.
We checked Toad's line before and during the blackout, and that ghosts stop while words are shown. We switched the blackout on directly.

Counted from the game's files: the pieces and the lines. Only read from the code and the scripts: the changes at the big door and the bath,
and that there is no limit for the distance.

**Where this comes from:** `PlayerExamine_Update` (`0x80085D00`), `FurnCtrl_FindNearestOnSegment` (`0x8007BB10`), `FurnCtrl_SetExaminedFlag`
(`0x8007BD00`), `FurnCtrl_HasNoExamineEvent` (`0x8007BBF4`), `FurnCtrl_HasHiddenTelesa` (`0x8007BBC8`), `event77` and `furnitureinfo` in the maps.
