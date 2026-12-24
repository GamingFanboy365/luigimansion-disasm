# Sue Pea's sleep

Sue Pea sleeps in the Guest Room, where everything is [upside down](Upside-Down-Tiles.md). She floats high above the floor, never attacks, and
bumping into her costs nothing. The hard part is to wake her up, and then to be quick.

## Three splashes

Only water wakes her. Each splash wakes her a little more, but she falls asleep again each time.

| Splash | She stirs for | Heart |
|---|---|---|
| 1 | 4.1 seconds | no |
| 2 | 4.9 seconds | no |
| 3 | 5.6 seconds | **yes, the whole time** |

- **Only a sleeping girl can be splashed.** While she stirs, water does nothing. So a steady spray counts as a single splash until she sleeps
  again, and from the first splash to the heart it takes at least 9 seconds.
- **You see her when you look at her.** She is visible while the flashlight points toward her and fades when it points away. With most hidden ghosts
  it is the other way round.
- **She warns you first.** The first time Luigi enters the room, she [talks in her sleep](A-Voice-Behind-the-Door.md#do-not-try-to-wake-me) and the room shakes.

## The third splash

Several things happen at once:

- the heart shows, and the music changes
- "Ngggh, snurrggghhhkk, ZZZZZ!!!" The camera shakes, and for about 1.7 seconds Luigi can't move and his flashlight is off
- the [poltergeist](The-Poltergeist.md) arrives with two clown dolls

The 5.6 seconds run from the splash, so by the time Luigi can move, part of them may already be gone.

## If you miss her

**The heart doesn't wait.** When the 5.6 seconds are over, she is asleep again and it is gone.

The good news is that she remembers the three splashes. From then on, **a single splash** is enough for the
next heart.

| What happened | Splashes needed |
|---|---|
| you didn't stun her in time | 1 |
| the light slipped off and the stun ran out | 1 |
| the light was on her for too long | 1 |
| she broke free of the vacuum | 1 |
| **you left the room** | **3** |

In the third and fourth case she vanishes first. She is back in her place, asleep, after 2 seconds. That time only runs while Luigi is more than
100 units away from the spot, so step aside.

## Catching her

The light stuns her for only 1 second, not for 4 like most portrait ghosts, and the
[vacuum](Vacuum-and-Damage.md) has to be aimed well: 30 degrees to either side, no more. So start the vacuum at the same time as the light.

When she is caught, the house shakes for a long time, and the room turns the right way up.

## What was tested

In an emulator, with real water:

- Three splashes, each only once she slept again: at frames 14, 155 and 313 of the test. The heart came with the third.
- Left alone, the heart was over after 168 frames (5.6 seconds). The next splash, one frame later, brought it straight back.
- Too much light: she vanished, was back after 60 frames, and one splash was enough.
- Leaving the room: she needed three splashes again.

Read from the code only: the return after breaking free of the vacuum, which uses the same steps as after too much light, and the 100 units.

**Where this comes from:** the class `AIGirl` with `AIGirl_ExecNormal`, `AIGirl_OnWaterHit`, `AIGirl_ReturnToMapPos`, `AIGirl_ExecRespawnWhenPlayerAway` and
`AIGirl_RespawnOnRoomHidden`; the lengths of `okiru1`, `okiru2` and `okiru3` in `model/girl.szp` (123, 148 and 168 frames); the settings file
`girl.prm`; `Event/event86.szp` (her snoring) and `Event/event25.szp` (the room turns round). *Okiru* is Japanese for "to wake up". The function names are ours.

See also: [when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md), [fire, water and ice](Fire-Water-and-Ice.md).
