# A noise for every movement

When a ghost laughs, swings its arms or vanishes, you hear it. Most of these noises aren't started by the ghost's program. They hang on the movement itself, in a small list: which sound, at which moment,
how high and how loud. The characters and things in the game have 478 such lists with 1,329 entries.

## Who is noisy

| Character | Movements with noises | Entries |
|---|---|---|
| [Chauncey](Chauncey.md) | 34 | 109 |
| [Biff Atlas](Biff-Atlas-Workout.md) | 16 | 37 |
| [Spooky](Spooky-and-the-Bone.md) | 13 | 37 |
| [Vincent Van Gore](The-Artists-Studio.md) | 11 | 28 |
| [Shivers](Shivers-Long-Walk.md) | 10 | 26 |
| Melody Pianissima | 6 | 7 |
| Madame Clairvoya | 4 | 6 |
| [Neville](Neville-and-Lydia.md) | 4 | 4 |

Half of Shivers' entries belong to a single movement, `zeze`. *Zeezee* is what heavy breathing sounds like in Japanese.

The longest list of a character belongs to the Professor: one of his movements for a scene has 28 entries.

## What the lists can do

- **One farewell for all.** When a ghost disappears, two sounds follow each other. They are the same two in the lists of 30 characters, from the ordinary ghosts to the portrait ghosts.
- **There and back.** While Luigi [pulls at a ghost](Dragged-by-a-Ghost.md), its movement can run forwards and backwards. Many lists have the same noise twice for that: once only for forwards, once only for backwards.
- **Round after round.** A movement that repeats can make a noise in one round only. 84 lists use that.
- **Faster means higher.** For a few things the pitch goes up with the speed, for example the telephone and Bowser's body.

## A damaged list

[The Floating Whirlindas](The-Floating-Whirlindas.md) have a figure called `kamae1`. Its list is damaged: the number of the sound has slipped into the wrong place. Where the number should be, there
is one that doesn't exist.

The game doesn't notice. **On every single frame of that figure it tries to start the sound again**, about 30 times a second. And it gets one: the odd number leads it to the very first sound in its
table, which has nothing to do with the dancers.

Why does nobody complain? The pitch in the damaged list is wrong too. It is 0, and at pitch 0 a recording stands still. So the wrong sound is there, but it never moves on. **One mistake hides the other.** The number in the
wrong place, 0x4971, is one of the dancers' own sounds, so we know what was meant. **Nobody ever hears it:** the only other list that has it is for a movement called `iyaiya`, and that movement is no longer in the game.

It is the same in Japan and in the USA.

It is [the only damaged file of its kind](Proofreading-the-Disc.md) that we found.

## Japan and the USA

The lists are almost the same in both versions. Three are different: two of Henry's or Orville's, where the USA version is a little quieter, and one of Neville's, where a crackle starts right away and not 9 frames later.

## What was tested

In an emulator, in both versions, two games each. A small program of ours brought out the dancers and told one of them which figure to make:

- During `kamae1` the game asked for the number 0x31000000 once per frame, up to 60 times. During the other figures it never did.
- The sound chip was given two recordings at pitch 0 during `kamae1`, and none at pitch 0 during the figure we compared it with. Started by hand, the same number plays the same two recordings at a normal pitch.

We told her to make the figure and didn't wait for her own dance. We read the sound chip's memory and didn't listen. The numbers in the first part are counted from the files.

**Where this comes from:** the `.bas` files in `model/*.szp`, see [format_bas.md](../docs/format_bas.md); `JAIAnimeSound_Update` (`0x8019B630`), which goes through a list; `AudioSoundTable_FindEntry` (`0x80195F50`), which only looks at a part of
the number; `MotionTbl_dancer` (`0x80346D1C`). The two farewell sounds are 0x4818 and 0x4819, in the movement `kieru`, "to disappear". The function names are ours.
