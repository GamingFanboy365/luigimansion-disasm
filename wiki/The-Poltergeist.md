# The poltergeist

In five rooms, pans, plates, a book, jars and clown dolls fly at Luigi. They have no life of their own. In each of these rooms,
one invisible poltergeist throws them. You can't see it, hit it or catch it.

| Room | What it throws | When it comes |
|---|---|---|
| Kitchen | 2 frying pans, 3 pots | always there |
| Tea Room | 4 plates | always there |
| Study | 1 book | always there |
| Guest Room | 2 clown dolls | when Luigi has splashed Sue Pea for the third time |
| Ceramics Studio | 5 jars | when Luigi has won [Jarvis's game](Jarviss-Jars.md) |

Until then, the dolls and the jars just stand there. So in these two rooms the poltergeist helps a
[portrait ghost](Catching-Portrait-Ghosts.md) in the fight. The two dolls first stand on the ceiling, like everything else in the Guest Room, and later the right way up.

In the [blackout](Areas-and-Blackout.md#the-blackout) only the Kitchen and the Guest Room have one. In the Guest Room it then comes as soon as Luigi walks in.

## How it throws

1. It waits 2 seconds.
2. It picks one of its things at random and prefers one that is on the screen.
3. All its things rattle. After 2 seconds the chosen one takes off toward Luigi.
4. When that one has hit something, everything starts again.

So never more than one thing is in the air. In our test, Luigi stood still in the Kitchen and was hit about every 5 seconds, always for 5 HP. In the Tea
Room he stood in the middle, far from the plates on both sides. There, about 30 plates in a row did no damage.

The dolls hit him every time, also about every 5 seconds. The jars have the longest way to fly, up to 1,100 units. Of 28 jars, 7 hit.

## It never runs out

**A thing that hits Luigi or a wall is not broken.** It is back in its place for the next round. The only book of the Study
hit Luigi again and again for as long as we watched, more than 20 times.

**Sucking it up helps, for now.** The vacuum needs only a moment: once a thing came close, it was gone within a few frames. Four of the Kitchen's five were
gone after 25 seconds, and Luigi wasn't hit once. Both dolls were gone after 11 seconds. When nothing is left, the poltergeist stops.

**For the jars, go close to the shelves.** From the middle of the room we didn't get a single one, though none hit Luigi either while the
vacuum was running. From 600 units away he had all five in 46 seconds, and was hit twice.

**But then it all comes back.** Leave the room and return, and even the things you sucked up are there again. The same happens when the light goes on and off again.

**Only light stops it for good.** As soon as the room is lit, the poltergeist stops. A thing in the air vanishes. So
[clear the room](Lighting-Rooms.md), and the pans stay on the wall.

## What was tested

In an emulator, with the USA version: standing still in all five rooms, vacuuming in the Kitchen, the Guest Room and the Ceramics Studio,
leaving and coming back, and the light. We put Luigi in the room and aimed the vacuum for him. We also switched the light with a small program
of ours. In the Guest Room and the Ceramics Studio we did not fight the ghosts, but switched on what calls the poltergeist.

Only read from the code: the choice of things on the screen, the thing that vanishes in mid-air, what calls the poltergeist in the last two rooms, and
the blackout.

**Where this comes from:** `AEnPoltergeist_ExecWaitRoomVisible` (`8010F4A8`), `AEnPoltergeist_ExecLaunchRandomBeam` (`8010F768`),
`AEnPoltergeist_ExecState` (`8010F290`), which looks at the light, `AEnPoltergeist_ReloadBeams` (`8010FBB0`), `AEnBeam2_ExecState`, and `enemyinfo` and
`teidenenemyinfo` in `Map/map2.szp`. The late arrival: `observerinfo` and `teidenobserverinfo`, `CondStartFromScript_ExecState` (`800DCE1C`), which
waits for script flag 91, `AIGirl_ExecNormal`, and `event33`. In the files the poltergeist is called `polter1`.
