# Names on the screen

When Luigi enters a room, its name fades in for a few seconds. When he changes floors, the floor's name does the same.

## Room names

| | Lit room | Dark room |
|---|---|---|
| Wait before the name | 1 second | over 4 seconds |
| Fade in | 1.7 seconds | the same |
| Stay | 2 seconds | the same |
| Fade out | 1.7 seconds | the same |

- **Dark rooms keep their name back.** The wait is four times as long, and the name is a touch darker.
- **Hallways have no name.** Neither do the other places without a room of their own, such as stairs.
- **Hurry through and you miss it.** If Luigi leaves during the wait, the name never appears. If it is already fading in, it fades out again.
- **Two pairs share a picture:** the two Washrooms and the two Bathrooms.

## Floor names

There are five: 1F, 2F, 3F, the roof and the basement. The game goes by height: each floor is 550 units above the last.

- The name appears **at once**, without a wait, in lit and dark rooms alike.
- It only changes when Luigi **stands level on the new floor**. On the stairs nothing happens.
- After climbing to a new floor and entering a room, the floor's name therefore comes first and the room's name later.

## When no name shows

- While a message is open. The clock stops too, and goes on afterwards.
- While Luigi looks through the [Game Boy Horror](Game-Boy-Horror.md) or a menu is open.

The [map](Maps.md) shows the names as well. For the Lab, the Gallery and the Training Room it has names of their own.

Two more room names are on the disc but [never used](Unused-Content.md).

## What was tested

In an emulator, with the USA version. Our program moved Luigi between seven rooms and hallways and read each step frame by frame: the wait was 128
frames in a dark room and 32 in a lit one, the fades 51 frames each, and the name stayed for 61. We switched on the light in the Foyer for this.
Because Luigi was moved directly, the rule for stairs and the pause during messages are only read from the code.

**Where this comes from:** `HudRoomName_Update` (`0x800450B0`), `HudRoomName_Draw` (`0x80045BDC`), `HudRoomName_DrawOnMap` (`0x800458D0`),
`HudRoomName_RoomTexPaths` (`0x80305F20`), and the pictures in `kawano/roomname`.
