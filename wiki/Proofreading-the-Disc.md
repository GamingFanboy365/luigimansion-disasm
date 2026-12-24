# Proofreading the disc

How careful were the people who made this game? We went through the files like a proofreader and looked for things that can't be right: names that don't exist, numbers that make no sense, and files that nobody can find.

## Almost no mistakes

| What we checked | How many | Mistakes |
|---|---|---|
| movements that scenes ask for by name | 624 of 661 | 0 |
| characters that scenes give orders to | all 99 scripts | 0 |
| sounds that scenes ask for by number | 140 different ones | 0 |
| animations, settings, paths and tables with impossible numbers | 6,415 files | 1 |

That is remarkable for so much work done by hand. (The other 37 movements are in a script that belongs to no map, so we couldn't check them.) The Japanese disc has 5,462 such files, and the same single mistake.

## The one damaged file

It belongs to [the Floating Whirlindas](The-Floating-Whirlindas.md): in one list of noises, the number of the sound has slipped into the wrong place. [What happens then](A-Noise-for-Every-Movement.md#a-damaged-list) is a story of its own.

## Too late to be heard

A noise has a moment in its movement. Two noises of the [Bowling Ghosts](Bananas-and-Bowling-Balls.md) are set for a moment that never comes:

| Movement | Lasts | The noise should come at |
|---|---|---|
| drifting along | 30 frames | frame 35 |
| teasing | 12 frames | frame 16 |

The movement has started over by then. We let the ghost drift for 90 frames. The first noise in the list came three times, the late one never. While it teased, the second noise in the list came once per round, and not twice.

## Noises without a movement

The game ties a list of noises to the movement **of the same name**. 26 lists have a name that no movement has, so nothing plays them:

- **15 are old copies.** Their names end in `_bup`, probably for backup. Ten of them are for Bowser's head.
- **One is a slip of the pen.** Nana has `biribiri`, the crackle of a shock, and next to it `biribir`, with the last letter missing. She crackles anyway, because the right one is there too.
- **Four are for Shivers:** for looking around, attacking, teasing and holding something ready. He has no such movements. One of the sounds, `0x499B`, is found nowhere else.
- **Three are for the Bowling Ghosts,** among them the only ones with the sound `0x48D7`.
- **Three more** are for Chauncey, Vincent van Gore and the Whirlindas.

## Wrong at first sight

Another 24 lists also have a name that fits no movement. The lids, belts and presses of the machine in [the lab](The-Lab.md) that turns ghosts back into portraits have lists like `kiashu02`, but the movement is called `kiashuk2`. The names of the lists were cut off after eight letters.

We were ready to call the machine silent. Then we ran the scene, and **every one of its noises came**. These lists have their own table, which finds them by number. Luigi and Mario use it in the ending as well.

## What was tested

- **By program:** every name and number above, on the USA disc. The movements in scenes, the impossible numbers and the unmatched lists were checked on the Japanese disc too, with the same result.
- **In an emulator:** the scene with the machine in both versions, the ending in the USA version, and a Bowling Ghost that we made drift and tease.

A check like this only finds what is impossible. A ghost in the wrong room would look fine to it. We searched for those separately: [things in the wrong place](Things-in-the-Wrong-Place.md).

**Where this comes from:** the 99 scripts `Event/event*.szp` and the map tables; `MotionTbl_ByObjType` (`0x8034A6C4`) for the movements; `KeyLink_ByChar` (`0x80215910`), which ties the lists to them; `AEnKi_GetFxCueTable` (`0x80123240`) and `AEnKiFxCue_Update` (`0x801235A8`) for the machine
and the ending. The lists are the `.bas` files, see [format_bas.md](../docs/format_bas.md). The function names are ours.
