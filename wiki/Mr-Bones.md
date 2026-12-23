# Mr. Bones

Mr. Bones has no portrait, but he fights like nobody else among the [ordinary ghosts](Ordinary-Ghosts.md). He flies a fixed round, stops, throws a
bone, and never gives up. There are five of him in the house.

| Where | How many | Comes out when |
|---|---|---|
| Graveyard | 3, all at once | Luigi knocks on the tombstone in front of the big one |
| Telephone Room | 2, one each | Luigi knocks on the right old box |

As with all [ghosts in furniture](When-Ghosts-Come-Out.md#ghosts-in-furniture), it has to be dark.

## His round

Each Mr. Bones has **three points** of his own in the room, and only flies between them. He never picks one of the last two he was at, and with three points
that leaves only one. So he always goes round in the same order, and you can wait for him at the next point.

What he does at a point depends on the picture:

- **He is on screen:** he stops, turns to Luigi and throws.
- **He is not on screen:** he flies on without throwing.

**A Mr. Bones you can't see doesn't throw.** If only one of the three is in the picture, only that one is dangerous.

## The bone

| | |
|---|---|
| From stopping to letting go | 1.7 seconds |
| Flies at | 40 units per frame |
| Damage | 5 HP |
| He laughs after a hit | 1.1 seconds |
| He is startled after a miss | 2.1 seconds |

- **He aims at the last moment,** and the bone doesn't follow Luigi. Start to run just before he lets go, not when he stops.
- **Fire, water, ice and the vacuum disarm him.** If he has a bone in his hand, it just falls to the ground.
- Bumping into him costs 5 HP, too.
- **Turn it to your advantage:** after a miss he hangs still twice as long as after a hit. That is the best time for the light.

## Catching him

| HP | Stunned for | Pull |
|---|---|---|
| 30 | up to 2 seconds, depending on the [distance](Flashlight.md) | weak (0.3) |

The light works while he flies, while he laughs and while he is startled, as soon as he is at least faintly visible. Two seconds are far more than other ordinary ghosts give you.

He has no patience to lose: other ghosts vanish again if they find no chance to attack, but he stays. Only the light sends him away: once the stun is over he
vanishes, and about 2 seconds later he appears at one of his three points.

## The three in the Graveyard

They are the key to the [boss](Boss-Fights.md) there. Once **all three** are caught, the camera swings away for about 3 seconds.
Only after that does something happen at the big tombstone behind them. After that they are gone for good.

Three at once do [no more harm than one](Several-Ghosts-at-Once.md).

The small skeleton that [Spooky](Spooky-and-the-Bone.md) calls in the Boneyard is a relative with the same 30 HP. He is not one of the five.

## What was tested

In an emulator, in the Telephone Room, after a real knock on the box:

- **The round:** his points came in the same order every time, first, third, second, first and so on. The light didn't change that.
- **The throw:** 50 frames from stopping to letting go, each time.
- **The light:** it stunned him while he flew from one point to the next, and while he was aiming. Then he vanished, and was back about 65 frames later.

The five hiding places, the 21 bones in 88 seconds and the crowd of three were tried for other pages: [when ghosts come out](When-Ghosts-Come-Out.md#what-was-tested),
[how ghosts attack](How-Ghosts-Attack.md), [several ghosts at once](Several-Ghosts-at-Once.md). That he doesn't throw when he is off the screen is read from the code only.

**Where this comes from:** the attack class `AEnAtSkull` with `AEnAtSkull_EnterPickPathPoint`, `AEnAtSkull_ExecFlyToPathPoint`,
`AEnAtSkull_ExecUnit1ThrowBeam` and `AEnAtSkull_DropProjectile`; `AEnSkull_CanStartSubAWhenVisible` (`0x80109A4C`) for the light; the settings files
`skul.prm` and `bone1.prm`; the paths `skul_16_1`, `skul_16_2`, `skul_16_4`, `skul_50_1` and `skul_50_2` in `Map/map2.szp`; `Event/event65.szp`
for the scene in the Graveyard. The function names are ours. In the game's files he is `skul`.

See also: [how ghosts attack](How-Ghosts-Attack.md), [ordinary ghosts](Ordinary-Ghosts.md).
