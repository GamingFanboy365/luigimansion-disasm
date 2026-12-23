# Luigi's moves

What Luigi can do besides walking and vacuuming, and what he almost could do. The
developers' own names for his states are still in the game, and this page uses them.
Doors are on [keys and doors](Keys-and-Doors.md), and the vacuum has
[its own page](Vacuum-and-Damage.md). The two control settings are under [controls](Controls.md).

## How fast he is

| Situation | Speed |
|---|---|
| Running | 18, up to 20 when he is far from the camera |
| With the vacuum on | 17 |
| Crouching ([cut](#the-missing-crouch)) | 6 |
| Shrunk by a mushroom | 80% of the above |
| On fire, or held by something | half |

The numbers are units per frame, 30 frames a second. There is hardly any walking: a stick
pushed a little more than a quarter of the way is already enough for full speed. The
vacuum costs him almost nothing.

## Ladders

The mansion has four ladders. Luigi climbs all of them the same way.

| Ladder | Room | Height |
|---|---|---|
| Bunk bed | The Twins' Room | 262 |
| Well shaft | Bottom of the Well, up to the Courtyard | 675 |
| First ladder (x = -2400) | Roof | 417 |
| Second ladder (x = 2400) | Roof | 562 |

- **From the bottom,** face the ladder and press A. Pushing the stick does nothing.
- **From the top,** just walk over the edge and keep pushing. No button is needed.
- **On the ladder,** the stick moves him in steps of 37.5 units. At either end he gets
  off by himself.

A ladder is a short path in the map data marked as usable. The code calls the steps
`LadderCatch`, `LadderClimb`, `LadderDescend` and `LadderRelease`. Two of the
[test maps](Maps.md) (0 and 1) have ladders too.

## Looking around

When Luigi stands still for two seconds, or for ten once he carries the vacuum, he starts to
look around. [Other things can happen too](When-Luigi-Stands-Still.md). This is a state of
its own, `LookAround`.

It was also meant to be a move with its own button. The code for that still works, but
only while the vacuum is put away. No button is assigned to it.

## The missing crouch

The game contains a complete crouch, `Squat`, that no button starts. The button table
has an entry for it, set to 0, which means "none". With a button written into that entry
in an emulator, it works at once:

- Luigi crouches as long as the button is held and gets up when it is released.
- He can move while crouching, at about a third of his running speed.
- **He ducks under hits.** The same hit from a Boo cost 10 HP standing and nothing
  crouching. Some attacks are marked to hit him anyway.
- **He cannot be startled.** The [scare](Lightning-Breath-and-Scares.md#the-fright) that makes a standing Luigi jump does nothing.
- **He lets go of a ghost.** Crouching during a struggle ends it.

What is missing is the look. The game has names for 14 crouching poses, for turning,
walking and rolling, but none has an animation. Luigi just stands there as usual, only
slower. His list of animations does have three that seem to belong to crouching:
`COW1SQU`, `COW1WAIT` and `COW1MOVE`. The first one plays at the start of the
[blackout](Areas-and-Blackout.md).

### The roll

`SquatRoll` was a roll to the left or right. It should start when Luigi crouches and
pushes the stick sideways while a ghost pulls at him. That cannot happen any more:
crouching makes him let go before the roll is asked for. In 75 tries with a crouch
button it never started. Started directly, it runs for 16 frames, does not move him and
has no animation.

## Other leftovers

- **Four actions nobody asks for:** `Call`, `WeaponChange`, `Shot` and `Dash`. The
  code that would start them is there, but nothing uses it. Luigi
  [does call](Luigis-Voice.md), but as a movement of the upper body only, so that he can
  keep walking.
- **A ride:** `Ride` has a start, a loop and an end (`CART_ST`, `CART`, `CART_ED`), so
  Luigi once sat in some kind of cart. The switch for it is never set.

**Where this comes from:** `Player_GetMoveSpeed` (`0x800B9848`), `PlayerState_Request` (`0x80073D40`),
`PlayerRail_Update`, `PlayerInput_FillDefaultConfig` (`0x80081098`),
`Player_UpdateSquatTimer` (`0x800B4CA8`), `Player_UpdateLookAroundTimer`
(`0x800B4DE8`), `Player_ApplyHitDamage` (`0x800B9124`), `VacLink_DrainEnemyHp`
(`0x80081BCC`), the pose table `PlayerParams_luige` (`0x803527D4`), and the paths
`spline12`, `hasigo01`, `hasigo0` and `hasigo1` in `Map/map2.szp` (*hashigo* is Japanese
for ladder).

**What was tested** (USA version, in an emulator): running (17.9) and running with the
vacuum (16.8) in hallway 6, and how far the stick must go; climbing up all four ladders, and
down all but the second one on the Roof; and the crouch, its effects, the roll and the
look-around as described. The button entries were written directly into memory. The
button table and the crouch code are the same in the Japanese version. The four leftover
actions and the ride are read from the code.
