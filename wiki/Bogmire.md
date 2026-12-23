# Bogmire

Bogmire, the second boss, never hurts Luigi himself, and neither does his lightning. Only his shadows do, and they are also the only weapon against him. The
short version is under [boss fights](Boss-Fights.md#bogmire). He waits in the Graveyard, after the three [Mr. Bones](Mr-Bones.md) there.

## One round

| Step | How long |
|---|---|
| He is invisible | 1 second |
| He appears, and lightning runs from him to another place | 1 second |
| A shadow stands where it struck, and he stays visible | 6.7 seconds |
| He fades | half a second |

**Only in the third step does a ball hit him.** During the lightning you see him already, but a ball flies right through.

## Where he appears

The arena is round, 3,000 units across, with nothing to hide behind. There are 32 places for him and 32 others for the shadows. The game picks them at random.

- **The first time is always the same:** he stands at the back, and a big shadow appears 500 units in front of the middle.
- **He avoids Luigi, but too early.** A place closer than 300 units to Luigi is skipped. The game checks that one round ahead, though, with the place where
  you stood then. So he or a shadow can still appear right beside you. Keep moving.

## The shadows

| | Small | Big |
|---|---|---|
| When | less than 1,800 units from him | farther away, and the first one |
| How often | about two of three | about one of three |
| Top speed | 8 | 4 |
| Touches Luigi within | 90 units | 130 units |
| Vacuum it for | 1 second | 2 seconds |
| The ball lasts | 10 seconds | 20 seconds |

- **As long as he is visible, the new shadow stands still.** That is the best time to take it. But touching it already costs 10 HP.
- Then it hunts Luigi, but **it looks for him only every 2 seconds** and goes straight in between. [Luigi runs at 18](Luigis-Moves.md#how-fast-he-is), so a
  turn to the side is enough.
- When there are seven already, the oldest one goes first.

## Making a ball

1. Keep the vacuum on the shadow. A gap of up to 5 frames doesn't matter; a longer one starts the count again.
2. It shrinks for almost a second and flies to the nozzle. **Don't let go of the button before it sticks,** or it is lost.
3. Let go to shoot. The ball flies straight at 30 units per frame, so it needs over a second for 1,000 units. A wall or the ground destroys it.

It must pass within 100 units of him. Chauncey's ball was three times as fast, so go closer this time.

**A big ball lasts for two appearances.** If he fades before you can shoot, keep it and wait for the next time.

If you already have a ball and vacuum another shadow to the end, that shadow simply vanishes. It is a safe way to get rid of one.

## Catching him

The ball holds him for up to 13 seconds. Leave the flashlight off: a third of a second of light sets him free.

| His HP | How long you can pull |
|---|---|
| 75 or more | as long as you hold him |
| below 75 | 6.7 seconds, then he breaks free |

- **He warns you.** For the last 2 seconds he struggles in a different way.
- **The other shadows go on hunting while you pull,** and [a hit frees him](Several-Ghosts-at-Once.md#one-hit-frees-them-all). Clear them away before you shoot.
- With a steady pull you need four openings, by our sums: 100 HP, then about 55, 31 and 7. In the [Hidden Mansion](Hidden-Mansion.md) three can be enough.
- [Letting go on purpose](Vacuum-and-Damage.md#letting-go-on-purpose) gets more out of the short time, so it is worth more here than elsewhere.

## When he gets away

It makes no difference whether his time was up or he slipped off the vacuum:

1. All shadows vanish at once.
2. Five lightning strikes follow, not quite a second apart.
3. Each leaves a shadow, and **these don't wait. They hunt at once.**

Then the normal round begins again. If the trap just runs out, or your light ends it, there are no five strikes.

## Left over

The arena still has a path with only two points: the very two of his first appearance. It looks like an early test.

## What was tested

In an emulator, with the USA version:

- **The first places** were as described: he at the back, a big shadow 500 units in front of the middle.
- **The shadows** changed direction every 60 frames, more than twenty times in a row, while Luigi ran in circles. The top speeds were 4 and 8.
- **The 6.7 seconds:** in a fight that our test program played, one long pull took him from 100 HP to under 40. He broke free about 205 frames after he fell
  below 75, and struggled differently for the last 65 of them.
- **Then five strikes** followed, 25 frames apart.
- A whole fight with four openings was played for [boss fights](Boss-Fights.md).

The rest is read from the code, for example that a ball passes through him during the lightning.

**Where this comes from:** `AIFire_ExecWaitPlayerInRoom` (`0x8006CC98`), `AIFire_WarpToPathPoint` (`0x8006D31C`), `AIFire_PickThunderPoint`
(`0x8006C6EC`), `AIFire_SpawnBShadow` (`0x8006D4B8`), `AIFire_CheckShadowBallHit` (`0x8006D004`), `AIFire_ExecMogakuA` (`0x8006D794`) and
`AIFire_ExecThunderShadows` (`0x8006D9A8`) for him; `AIShadow_ExecFuyu` (`0x8006E47C`), `AIShadow_ExecBall` (`0x8006EA10`) and `AIShadow_ExecBallgun`
(`0x8006EDA0`) for the shadows; `bfire.prm`; the paths `bfire0` and `bfire1` and the walls of map 13. The function names are ours. In the game's files he
is `bfire` and the shadows are `bshadow`.

See also: [boss fights](Boss-Fights.md), [the camera](The-Camera.md#boss-fights), [Chauncey](Chauncey.md).
