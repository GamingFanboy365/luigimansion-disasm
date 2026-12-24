# The bottom of the well

A short, dead-end room under the Courtyard, and the first place where Luigi finds out what happened to Mario. This page covers the scene
there and how it leads to the key.

## What to do

1. Climb down the [ladder](Luigis-Moves.md#ladders) in the Courtyard.
2. Go to the far end of the room, up to the opening in the wall. The scene starts by itself when Luigi is within 65 units of it.
3. Go back to the middle and catch the [Ceiling Surprise](Ghosts-on-the-Ceiling.md) that now hangs there.
4. The light goes on and [key 25](Keys-and-Doors.md) appears. It opens the door between the Rec Room and the Courtyard.

**Without the scene there is no ghost, without the ghost there is no light, and without the light there is no key.** If the room
looks empty, Luigi has not been to the far end yet.

## The scene

The opening is the mouth of a stone lion. On the other side is the Secret Altar, a room Luigi can only enter near the end of the game.

| After | What happens |
|---|---|
| 0 seconds | seen from the Altar: Luigi crawls into the lion's mouth and holds on to its teeth |
| 9 seconds | the view turns through the room, with its blue flames, to the painting |
| 14 seconds | Mario calls "Get me outta heeeeere!" and moves in his picture |
| 19 seconds | back to Luigi, who rubs his eyes |
| 21 seconds | all he can say is "......!" |
| 24 seconds | it is over, and Luigi stands in front of the opening again |

**King Boo is there too.** Look at the left flame while the view moves to the painting: his crown and a pale shape show behind it. The room's
list puts him right in front of the picture, where he stays until the [last fight](The-Last-Fight.md) is over.

## The second time

If Luigi leaves and comes back to the opening, he looks through again. This time it takes 13 seconds and has its own
music. Mario says nothing.

## What it changes elsewhere

The Toad in the Courtyard only cries about the well at first. After the scene he asks "You saw him, didn't you?" and tells Luigi about
[Mario's lost things](Marios-Lost-Things.md). Only then can he [save the game](Toad-and-Saving.md).

## What was tested

In an emulator, with the USA version. Our program put Luigi in the room and in front of the opening. The scene then started and
ran without any button. We watched it from pictures taken every 1.5 seconds.

- **Before the scene:** we stood in the middle of the room for 4 seconds. No ghost came. Two games.
- **After it:** the Ceiling Surprise was there both times. Our program then took it away instead of catching it. Within a third of a second the
  light was on and the key was there, in the middle of the room.
- **The second visit** took 13 seconds, against 24 for the first. Two games.

**Where this comes from:** `event46` (its music is `Demo_Lion1_1.com` and `Demo_Lion2.com`), `CondStartFromScript_ExecState`, which calls the
ghost once the scene has set flag 91, the lists `observerinfo`, `enemyinfo` and `keyinfo` of room 69 and `characterinfo` of room 70 in `Map/map2.szp`, and `event04` for
Toad. The function names are ours.
