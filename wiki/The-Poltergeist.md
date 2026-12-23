# The poltergeist

In five rooms, pans, plates, books, jars and clown dolls fly at Luigi. They have no life of their own. Behind each of these rooms is
one invisible poltergeist that throws them. You can't see it, hit it or catch it.

| Room | What it throws |
|---|---|
| Kitchen | 2 frying pans, 3 pots |
| Tea Room | 4 plates |
| Guest Room | 4 clown dolls, 2 of them only later in the game |
| Study | 1 book |
| Ceramics Studio | 5 jars |

In the [blackout](Areas-and-Blackout.md#the-blackout) only the Kitchen and the Guest Room have one. The Guest Room then has 2 dolls.

## How it throws

1. It waits 2 seconds.
2. It picks one of its things at random and prefers one that is on the screen.
3. All its things rattle. After 2 seconds the chosen one takes off toward Luigi.
4. When that one has hit something, everything starts again.

So never more than one thing is in the air. In our test, Luigi stood still in the Kitchen and was hit about every 5 seconds, always for 5 HP. In the Tea
Room he stood in the middle, far from the plates on both sides. There, about 30 plates in a row did no damage.

## It never runs out

**A thing that hits Luigi or a wall is not broken.** It is back in its place for the next round. The only book of the Study
hit Luigi again and again for as long as we watched, more than 20 times.

**Sucking it up helps, for now.** The vacuum needs only a moment: once a thing came close, it was gone within a few frames. Four of the Kitchen's five were
gone after 25 seconds, and Luigi wasn't hit once. When nothing is left, the poltergeist stops.

**But then it all comes back.** Leave the room and return, and even the things you sucked up are there again. The same happens when the light goes on and off again.

**Only light stops it for good.** As soon as the room is lit, the poltergeist stops. A thing in the air vanishes. So
[clear the room](Lighting-Rooms.md), and the pans stay on the wall.

## What was tested

In an emulator, with the USA version, in the Kitchen, the Tea Room and the Study: standing still, vacuuming, leaving and coming back,
and the light. We put Luigi in the room and aimed the vacuum for him. We also switched the light with a small program of ours.

Only read from the code: the choice of things on the screen, the thing that vanishes in mid-air, and the other two rooms.

**Where this comes from:** `AEnPoltergeist_ExecWaitRoomVisible` (`8010F4A8`), `AEnPoltergeist_ExecLaunchRandomBeam` (`8010F768`),
`AEnPoltergeist_ExecState` (`8010F290`), which looks at the light, `AEnPoltergeist_ReloadBeams` (`8010FBB0`), `AEnBeam2_ExecState`, and `enemyinfo` and
`teidenenemyinfo` in `Map/map2.szp`. In the files the poltergeist is called `polter1`.
