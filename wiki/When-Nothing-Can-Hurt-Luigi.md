# When nothing can hurt Luigi

After a hit Luigi blinks, and for a moment nothing can touch him. There are a few other such moments, and one ghost that does not care.

## After a hit

- **2.5 seconds** after a flinch or a step back, **4 seconds** after everything stronger, and also after fire, water and ice.
  The kinds are on [When Luigi is hit](When-Luigi-Is-Hit.md).
- **It works against everything.** While he was safe, Luigi refused a plain hit, a strong hit, fire, water, ice and a ghost that wanted to
  jump on his back.
- **It works against everyone.** It does not matter who hit him first; see [several ghosts at once](Several-Ghosts-at-Once.md).

## Watch the blinking

**The clock only runs while you control Luigi.** While he flies through the air, or is dragged around by a ghost on his vacuum, it
stands still. He blinks exactly while it runs: every second frame he is half see-through.

So a blinking Luigi is using up his safe time. A Luigi who is not blinking yet, but still getting up, has all of it left.

These do not stop the clock: running, using the vacuum, holding the trigger for fire, water or ice, switching off the light, and
pressing Y for the Game Boy Horror. Burning does stop it, see [Burning, soaked, frozen](Burning-Soaked-Frozen.md).

## The ghost that does not care

**The white Grabbing Ghost can jump on Luigi even while he is safe.** The others must land a hit first, so they fail. The white
one skips that step. It costs no HP, but he still has to [shake it off](How-Ghosts-Attack.md#being-grabbed).

## Other safe moments

| When | How we know |
|---|---|
| While a caught ghost is sucked in, about 1.4 seconds | tested |
| While he looks at something through the Game Boy Horror | read in the code |
| On the [trip through a mirror](Game-Boy-Horror.md#going-home-through-a-mirror) (in Japan it does cost HP) | read in the code |
| While he goes through a door. A [fake door](Fake-Doors.md) hits him anyway | the fake door is tested, the rest read |
| While he holds up something he has found | read in the code |

Pulling on a ghost is **not** a safe moment. We hit Luigi again and again while he held Lydia, and every hit counted until her HP
were gone.

## What was tested

In an emulator, with the USA version. Our program sent seven attacks twice (two hits, the three elements, two grabs), once with the clock at 0 and once with it at 3 seconds:
the first time all of them worked, the second time only the special grab did. Then it set the clock and watched it for 40 frames in each of
the situations above.

The grab was sent by our program in the same form the white ghost uses. We did not wait for a real white ghost to do it.

**Where this comes from:** `Player_ApplyHitDamage` (`0x800B9124`), `Player_UpdateBlinkTimer` (`0x800B4EA0`), `Player_HandleMessage`
(`0x800AEEA8`), `Player_InvincibleFrames` (`0x804D2C04`), `Player_StrongHitInvincibleFrames` (`0x804D2C08`) and
`EnAtkToritsuki_TopooTypes` (`0x8020C860`, the three ghosts that need a hit; the white one is not in it).
