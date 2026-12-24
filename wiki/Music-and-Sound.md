# Music and sound

The music is played by the console from note data, like a player piano, using
recorded instrument samples. Only two pieces are recorded audio.

| What | Where | How much |
|---|---|---|
| Music sequences | `AudioRes/Seqs/JaiArcS.arc` | 82 entries, one of which plays all the sound effects |
| Samples | `AudioRes/Banks/*.aw` | 1,030 |
| Recorded music | `AudioRes/Stream/TMOpen.afc`, `TMansion.afc` | 2, stereo, 44.1 kHz |

Composers: Kazumi Totaka and Shinobu Tanaka.

## The mansion music

Most of the mansion shares one piece of music, number 7. Its file is called
`LuigiSings.com`, and the staff notes in the scripts call it "humming" (鼻歌). While it
plays, the game switches one part of it between four tracks:

| When | Track |
|---|---|
| Dark room, more than 70 HP | 4 |
| Dark room, 41 to 70 HP | 5 |
| Dark room, 40 HP or less | 6 |
| Lit room | 7, whatever Luigi's HP |

So the tune changes as Luigi gets weaker and as soon as a room is lit. It also stops for a moment
whenever [Luigi's voice](Luigis-Voice.md) is heard.

It also [gets slower as Luigi gets weaker, and follows his steps](The-Music-Follows-Luigi.md).

## Other reactions

- In the USA version, catching a ghost with the vacuum starts one tune, then a
  second one, and afterwards the music that played before returns.
- The drain sound climbs one step in pitch with every HP a ghost loses, up to
  twelve steps, and starts over after a short pause.

## What the file names tell

The sequences have names, and most end in `.com`. That is only a file ending; they are not
web addresses. The list on the disc has room for 13 letters, so long names are cut off: it
really says `LuigiSings.co`, and `PianistQuiz01` has no ending left at all. This wiki writes
the ending out where it is clear. A few examples:

| Name | Played |
|---|---|
| `Mario02.com` | by the [instruments in the Conservatory](The-Conservatory-Band.md) |
| `PianistQuiz01` to `03` | the three pieces of the pianist's quiz |
| `Fishing_Zako`, `Fishing_Event` | while a ghost is on the vacuum ("zako" means small fry) |
| `Telescope.com` | when Luigi looks through the telescope in the Observatory |
| `Change_Kabe`, `Change_Water`, `Change_Mayoi` | in scenes where a room changes; the last one in the [Astral Hall](Candles.md) |
| `Demo_Star.com` | when the path to [the star](Marios-Lost-Things.md) appears, only in the USA version |
| `GoodNight.com` | when Luigi [has no HP left](Luigis-Health.md#good-night) |

The whole list is on the page [Which tune plays when](Which-Tune-Plays-When.md).

## Music you never hear

Nothing in the game starts these:

- `Mario.com`: 10 tracks, about 85 seconds. It begins like the theme of Super Mario Bros. Its instruments are
  [only on the Japanese disc](Sounds-Nobody-Hears.md#a-mario-tune).
- `Room_Space.com` and `Total_Score.com`: a few notes each.
- `TelesaDemo02.com` and `Demo_Lion1_2.com`: 14 and 18 notes, two and three seconds long. They have a
  number that scripts could use, but none does.
- `Total.com`: empty.

## Listening to it

`tools/extract_assets.py` saves the samples and recorded music as WAV and 80
sequences as MIDI. The MIDI files have the right notes and timing but not the
game's instruments.

**What was tested** (USA version, in an emulator): the four versions of the mansion music,
with Luigi's HP set directly. The switch happened between 71 and 70 and between 41 and
40 HP in a dark corridor. In a lit room, it stayed on track 7 or was silent for a moment.
We read which track the game had chosen and did not judge it by ear.

**Details:** [format_audio_seq.md](../docs/format_audio_seq.md),
[format_audio_bank.md](../docs/format_audio_bank.md).
