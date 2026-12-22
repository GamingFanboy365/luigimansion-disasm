# The camera

While you play, the camera in Luigi's Mansion never turns around. It always looks from the front of the house toward the back, as if
the front wall of each room had been taken off. It only slides along with Luigi, and it moves up and down a little. Only
[cutscenes](Cutscenes.md) and the first seconds of some boss fights show another side.

## Where it stands

| | |
|---|---|
| Distance behind Luigi | 1,420 units |
| Height above the floor of the room | 480 units |
| It looks at | Luigi's place, 200 units above the floor |
| Field of view | 26° up and down, so it is a long lens |

Three things hold it back:

- **The front wall.** When Luigi is less than 300 units from the front wall, the camera stops following him forward. He then
  comes closer to it.
- **The side walls.** The camera stays 410 units away from them, so near a wall Luigi moves toward the edge of the picture.
- **The floor of the room.** The height is counted from the floor. Only when Luigi stands more than 300 units above it does the camera
  look higher.

## Aiming up and down

The camera helps when you aim with the C-stick.

| Aim | Camera | Reacts after |
|---|---|---|
| nearly all the way up | goes down to about 240 units above the floor | 0 frames |
| in between | 480 units | 20 frames |
| nearly all the way down | rises to 1,030 units and looks down | 30 frames |

It stays there while Luigi goes on aiming that way. The view from above is switched off in the narrow hallways and in eight other
places: hallways 6, 15, 18, 19, 29, 31, 32 and 43.

## Narrow hallways

Eleven hallways run from the back of the house to the front: 7, 26, 44, 49, 51, 53, 54, 58, 62, 64 and 71. There the camera does
something else. It stays exactly in the middle of the hallway and does not follow Luigi to the side. It is also much lower, only 200
units above the floor, and a little farther back (1,528 units).

## Furniture in the way

A piece of furniture between Luigi and the camera turns see-through. This starts when it stands 140 units closer to the camera than
he does. There it drops to about 60 % at once, and from 200 units on it is as faint as it gets, about 40 %.

## Special views

Some moments have a view of their own. It ends when Luigi leaves the room, if nothing else ended it before.

| When | Behind Luigi | Above him | What it does |
|---|---|---|---|
| Mr. Luggs is disturbed at [dinner](Dinner-with-Mr-Luggs.md), a ghost of Neville's family gets up (`OKIRU`), or the swinging bag hits Biff Atlas | up to 1,420 | about 1,000 | looks at a point between Luigi and the ghost |
| Sir Weston wakes up | 1,400 | 1,060 | follows Luigi from high up |
| [the twins](Hide-and-Seek.md) begin to fight | 1,420 | 960 | the same, a little lower |
| a hanging piece of furniture is about to fall | 500 | 2,150 | looks down almost straight, like a map |
| the money is counted | | | goes to the character it is waiting for |

"A point between" is the middle between the two, but never more than 300 units from Luigi. So a ghost at the far end of a
room does not pull the camera away from him.

### Boss fights

Each of the four [bosses](Boss-Fights.md) has a different camera.

| Boss | How far back | What it does |
|---|---|---|
| Chauncey | twice the distance between Luigi and Chauncey, but at least about 1,650 | keeps both in the picture. The farther Luigi runs, the smaller everything gets |
| Bogmire | 3,000, and 1,650 above | looks down on the graveyard. It follows only about 60 % of Luigi's movement, so he moves toward the edge of the picture |
| Boolossus | 2,740, and 820 above | keeps its eye on the middle between Luigi and Boolossus, always from the same distance |
| Bowser | 2,230, and 230 above | the same from low down. Before the fight starts it shows Bowser from the side |

## What was tested

In an emulator, with the USA version. Our program put Luigi in more than 20 places and read where the camera was once it had stopped.

- The distance was 1,420 units (1,405 to 1,435 while still settling) wherever the front wall was far enough away. Close to a front wall
  it was between 1,215 and 1,315, as the rule says.
- Seven of the eleven narrow hallways were tried: 7, 44, 49, 54, 62, 64 and 71. All behaved as described.
- With the stick down the camera began to rise after 36 frames and was at the top after 114. In hallway 29 it did not rise.
- The furniture rule was tried by asking the game's own routine about ten distances.
- **Mr. Luggs:** we let him be disturbed in the usual way. The camera rose and looked at the exact middle between him and Luigi.
- **The other special views:** we switched them on with the game's own routine in a hallway, with Luigi standing still. For the
  views that look at a ghost we chose points 400 and 900 units away. The view for the money count was not tried.
- **Bosses:** we watched the camera for 30 seconds of each fight while Luigi hardly fought back. Later parts of the fights
  can look different.
- A special view did end when Luigi was put in another room.

**Japanese version:** it does not end a special view when Luigi changes rooms. That check was added for the USA version. In
Japan a view lasts until the ghost, the scene or the boss that started it switches it off.

**Where this comes from:** `PlayerCam_UpdateFollow` (`0x8002134C`), `PlayerCam_CalcEyePos` (`0x80020E8C`),
`PlayerCam_CalcLookAtPos` (`0x80020FAC`), `PlayerCam_SelectParamSetForPlayer` (`0x80021268`) with the table at `0x802FFC48`,
`PlayerCam_UpdateRoomCentredView` (`0x800210E4`), `PlayerCam_UpdateBySpecialMode` (`0x80021738`) and
`Furniture_CalcAlphaInFrontOfPlayer` (`0x8003217C`). Which hallways are narrow is a mark on each room, read from the running game.
