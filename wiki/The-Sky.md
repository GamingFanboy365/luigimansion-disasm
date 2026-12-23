# The sky

Behind the windows of the mansion there is a real sky with a moon and drifting clouds. The game has three skies.

| Sky | File | Where |
|---|---|---|
| **Night**: blue clouds, the moon, a dark sea below | `vrball_M` | the mansion |
| **Purple**: dark, with glowing purple and blue wisps | `vrball_B` | the [fights](Boss-Fights.md) with Chauncey, Bogmire and Boolossus |
| **Fire**: flames all around the horizon, red below | `vrKoopa` | the fight with Bowser |

## It moves with you

A sky is a big picture wrapped around the camera. In every frame the game puts its centre exactly where the camera is. So you can never get
closer to the moon, no matter how far you walk.

- **Never in mirrors.** While the game draws the picture for a [mirror](Mirrors.md), it leaves the sky out.
- **The night drifts slowly.** Its clouds need 3,000 frames for one round, about 100 seconds. The purple and the fiery sky move a hundred times
  faster, in loops of 2 to 12 seconds.
- **The clouds wait for you.** The night only moves on when it is drawn. While you are in a room without it, it stands still.

## Rooms that show it

In the mansion every room has a switch for the sky. It is on in only 15 of 72:

- **Rooms:** Kitchen, Boneyard, Graveyard, Rec Room, Courtyard, Master Bedroom, Telephone Room, Balcony
- **Halls and stairs:** 7, 37, 49, 51, 54, 58 and 60

Everywhere else the game saves the work. [Lightning](Lightning-Breath-and-Scares.md#lightning) has a switch of its own: it can flash in
16 rooms that don't show the sky.

The moon you shoot at in the [Observatory](Marios-Lost-Things.md) has nothing to do with this one. That room doesn't use the sky.

## What was checked

This page is read from the files and the code of the USA version. We drew the three skies with our own tools, but didn't measure them in the
running game.

**Where this comes from:** `SkyBox_DescByMap` (`80300C7C`), `SkyBox_Load` (`8002F4DC`), `SkyBox_Draw` (`8002FA34`), `SkyBox_RoomVRbox`
(`804D839C`), the columns `VRbox` and `Thunder` of the mansion's `roominfo`, and the files in `Iwamoto/`.
