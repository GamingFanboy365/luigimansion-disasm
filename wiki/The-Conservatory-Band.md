# The Conservatory band

Knock on an instrument in the Conservatory and it plays by itself. Knock on the next one and it joins in. All seven play the same piece: the main tune of *Super Mario Bros.*

## Who plays what

It is one piece of music with a separate part for each instrument. The parts all start together with the first knock, but only the part you have knocked on can be heard.
That is why a new instrument is always in time: it has been playing silently all along.

| Instrument | Its part |
|---|---|
| Trumpet | the tune itself, one note at a time |
| Xylophone | the tune too, an octave higher, with a second note below it |
| Harp | broken chords |
| Bass | the bass line |
| Left drum | the low drum notes, on the beat |
| Middle drum | the drum notes between the beats |
| Right drum | the high drum notes |

**If you want to hear the tune at once, start with the trumpet or the xylophone.** The three drums alone tell you very little.

The whole piece lasts about 75 seconds and then starts over.

## The eighth part

The music has eight parts, but there are only seven instruments.

The eighth opens by itself as soon as all seven others play, and closes again if one of them stops. It plays the tune once more, in two voices.
So the full band is not only louder: it has one player more than you can see.

You don't hear it for long. The seventh instrument also calls [Melody Pianissima](Melodys-Quiz.md), and her scene begins.

The [grand piano](Melodys-Quiz.md#getting-her-to-appear) has no part and can't be switched on.

## Good to know

- An instrument that plays swells and shrinks with the beat, and music notes come out of it.
- You can't switch one off by knocking again.
- When you leave the room, all of them stop.
- The tune only starts if the mansion's own music, or none, is playing at that moment.

## What was tested

In an emulator, with the USA version, we switched on the seven parts one after another with the game's own routine and read which ones were open.

- The first one started the tune, with only its own part open.
- Each further one opened exactly one more part. With the seventh, two opened: its own and the eighth.
- When we switched one off again, the eighth closed too.

The tune and the parts are read from the notes in the file. We did not listen to them. The Japanese version uses the same routine.

**Where this comes from:** the music `Mario02.com` (number 1 in `AudioRes/Seqs/JaiArcS.arc`), `Sound_SetInstrumentPlaying` (`0x8018C698`),
`Sound_SetInstrumentTrackMute` (`0x8018C5A0`), `Furniture_UpdateInstrumentToggle` (`0x80033B78`) and the table `Furniture_InstrumentSoundParams` (`0x80300F64`).
