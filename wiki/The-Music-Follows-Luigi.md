# The music follows Luigi

The mansion's humming tune listens to three things: how much HP Luigi has, whether the light is on, and how fast he puts his feet down.
Which of its four voices you hear is on [Music and sound](Music-and-Sound.md#the-mansion-music). This page is about its **speed**.

## The weaker Luigi is, the slower it gets

| Luigi's HP | Speed of the music |
|---|---|
| 100 | 100% |
| 75 | 90% |
| 50 | 80% |
| 20 | 68% |
| 1 | 60% |

It is one straight line: 60%, plus 4% for every 10 HP. The change comes at once, with every hit and every [heart](Luigis-Health.md).

It is easy to miss, because the tune also changes its voice at 70 and 40 HP. But at 20 HP it needs about one and a half times as long for the same tune as at full health.

## His steps

In a lit room, the music looks at the time between Luigi's last two steps:

| Between two steps | Speed |
|---|---|
| 4 frames or less | 125% |
| 5 or 6 frames | 100% |
| 7 frames | 103% |
| 8 frames or more, or standing still | 90% |

This is multiplied by the number for his HP. So the slowest it can get is 54%, for a Luigi with 1 HP who stands still in the light.

At a normal run Luigi takes a step every 5 to 7 frames, so what you mostly notice is that **the music slows down a little when he stops**.
The 125% only comes for a moment, for example when he turns around quickly.

- **In dark rooms and in hallways** his steps make no difference in the USA version. The hallways count as dark for the music, even with the light on.
- **In the Japanese version** his steps count everywhere.
- **HP counts everywhere,** in both versions.

## Bosses

The boss fights have tunes of their own. Those don't care about HP or steps, but about the fight. Besides the speed, other parts of the tune are switched on and off.

| Fight | When | Speed |
|---|---|---|
| [Chauncey](Chauncey.md) | he is on the vacuum | 116% |
| [Bogmire](Bogmire.md) | he is on the vacuum | 109% |
| [Boolossus](Boolossus.md) | he is split into 15 Boos | 100%, rising to 140% for the last one |
| [Bowser](The-Last-Fight.md) | his head is off and King Boo is out | 147% |

With Chauncey and Bogmire, just running the vacuum already changes which parts play, but not the speed.

## The rest of the music

Only the humming tune works this way. When a ghost is on the vacuum, a [different tune](Music-and-Sound.md#other-reactions) plays, always at the same speed.
The [Conservatory](The-Conservatory-Band.md) has a trick of its own.

## What was tested

In an emulator, with the USA version, we read the speed the game had set. We did not measure it by ear.

- **HP:** 100, 50, 20 and 1 HP gave exactly 100, 80, 68 and 60%, in a dark hallway and in the lit Astral Hall. After a hit that took 5 HP it was 98% at once.
- **Steps:** in the lit Astral Hall, 90% standing, 100% running, and all four values from the table while he started and turned. In the hallway, always the same.
- **Bosses:** we started each tune on its own map and called the game's own switches. The speeds came out as in the table. We did not play the fights for this.
- The Japanese version is from the code only.

**Where this comes from:** `Sound_UpdateMainBgmFrame` (`0x8018BD84`), `Sound_SetFootstepSePort8AndStampFrame` (`0x8018CC74`), `Sound_SetBgmTrackMix` (`0x80188898`)
with its table `Sound_BgmTrackMixData`, `Sound_SetPlayerVacLinked`, `Sound_SetBossTelesaBgmTempo` (`0x8018C77C`) and `Sound_SetTrackMixForBgm52` (`0x8018C848`).
