# Music and sound

The music is played by the console from note data, like a player piano, using
recorded instrument samples. Only two pieces are recorded audio.

| What | Where | How much |
|---|---|---|
| Music sequences | `AudioRes/Seqs/JaiArcS.arc` | 82 entries, one of which plays all the sound effects |
| Samples | `AudioRes/Banks/*.aw` | 1,030 |
| Recorded music | `AudioRes/Stream/TMOpen.afc`, `TMansion.afc` | 2, stereo, 44.1 kHz |

Composers: Kazumi Totaka and Shinobu Tanaka
([Wikipedia](https://en.wikipedia.org/wiki/Luigi's_Mansion)).

## How it reacts to the game

- In the USA version, catching a ghost with the vacuum starts one tune, then a
  second one, and afterwards the music that played before returns.
- The drain sound climbs one step in pitch with every HP a ghost loses, up to
  twelve steps, and starts over after a short pause.

## Music you never hear

Nothing in the game starts these:

- `Mario02.com`: 8 tracks, about 75 seconds, loops.
- `Mario.com`: 10 tracks, about 85 seconds. It asks for instruments that are not
  on the disc, so the game could not play it properly.
- `Room_Space.com` and `Total_Score.com`: a few notes each.
- `Total.com`: empty.

## Listening to it

`tools/extract_assets.py` saves the samples and recorded music as WAV and 80
sequences as MIDI. The MIDI files have the right notes and timing but not the
game's instruments.

**Details:** [format_audio_seq.md](../docs/format_audio_seq.md),
[format_audio_bank.md](../docs/format_audio_bank.md).
