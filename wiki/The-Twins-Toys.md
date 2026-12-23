# The twins' toys

After their game of [hide-and-seek](Hide-and-Seek.md), Henry and Orville fight from two toys: a car and a plane. This
page is about what the toys do. How to pull them off is on the hide-and-seek page.

## The car

It repeats two moves for the whole fight:

1. **Straight ahead** for 30 frames (1 second).
2. **Turning toward Luigi** for 40 frames (1.3 seconds). It keeps driving, but it can only turn about 4 degrees per frame.

So it can turn almost all the way around in one go, but not on the spot. Its top speed is 10 units per frame. **Bumping into Luigi costs 10 HP.**

## The plane

It flies in circles.

- **The circle follows Luigi, but slowly.** Its middle moves at most 4 units per frame. The circle is 350 units wide from the middle to
  the edge, and the plane flies it at 16 units per frame.
- **It stays away from the walls.** The middle of the circle never comes closer than 450 units to a wall.
- **Then it swoops.** After at least 100 frames of circling, the plane tilts and dives for 24 frames. The circle becomes smaller, and it comes down lower.
- **It drops a bomb** at the end of the dive, then flies the circle the other way around.

In our tests a bomb came every 162 frames, which is 5.4 seconds, as steadily as a clock. It is the [small kind](Items-and-Hazards.md#bombs): 5 HP, and it explodes after 2 seconds.
The plane itself can hit Luigi too while it swoops. That costs 10 HP, twice as much as its bomb.

## Where to stand

We let the toys attack a Luigi who did nothing at all:

| Luigi stood | Time | Bombs dropped | Hit by a bomb | Hit by a toy |
|---|---|---|---|---|
| in the middle of the room | about 3 minutes | 32 | 0 | 16 times: 13 by the car, 3 by the plane |
| in a corner | about 3 minutes | 31 | 0 | 4 times |
| near a wall (two fights) | about 3 minutes each | 34 each | 0 | 2 times each |

**The bombs are the least of your worries.** They fall below the plane, and the plane circles around Luigi. Every one of the 131 bombs was dropped
370 units or more away from him. You have to walk into one to be hurt.

**The middle is the worst place.** The car gets there from every side, and the plane's circle fits around you.

**So watch the car.** It did most of the damage. That is also a good reason to catch its driver first.

## What was tested

In an emulator, with the USA version. A small program of ours put Luigi in the room, opened the two right boxes and filled up his HP when it got low. Then the
twins fought four times against a Luigi who stood still, and we wrote down every bomb and every loss of HP. We told the car from the plane by which one was closer
at that moment. The speeds, turns and distances are read from the code.

**Where this comes from:** `AEnAtCar_ExecDriveStraight`, `AEnAtCar_ExecTurnToPlayer`, `AEnAtPlane_ExecChasePlayer`, `AEnAtPlane_ExecBombRun`,
`AEnAtPlane_EnterDropBomb` and the numbers next to them, such as `AEnAtCar_DriveStraightFrames` (`804D45F4`) and `AEnAtPlane_FlySpeed` (`804D469C`). In
the game's files the toys are called `car` and `plane`, and the bomb `itemboms`.
