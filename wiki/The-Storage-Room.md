# The Storage Room

Two hidden buttons, a wall that rolls away, and the moment that changes the whole game: here Luigi lets the Boos out.

## What to do

1. Catch the [ghosts](Lighting-Rooms.md) so that the light goes on. **In the dark the first button does nothing.**
2. Look into the mirror. The button is on the wall right across from it, behind Luigi's back. Walk up to it and press A.
3. The left wall rolls aside. Behind it are a hatch in the floor and a poster of a barred window with the word "DANGER!".
4. Pull the poster off with the vacuum. **While it hangs there, A does nothing either.**
5. Press A at the button under the poster. The hatch opens.

Between the first press and the open wall Luigi has to wait 14 seconds. The wall stays open when he leaves the room and comes back, and the
scene plays only once.

## The escape

| After | What happens |
|---|---|
| 1 second | the four flaps of the hatch swing up and light pours out |
| 6 seconds | the first Boos fly out, about 5 in each second |
| 7 seconds | "Who's there? Who dares disturb our sleep?" |
| 10 seconds | they have seen Luigi |
| 13 seconds | "We're gonna do to you what we did to your brother...only worse." |
| 16 seconds | they notice the Poltergust 3000 on his back, and King Boo comes up close |
| 19 seconds | "Everybody SCRAM!!" |
| 22 seconds | it is dark and quiet again |

Then the Professor calls. He tells Luigi who they were and brings him back to [the Lab](The-Lab.md#after-the-boos-escape), whether Luigi wants to
go or not.

## How many come out?

**Sixty small ones and King Boo.** The room's list says 60, and the game never shows more than ten small ones at once: a new one only comes when another
has left. Luigi has to find [35 in the mansion and 15 more](Boos.md) on the Balcony, so ten of them are never seen again.

King Boo is there from the start. He is a separate figure with his own path, and his crown shows even while the others fly around him.

## What it changes

- [Boos](Boos.md) now hide in the rooms. Before this scene there are none.
- The Boo radar works after the talk in the Lab.
- [Shivers](Shivers-Long-Walk.md) starts his walk, also after that talk.

## What was tested

In an emulator, with the USA version. Our program put Luigi into the room and switched on the light instead of catching the ghosts.

- **First button:** in two games with the light on, the first press opened the wall. In the dark, nine presses did nothing.
- **Second button:** three presses with the poster still up did nothing. In two games the poster came off in about two seconds of pulling, and then the first
  press opened the hatch.
- **Count:** the number of small Boos sent out was exactly 60 in two games, with never more than ten at a time.
- **After it:** we followed the scene to the Lab twice, up to the Professor's menu.
- **Once only:** in two games Luigi left after the wall had opened, once to the Foyer and once upstairs. The wall was still open, and no scene came.

**Where this comes from:** the lists of map 2 (`furnitureinfo` rows 284 and 294 are the buttons, 164 is the wall and 256 the hatch; `generatorinfo` row 37
sends the Boos), the scripts `event35` and `event69`, `Furniture_UpdateLitSearchSetsFlag` (`0x80032894`), `Furniture_UpdateOpenOnFlag`
(`0x800329F8`), `khGenDemoTelesa_ExecCheckMaxEnemy` (`0x80183984`) and `khGenDemoTelesa_ExecSpawnTelesa` (`0x80183A1C`). The story marks are 41 (first
button), 72 (second button) and 73 (Boos let out). The function names are ours.
