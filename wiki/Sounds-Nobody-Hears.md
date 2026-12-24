# Sounds nobody hears

The USA disc holds **1,030** short recordings: instruments, noises and voices. The game builds all its music and sound effects from them.
Some of them never get a turn.

## A silent Professor

Professor E. Gadd has [two sets of phrases](How-Characters-Talk.md#the-professor), an old one and a new one. The finished game uses the new set almost
everywhere. But two places in the [Training Room](Training-Room.md) still ask for an old phrase:

- when he [scolds Luigi](Training-Room.md#first-visit-and-later-visits) for running out of health: "Luigi, that was a sorry effort!"
- when he tells Luigi which way to pull, after only two ghosts were caught. This is on later visits only; the first visit uses a new phrase.

**In the USA version he says nothing there.** The list of phrases is the same in the two versions, but the 41 little
recordings they are made of are missing on the USA disc. The game asks for eight or nine pieces in a row, finds none, and goes on.

| Phrase | Pieces | Japan | USA |
|---|---|---|---|
| Number 45, started by hand | 8 | 8 | 0 |
| **Number 45, in the scolding scene** | 8 | **1** | **0** |
| Number 77, started by hand | 9 | 9 | 0 |
| **Number 77, in the advice for two ghosts** | 9 | **9** | **0** |
| Number 143 (new set), started by hand | 3 | 3 | 3 |

**Even in Japan the scolding is cut short.** Five frames after the old phrase, the scene starts a new one, and the Professor breaks off after his first
piece. The new phrase plays in full in both versions, so in the scolding scene an American player misses almost nothing.

**The advice for two ghosts is the one with a real gap.** "Tilt the Control Stick in the direction opposite the ghost" stands on the screen, and in the
USA version nobody speaks. It took about 8 seconds until his next phrase.
The scene for three ghosts has the same words and the same pause, but the new phrase number 166. So does the scene for two ghosts on the first
visit. Number 77 is probably the one place where somebody forgot to swap the old phrase for the new one.

## A Mario tune

One piece of music is called `Mario.com`. It is 85 seconds long, has ten tracks, and starts with E, E, E, C, E, G: the beginning of the main theme of
Super Mario Bros.

Nothing in the game starts it, in either version. Its five instruments are on the Japanese disc, and nothing else uses them. On the USA disc they are gone.
We started it by hand in both:

- **Japan:** it plays, on all five instruments.
- **USA:** it runs, but no note sounds.

What it was for, we don't know. It could have been a test of the music player.

## 57 recordings

We followed every note the game's music and effects can play. **57 of the 1,030 recordings** are never started. In Japan it is 59 of 1,073.

- **14 pieces of the Professor's new voice.** It has 81 pieces, and the 120 phrases use only 67 of them.
- **One voice sound** of one second, a row of short bursts. It is in the same set as the recordings for the opening.
- **One recording of the voice that hums** in the tune `LuigiSings.com`.
- **41 others**, mostly single tones of instruments that no music picks.

[Twelve recordings of Luigi](Luigis-Sounds.md#never-heard) come on top. Those can be asked for by number, but nobody does it.

## Different in Japan

Most recordings are the same in both versions. **55** exist only in Japan, and **12** only in the USA. The Professor's old voice and the Mario instruments
make up 46 of the 55.

## What was tested

In an emulator, with the Japanese and the USA version. A small program of ours started the phrases and the tune, and read which recordings the
sound chip was given. The phrases 45 and 77 and the tune were tested twice.

We also played both scenes in the Training Room, in both versions. The scolding came at least seven times in each, always with the same result; the advice
twice in each. For these sound tests we made Luigi faint, or restarted the room, by changing the running game. In two more runs he
fainted by himself, [dragged by a ghost](Dragged-by-a-Ghost.md), and the room started again in the same way. The count of two ghosts was
set by us as well. We did not judge the sounds by ear.

The 57 come from reading the music files. A few notes choose their sound while the game runs. We counted those as able to play everything, so
the real number can be a little higher.

**Where this comes from:** `AudioRes/JaiInit.aaf` (bank 0, program 229, keys 1 to 51, and programs 120 to 123 and 125; bank 4, program 122), the
`.aw` files, `LuigiSe.bms` and `Mario.com` in `AudioRes/Seqs/JaiArcS.arc`, `Sound_SeIdTable` (`0x8038E728`), and the events 9 and 10. The function
names are ours.
