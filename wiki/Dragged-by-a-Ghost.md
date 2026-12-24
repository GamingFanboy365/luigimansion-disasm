# Dragged by a ghost

A ghost on the vacuum can cost Luigi more health than most hits. If it drags him along and you do nothing about it, he loses
**1 HP every 2 frames. That is 15 HP a second.**

## When it happens

Luigi loses health while all of this is true:

- a ghost is on the vacuum;
- it is stronger at that moment and drags Luigi after it;
- you are **neither** pulling the right way **nor** walking toward the ghost.

So the cure is the stick, not letting go of R:

| What you do with the stick | What it costs |
|---|---|
| pull [the right way](Vacuum-and-Damage.md#pulling-the-right-way), away from the ghost | nothing, and the ghost loses HP |
| walk toward the ghost | nothing. The ghost loses nothing either |
| nothing at all | 1 HP every 2 frames |

The start of a catch is free: in our tests at least a second and a half.

The ghost's own strength does not matter. Even the [training ghosts](Training-Room.md), whose attacks do no damage at all, take health this way.

## Why it stops

Each long drag also counts as one slip, and on the tenth slip [the ghost breaks free](Vacuum-and-Damage.md#how-a-ghost-gets-away). That ends the
damage too. In our tests one catch without the stick cost between 29 and 91 HP before the ghost got away.

In the normal mansion Luigi should drop no coins from this. He loses the health one point at a time, and it takes 2 HP at once to shake a coin loose.

In the USA version Luigi loses everything twice as fast in the [hidden mansion](Hidden-Mansion.md). By the program that goes for this too: 30 HP a second.

## What was tested

In an emulator, with the USA version, in the Training Room, with the real flashlight and the real vacuum. A small program of ours put Luigi near each
ghost, turned him to it and held R. It did not touch his health.

| The stick | Result |
|---|---|
| left alone (2 runs) | the first catch cost 52 and 91 HP, and in both runs Luigi fainted on the second |
| pulled away from the ghost (1 run) | eight ghosts caught, no health lost |
| pushed toward the ghost (2 runs) | the ghost stayed on the vacuum for more than half a minute, no health lost |

In the mansion we tried it with Spooky, who was put on the vacuum by hand: 29 HP in 13 seconds with the stick left alone, then he was free.

The coins and the hidden mansion are read from the program. The Japanese version has the same settings.

**Where this comes from:** `Player_UpdateVacLinks` (`0x800B41E0`), which takes the health; `Player_VacLinkHpLossInterval` (`0x804D2C5C`), the 2 frames;
`VacLink_DrainEnemyHp` (`0x80081BCC`), which decides who is winning; `Player_SubtractHp` (`0x800B9680`) and `Player_SetHp` (`0x800B9488`). The game's own
name for being pulled along is `Drag`. The function names are ours.
