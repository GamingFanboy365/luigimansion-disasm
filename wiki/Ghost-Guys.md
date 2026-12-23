# Ghost Guys

Ghost Guys wear a mask and carry a spear. They come in eight colours, and the colour tells you what they will do.

| Colour | Name in the files | Attack |
|---|---|---|
| Red | `heypo1` | a stab straight ahead |
| Green | `heypo2` | swings the spear all around himself |
| White and brown, orange and yellow, pink and purple | `heypo3` to `heypo8` | dance in pairs, and swing like the green one |

All have 20 HP. How to beat the mask and catch them is under [ordinary ghosts](Ordinary-Ghosts.md#light-first-then-the-vacuum).

## Where the colours are

| Place | Normal | Blackout |
|---|---|---|
| Astral Hall | one red, then one green, then one of each | 3 red, 3 green |
| The Artist's Studio | 3 red | - |
| Ball Room | the three pairs | 3 red, 2 green |
| The Twins' Room | - | 2 red |
| Roof (place 60) | the three pairs | - |

## The mask

- **It has no HP, only a counter.** It shakes while the vacuum pulls on it, and gives way after 20 frames. If you let go for a moment, the counter
  starts again from zero.
- **It can only fall while he walks, dances or attacks.** If the 20 frames end while he is startled after a miss, the mask keeps shaking and drops
  when he starts to walk again.
- **It drops to the floor** and fades about a second after it lands. It can also go into the vacuum.
- **Without his mask he can't attack.** He stands there startled for 72 frames (2.4 seconds), and then he vanishes. That is your time for the light.
- **He comes back with a new mask,** each time.

The mask stops the light, but not [fire, water and ice](Fire-Water-and-Ice.md). Each hit shocks him for 50 frames and takes about 5 of his 20 HP, mask
or no mask.

## How he attacks

1. **He aims once.** He notes where Luigi is standing and walks to that spot, at about 10 units a frame. Luigi runs almost twice as fast.
2. **He doesn't correct his path.** If he isn't close enough after 120 frames (4 seconds), he stops for 10 frames and aims again.
3. **He strikes as soon as Luigi is within 200 units,** in the direction he last aimed. He doesn't turn during the attack.

| | Red | Green and dancers |
|---|---|---|
| Whole attack | 49 frames | 54 frames |
| The spear can hit | frames 24 to 39 | frames 23 to 41 |
| How far away Luigi can be hit | about 220 units, in front only | about 265 units, on every side |
| What helps | a step to the side | a step back, not to the side |

The green one turns the spear about one and three quarter times in those 19 frames. So you have about 0.8 seconds after he stops. Against a green one,
use them to get away from him, not around him.

**He never laughs.** Other ghosts [laugh after a hit](How-Ghosts-Attack.md#before-and-after). He has no movement for it, so the game skips it and he
attacks again at once. After a miss he is startled for 24 frames. He never gives up either.

## The dance

The dancers don't care about Luigi. Each pair follows its own line on the floor of the Ball Room.

- **They circle a point between them,** 100 units from it and on opposite sides, once every 64 frames (2.1 seconds). The point itself wanders along
  the line.
- **Every 100 frames they stop** and face each other. One swings the spear, and the other flinches. That takes 54 frames.
- **Then they swap.** They circle the other way, and next time the other one swings. White, orange and pink go first.
- **At the end of the line they turn back.** The line in the Ball Room has three legs, so the dance goes there and back until someone stops it.

The swing is the green one's attack. It isn't aimed at Luigi, but it hurts him just the same if he is close.

**They don't listen to the music.** The dance counts its own frames: the step takes 20 frames, so five steps fit between two stops. The [turning
floor](Things-That-Spin-and-Swing.md#the-ballroom-floor) has nothing to do with it. It stands still until the Whirlindas dance.

## What ends the dance

One of these is enough, and it ends the dance **for both** partners:

- one of them loses his mask, or is caught;
- one of them touches Luigi;
- fire, water or ice hits one of them.

From then on a partner who still has his mask walks to Luigi and attacks like a green Ghost Guy. The other two pairs go on dancing. So pull off one
mask, and expect the partner. All six must be caught before [the Floating Whirlindas](The-Floating-Whirlindas.md) come.

## What was tested

In an emulator, with the USA version, in the Ball Room:

- **The dance:** the pairs circled for 101 frames and stopped for 54, again and again. The one who swung changed every time.
- **The end of the dance:** when Luigi touched one of the orange and yellow pair, both went for him. The other two pairs danced on.
- **The swing:** we moved Luigi to a chosen side during the attack. At 200 units he was hit on every side we tried, at 260 in front as well. At 300 he was not. The hits
  came between frames 25 and 33. He never turned during an attack.
- **No laugh:** after a hit he attacked again two frames later.
- **The green one, in the blackout:** he swung too, and hit a Luigi who stood at his side, at frame 28.

With the mask on the light does nothing, and with the mask off it stuns him: that was [tried for another
page](Ordinary-Ghosts.md#light-first-then-the-vacuum). The rest is read from the code, for example everything about the red one.

**Where this comes from:** the mask is `EnHeyMask`, with `EnHeyMask_ExecShake_S02` (`0x800C5FC4`), `EnHeyMask_ExecWait_S04` (`0x800C60B0`) and
`enheymask.prm`. The attack is `EnAtkSpearBase`, with `EnAtkSpearBase_ExecWait_S01` (`0x800E131C`), `EnAtkSpearBase_ExecAttack` (`0x800E1584`),
`EnAtkSpearBase_HitCylinder` (`0x8020C8E0`), `enatkspear.prm` and `enatkspear2.prm`. The dance is `EnAtkSpearDance_UpdateOrbit` (`0x800E26E0`),
`EnAtkSpearDance_ReverseOrbit` (`0x800E257C`), `EnHeypo_IsPairDanceBroken` (`0x800CA710`) and `enatkspeardance.prm`. The reach was worked out from the
animations `attack1` and `attack2` in `model/heypo.szp`, the spear `heylance` and Luigi's own width; the lines are `heypo_10_1` to `heypo_10_3`. The
function names are ours. In the game's files they are `heypo`, `heymask` and `heylance`.

See also: [how ghosts attack](How-Ghosts-Attack.md), [the Artist's Studio](The-Artists-Studio.md), [ghosts in the blackout](Blackout-Ghosts.md).
