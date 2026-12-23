# Melody's sheet music

Once Luigi has passed [her quiz](Melodys-Quiz.md), Melody Pianissima fights. She stays at her piano the whole time. Six sheets of music do
the work for her, and touching her costs nothing.

## The six sheets

The sheets fly around Luigi, not around her. Wherever he goes, the ring goes with him.

| | |
|---|---|
| Distance from Luigi | about 200 to 460 units |
| Height | 250 to 350 units |
| One round | 3 seconds; each sheet picks its direction at random |
| Damage | 5 HP each |

**Watch Melody.** She plays for 4 seconds, then makes a different movement (`KOGEKI`, "attack") for 1.3 seconds. That is the signal: **all sheets swoop at Luigi at the same
moment**, fly through his place and join the ring again on the other side. This goes on about every 5.3 seconds.

A sheet that hits Luigi is gone. That counts, too: it is one less to catch.

## Catch them together

The vacuum alone takes the sheets, without any light. But they don't stay away:

**Every sheet comes back 6.7 seconds after it was caught,** each with its own clock.

Her heart only shows while none of the six is left. So:

- **All six have to go within 6.7 seconds.** If you catch the last one later than that, the first is already back.
- **The heart ends when the first sheet returns.** If all six vanished in the same moment, you get the full 6.7 seconds. If it took you 4 seconds, only
  2.7 are left.
- **Taking one or two now and then leads nowhere.** Wait for the swoop: then all six come close to Luigi at once.
- While the light or the vacuum holds her, no sheet comes back.

Each sheet has a place of its own near the piano where it appears. As long as Luigi stands within 200 units of that place, it can't
come back there.

## If she gets away

| What happened | What she does |
|---|---|
| you were too late for the heart | she doesn't vanish. She plays on, and the sheets come back one by one |
| the stun ran out | the same |
| she broke free of the vacuum, or the light was on her for too long | she vanishes. At least 2 seconds later she is back at the piano, **with all six sheets at once** |

In the last case Luigi has to be more than 200 units away from her place. Otherwise she doesn't return.

## Leaving the room

**That is expensive.** The fight is over, and so is the applause: all seven instruments are silent again, and you have to play them all and
answer her question once more. She only skips the part where she thanks Luigi and introduces herself. While Luigi is outside, he can hear her
play.

## What was tested

In an emulator. We started the fight directly and removed the six sheets ourselves, one every 21 frames, to have exact times:

- The first sheet was back 201 frames after it had gone, and the others followed 21 frames apart.
- Her heart began with the last sheet and ended with the first one's return, after 77 frames. That was the same twice.
- After that she played on and didn't vanish.
- With the light on her for too long she vanished for about 2 seconds, and then all six sheets were back at once.
- We set the marks for her seven instruments and the quiz and left the room: all of them were gone.

In [an earlier test](Catching-Portrait-Ghosts.md#what-was-tested) with a real quiz and a real vacuum her heart showed three times, for 188 to 215 frames.

**Where this comes from:** the class `EnPianist` with `EnPianist_UpdatePointMinions`, `EnPianist_SignalMinionsToAttack`, `EnPianist_ExecKogeki`,
`EnPianist_ExecKyoro` and `EnPianist_StartPlay`; the sheets are `okami1` with the class `AEnSimple1`; the settings `mGenRange`, `mWait`, `mAttackWait` and `mSc...` in
`enpianist.prm`; the places of the sheets are the path `piano_weapon` in `Map/map2.szp`. That the quiz comes again is read from `Event/event03.szp` and
`RoomChange_ClearEvtFlags55toA4`, which wipes her flags 88 to 91 whenever Luigi changes rooms. The function names are ours.

See also: [Melody's quiz](Melodys-Quiz.md), [when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md).
