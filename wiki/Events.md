# Events

Cutscenes, conversations and many small reactions are driven by text scripts,
one per `Event/eventNN.szp` file. There are 99 of them. They are ordinary
Shift-JIS text with commands in angle brackets, and staff notes in Japanese are
still in them.

## What a script looks like

A short piece of `event53`, the script that speaks when a Boo is caught:

```
<CASE>"0_0"
<WINDOW>(0)<COLOR>(4)<SPEAK>(0)
<WAIT>(60)
<CLOSEWINDOW>(0)
<END>
```

It opens a message window, sets the text colour, shows line 0 of the message
file, waits 60 frames, closes the window and ends.

- The game knows 131 commands. Some of them no script uses.
- The words between commands are ignored, so the staff could write notes anywhere.
- A script can ask the player a question, count things, set flags, move the
  camera, start music and call other events.
- `OMOTELUIGI` and `URALUIGI` choose the normal or the
  [hidden mansion](Hidden-Mansion.md).

The commands used most:

| Command | Uses | What it does |
|---|---|---|
| `ACTOR` | 1,307 | tells a character to do something |
| `SPEAK` | 1,110 | shows a message |
| `WAIT` | 938 | waits a number of frames |
| `ANYKEY` | 717 | waits for A or B |
| `SE` | 465 | plays a sound |
| `RAMDOMJMP` | 282 | picks one of several places at random (the spelling is the game's) |
| `FLAGON` | 195 | remembers that something happened |
| `BGM` | 169 | starts a piece of music |

The random jumps are why the same action can get different comments. The longest script
is the first [training](Training-Room.md) lesson. The scripts for Boos and for searching
furniture come next.

## How events start

The table `eventinfo` of each map says which events it has. The mansion uses 86
different ones, the Gallery three and the Lab one. An entry can have:

- **a place and a distance:** the event starts when Luigi is close enough;
- **a flag that must be on:** this is how one event leads to the next;
- **a flag that turns it off** once it is done.

There are seven kinds of start, from pressing A to simply walking in:
[What starts a scene](What-Starts-a-Scene.md) has them all.

There are 256 script flags. The [Astral Hall](Candles.md) shows how they work together:

1. When all candles burn, the game turns flag 198 on.
2. Flag 198 allows event 76, but only within 150 units of the middle of the room.
3. Event 76 turns flag 83 on, which makes the Observatory door work and the candles burn
   for good. Then it turns flag 91 on, which calls the ghosts.

Not all flags last. What a saved game keeps is on the page
[Toad and saving](Toad-and-Saving.md).

**Details:** [event_scripts.md](../docs/event_scripts.md) (every command),
[japanese_text_disc.md](../docs/japanese_text_disc.md) (translated notes).
