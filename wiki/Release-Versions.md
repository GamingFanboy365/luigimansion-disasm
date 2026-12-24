# Release versions

| | Japan | USA |
|---|---|---|
| Game ID | `GLMJ01` | `GLME01` |
| Program built | August 28, 2001 | September 24, 2001 |
| Released | September 14, 2001 | November 18, 2001 |
| Files on the disc | 820 | 847 |

The build dates are stored in the program. The release dates are
public knowledge and not on the disc. The European version has not been studied
here.

## What a player could notice

| | Japan | USA |
|---|---|---|
| Damage in the hidden mansion | normal | double |
| Coins needed for the better heart | 100 | 200, or 400 in the hidden mansion |
| Boolossus | swerves around the points where it can be split, just when it can be split | swerves only before that |
| Items | can still be vacuumed up after their time ran out | cannot |
| Music while the vacuum holds a ghost | one tune, then the mansion music | two tunes, then whatever played before |
| Mr. Luggs | no music of his own | his own music |
| Text speed | 1 character per frame | up to 3 |
| Damaged save data | reset without a word | a notice is shown |
| Options menu | 5 rows | 6 rows; the new one plays a movie |

## Smaller changes

- **A hit during a mirror trip** costs HP in Japan, but not in the USA.
- **Being pushed** while Luigi walks by himself, for example in a scene: in Japan he keeps
  walking, in the USA the walk stops.
- **The money count at the end** frames each portrait with the grade from this playthrough
  in the USA. Japan uses the grade in the gallery's record.
- **After the last picture of the staff roll**, the USA version waits at most ten seconds for the music to
  finish. Japan waits as long as it takes.
- **Luigi's last sound** when his [HP runs out](Luigis-Health.md#good-night) exists only in the USA version.
- **A weak Luigi** has [two more recordings](Luigis-Sounds.md#things-to-listen-for) for panting and other small sounds in the USA version.
- **The Professor** has [two phrases in the Training Room](How-Characters-Talk.md#the-professor) that can be heard in Japan and are silent in the USA.
- **The ghost list** says "Years Old" in the USA. Japan has no such words.
- **Special camera views** end when Luigi changes rooms, in the USA version only; see
  [The camera](The-Camera.md#special-views).
- **Bowser's bombs** rumble and thud in the USA version only.
- **Two spots in the mansion** have a slightly different shape, see
  [Floors and walls](Floors-and-Walls.md).
- **33 event scripts** differ, mostly in sounds and waiting times. Five ghosts have an extra sound in the USA version. More in
  [Same scene, two versions](Same-Scene-Two-Versions.md). A staff note next to one
  waiting time reads "from the American version" (アメリカ版より).

## What is the same

- Every ghost's HP, and where [ordinary ghosts](Ordinary-Ghosts.md) appear.
- The rules that [light up the rooms](Lighting-Rooms.md) and the [candles](Candles.md).
- The floors and walls of the 13 maps other than the mansion.

## The movie

Only the USA disc has a movie, `Movie/pikminS.h4m`: about two minutes of
640x480 video. The whole movie player, video decoder included, is missing from
the Japanese program.

## Details

- [version_differences.md](../docs/version_differences.md): files, tables and
  text, with translations
- [version_code_changes.md](../docs/version_code_changes.md): all 182 changed
  functions
