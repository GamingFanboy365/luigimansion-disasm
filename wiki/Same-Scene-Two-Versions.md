# Same scene, two versions

The scenes of the game are small scripts, 99 of them, and they are on the Japanese disc and on the American one. We compared them all, command by command. **66 are exactly the same.** The other 33 tell what the makers still changed
in the weeks between the two versions.

## Five ghosts found their voice

In the American version five scenes got one more sound:

| Scene | When | The sound |
|---|---|---|
| [Melody Pianissima](Melodys-Quiz.md) | before her first words | her laugh |
| [Vincent Van Gore](The-Artists-Studio.md) | "Eet eez you, no?" | one from two of his movements |
| [Sir Weston](Sir-Westons-Ice.md) | "HOT! OH VERY HOT!" | one of his own |
| [Bogmire](How-the-Boss-Fights-Begin.md) | at the end of the scene at the tombstone | the one he appears with |
| King Boo | when [the Boos escape](The-Storage-Room.md) | the crackle he makes in front of Mario's painting |

**None of the five recordings is new.** They are on the Japanese disc too. Four of them belong to a movement of the same ghost and can be heard there anyway. Only Sir Weston's is different: **in the Japanese
version nothing plays it.** It sits in the list among his other sounds, but no movement of his asks for it, and its number is in none of the 820 files on the Japanese disc.

## The Professor says it differently

[The Professor](How-Characters-Talk.md#the-professor) has 120 phrases, and they have nothing to do with the words on the screen. For the American version somebody went through 16 scripts and picked **another phrase in 96 places**. The
phrases themselves stayed the same.

This seems to have been done with a search and replace, and once it went too far. In the Training Room, phrase 166 became phrase 192. In one place 166 was not a phrase but a waiting time, and that
became 192 as well. So the American Professor waits almost a second longer there.

## Timing

| Scene | Japan | USA |
|---|---|---|
| Finding [one of Mario's things](Marios-Lost-Things.md) | the text comes after 1.7 seconds and stays for 2 | it comes after 0.7 seconds and stays for 3 |
| Fireworks in the [Training Room](Training-Room.md) | the music starts 3 seconds after them | together with them |
| | 3 seconds until the next line | 4 seconds |
| [The Professor in the Gallery](Gallery.md) | he changes his gestures in the middle of a line | he keeps still |
| Luigi nods to two of the [Toads](Toad-and-Saving.md) | the scene waits until he is done | it goes on at once |
| The laboratory after a visit to the mansion | Luigi is simply there | he fades in, and one pause is a second longer |
| The bridge of stars in the Observatory | the mansion's music goes on | the scene has [a tune of its own](Which-Tune-Plays-When.md) |

One of the longer pauses has a note next to it: "from the American version". So the two sets of files were kept side by side, and changes were carried over.

## What was tested

- **The comparison** covers every command in all 99 scripts. Notes and empty lines were left out.
- **The tombstone:** in an emulator we let Luigi walk up to it in both versions and wrote down every sound the script asks for. The American one asks for Bogmire's sound 305 frames after the
  start, the Japanese one for none. Both scenes last 368 frames.
- **Sir Weston's fight:** two games in each version, with his speech, his attacks, his heart and the flashlight. In the USA his sound came exactly once in each game, during the speech. In Japan it never came. We
  didn't catch him in these games.
- **The five sounds**, started by hand, played the same recordings in both versions.

The rest is read from the scripts. Which sounds they are we know only from the movements they belong to; we haven't listened to them.

**Where this comes from:** the 99 files `Event/event*.szp` on both discs; `Sound_SeIdTable` (`0x8038E728`), which has six more entries in the USA version, 221 to 226; the sound lists of the movements, such as `pianist/bas/laugh`,
`gaka/bas/kamae`, `bfire/bas/dappear` and `ltelesa/bas/biribiri`. *Biribiri* is Japanese for an electric tingle. Every change is listed in [version_differences.md](../docs/version_differences.md#event-scripts-one-by-one).
