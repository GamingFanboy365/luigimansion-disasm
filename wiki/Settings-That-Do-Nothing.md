# Settings that do nothing

How much HP a ghost has, how fast it is and how hard it hits is not fixed in the program. It stands in **189 small settings files**, one for each kind of
creature and each kind of attack. Together they hold 3,830 values. Not all of them matter.

## Spooky's file is in the wrong folder

The game looks for [Spooky's](Spooky-and-the-Bone.md) settings in the folder `param`. The file is in `param/th`. So it is never read, and the dog runs on the
values built into the program.

It hardly shows, because 24 of the 25 values are the same. The other one says how often Luigi must [flick the stick](How-Ghosts-Attack.md) to get free after a bite:

| | Flicks |
|---|---|
| A [Grabbing Ghost](How-Ghosts-Attack.md) | 5 |
| Spooky, in his file | 5 |
| **Spooky, in the game** | **10** |

We let him bite in an emulator, many times over:

| | With 10, as in the game | With 5, as in his file |
|---|---|---|
| Flicks needed | 10, every time | 5, every time |
| A flick every 5 frames | free after 51 frames, 5 HP lost | free after 26 frames, 2 or 3 HP lost |
| No flicks at all | free after 128 frames, 13 HP lost | free after 79 frames, 8 HP lost |

## Files that were never there

The program names eleven settings files that are on neither disc. Among them are the files of Neville and Lydia, of Henry and Orville,
and of the poltergeist. That does no harm: the built-in values stay.

## Seven ghosts that were never made

Seven files belong to creatures the game does not have.

| Files | Would have been | What the files say |
|---|---|---|
| `heypo9`, `heypo10` | two more [Ghost Guys](Ghost-Guys.md), after the eight in the game | 20 HP like the others, and a color of light (`mBrightColor`) that no other Ghost Guy has |
| `iyapoo21` to `iyapoo25` | five more [Speedy Spirits](Speedy-Spirits.md) | 10 HP; all 25 files are the same, word for word |

The list of creatures ends with `iyapoo20` and `heypo8`.

## A harder mask

You pull the mask off a Ghost Guy by holding the vacuum on it for 20 frames. The masks have a second pair of files that asks for **30**. Those lines are never read.
The number probably moved from one file to the other, and the old one stayed behind.

## A file nobody opens

`SaEnAtBodyPress` is an attack, by its name one with the whole body. Its file asks for a damage of **30**. No part of the program knows the name of this file.

## Lines from an older version

Some files have lines with names the program doesn't know. It skips them.

| Name | In how many files | Value |
|---|---|---|
| `mFrightenLevel` | 28 | 1, or 0 in three |
| `mFlag` | 10 | 0, 1 or 2 |
| `mAttackPattern2` | 6 | always 4 |
| `mHasCoin` | 4 | always 0 |

`mHasCoin` sounds as if ghosts once carried coins by a setting of their own. Today [a table](What-Ghosts-Leave-Behind.md) decides.

## Read, but never used

Six values are loaded and then forgotten. Five are Spooky's: `sHowlHome`, `sClinchPhase`, `sClinchOmega`, `sFloorRef` and `sPower`. One belongs to Neville and Lydia:
`sCountWin`.

## What was tested

Everything here is read from the files and the program. The settings files are the same in Japan and the USA. We checked twice, in two ways, that no code
uses the six forgotten values.

Spooky's bite was measured in an emulator with the USA version: 4 bites with 10 and a flick every 5 frames, 4 with a flick every 10 frames, 4 with the
setting changed to 5, and 1 without flicks for each setting. A small program of ours put Luigi in the yard and moved the stick.

**Where this comes from:** `data/param/ctp` (145 files) and `data/param/th` (44 files) in `Game/game.szp`; `Param_ParseEntries` (`0x800BA5F0`), which skips
unknown names; `AEnDog_OnPlayerContact` (`0x80108A08`), which sends the 10; `EnHeyMask_ExecShake_S02` with `mKiryuCount` in `enheymask.prm` and in `heymask.prm`. The
function names are ours.
