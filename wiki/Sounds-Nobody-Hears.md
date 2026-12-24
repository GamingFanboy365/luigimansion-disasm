# Sounds nobody hears

The USA disc holds **1,030** short recordings: instruments, noises and voices. The game builds all its music and sound effects from them.
Some of them never get a turn.

## A silent Professor

Professor E. Gadd has [two sets of phrases](How-Characters-Talk.md#the-professor), an old one and a new one. The finished game uses the new set almost
everywhere. But two places in the [Training Room](Training-Room.md) still ask for an old phrase:

- when Luigi first looks at the Game Boy Horror there;
- when the Professor explains the C Stick, after only two ghosts were caught.

**In Japan you can hear both. In the USA version he says nothing there.** The list of phrases is the same in the two versions, but the 41 little
recordings they are made of are missing on the USA disc. The game asks for eight or nine pieces in a row, finds none, and goes on.

| Phrase | Pieces asked for | Started in Japan | Started in the USA |
|---|---|---|---|
| Number 45 (Game Boy Horror) | 8 | 8 | 0 |
| Number 77 (C Stick) | 9 | 9 | 0 |
| Number 101 (new set) | 1 | 1 | 1 |
| Number 143 (new set) | 3 | 3 | 3 |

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
sound chip was given. The phrases 45 and 77 and the tune were tested twice. We did not play the Training Room to the two scenes, and we did not judge the sounds by ear.

The 57 come from reading the music files. A few notes choose their sound while the game runs. We counted those as able to play everything, so
the real number can be a little higher.

**Where this comes from:** `AudioRes/JaiInit.aaf` (bank 0, program 229, keys 1 to 51, and programs 120 to 123 and 125; bank 4, program 122), the
`.aw` files, `LuigiSe.bms` and `Mario.com` in `AudioRes/Seqs/JaiArcS.arc`, `Sound_SeIdTable` (`0x8038E728`), and the events 9 and 10. The function
names are ours.
