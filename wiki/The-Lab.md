# The Professor's Lab

The lab is map 1: a single small room with Luigi and the Professor in it, and no
furniture that can be searched. Luigi cannot walk around there. The whole visit is
one event script, number 8, which starts as soon as the map is loaded and always
ends by sending him somewhere else.

## The first visit

The first time, there is no menu. The Professor introduces the place ("Professor
E. Gadd's Ghost research laboratory"), says he has lived there since he was about
twenty, and explains that the mansion only appeared a few days ago. He also
mentions a man in a red hat who went in. When he hears that this was Luigi's
brother, he takes Luigi straight to the [Training Room](Training-Room.md).

## The menu

From then on he asks "Where will you go, Luigi?":

| Choice | What happens |
|---|---|
| The Mansion | the mansion opens as usual |
| The Hidden Mansion | the same mansion with the [hidden mansion](Hidden-Mansion.md) rules. Only listed on a save file that has been cleared |
| The Training Room | the practice waves |
| The Gallery | the [Gallery](Gallery.md) |

There is no "stay here" choice, so the only way out of the menu is to pick a place.
On a cleared file the introduction is skipped and the menu comes up right away.

## After the Boos escape

Once the Boos have been [let out of the Storage Room](The-Storage-Room.md), the next visit starts with an extra talk. The
Professor explains the Boos and the Boo radar on the
[Game Boy Horror](Game-Boy-Horror.md), and then the usual menu follows. He gives
this talk once. Two things are switched on when it ends:

- the radar lamp
- the butler: the script's own note on the second flag says "place the resident
  butler", which is Shivers in the list of [portrait ghosts](Portrait-Ghosts.md)

## Leftovers

`event26` is another copy of this script, marked "for debugging". It switches on all the story flags by
itself, so that every part of the menu can be tried, and it still has a complete
Japanese draft of the text. No map uses it.

**Where this comes from:** `event08` (script and messages), `event26`, and the
map 1 tables `eventinfo` and `characterinfo`. The story flags are 7 (first visit
done), 5 (file cleared), 73 (Boos let out), 75 (Boo talk done) and 35 (butler).

**Details:** [event_scripts.md](../docs/event_scripts.md),
[Events](Events.md)
