# Mirrors

There are 18 working mirrors in the mansion. To show one, the game draws the room a second time, from behind the glass, and
puts that picture on the mirror.

## Where they are

| Mirror | Rooms |
|---|---|
| always working | Foyer, Mirror Room, Billiards Room, Storage Room, both Washrooms, both Bathrooms, Rec Room, Guest Room, Master Bedroom, Sealed Room, Wardrobe Room, Armory, Secret Altar |
| only when Luigi looks through the [Game Boy Horror](Game-Boy-Horror.md) | Hidden Room, Safari Room, Breaker Room |

The last three hang on the wall behind the camera. You can never see them in the normal view, so the game saves itself the work.

**The Twins' Room has a mirror that is not one.** It is in the list of furniture as a mirror, but nothing is reflected in it.

## The trip home

Search a mirror with the Game Boy Horror and Luigi is taken to the Foyer. This works with all of them except two:

- **The Mirror Room.** Its mirror reflects, but it is not in the furniture list as something to search. So there is no
  quick way out of that locked room.
- **The Twins' Room.** It is the other way round: it can be searched, but the trip needs a real mirror.

**Three mirrors are under a cloth**, in the Foyer, the Sealed Room and the Armory. While the [cloth](Tablecloths-and-Sheets.md) is on, searching
them does nothing. Pull it off first.

Stand close. The search does not reach far: two mirrors that did not react from about 200 units away did so from 130. How long the
trip takes and what stops it is on the [Game Boy Horror](Game-Boy-Horror.md#going-home-through-a-mirror) page.

## Ghosts that only the mirror shows

The [Mirror Ghosts](Ordinary-Ghosts.md) are not see-through. They carry a mark that says "only draw me in mirrors". The normal picture leaves
them out, the picture in the mirror does not. Once the [flashlight](Flashlight.md) hits one, or fire, water or ice, the mark is taken off
and it can be seen in the room as well. When it recovers, the mark is put back. So look in the mirror to find out where to
point the light.

Luigi gets the same mark. When you look through the Game Boy Horror you see with his eyes, so he must not be in his own way. But he does
appear in a mirror.

## What a mirror leaves out

The second drawing is simpler. It has the room, the solid furniture, the characters and the coins. It does not have see-through furniture or walls.
And only one mirror works at a time, even if there are two nearby.

## What was tested

In an emulator, with the USA version. We stood in front of all 18 mirrors and checked in both views whether they were
working. We then searched them: 16 trips started, among them those from the Foyer and the Armory after we had pulled the cloth off. The
Mirror Room and The Twins' Room did nothing. In the Sealed Room our program did not get hold of the cloth, so that trip is only read from
the code. We saw the mark on the Mirror Ghosts, and saw it gone from one of them. What takes it off, Luigi's own mark and what the second
drawing leaves out are read from the code.

**Where this comes from:** `Mirror_CreateAll`, `Mirror_UpdateAll`, `Mirror_UpdateReflectedCamera`, `Mirror_CopyTexture` (`0x80025C98`),
`GameWorld_BeginMirrorView` (`0x800116CC`), `MainGame_DrawNormal`, `Character_DrawAll` (`0x80060E70`), `Player_UpdateLate`,
`EnTopoo2_StartSubAAndUnhide` (`0x800D3D90`), `EnTopoo2_HideOnSubAEnd100` (`0x800D3DD8`), `FurnCtrl_HasNoExamineEvent` (`0x8007BBF4`),
`Player_UpdateExamine` (`0x800B2DE8`) and the 18 entries with `move` 22 in `furnitureinfo`, `Map/map2.szp`.
